#!/usr/bin/env python3
"""Unchanged-audio, whole-output-guarded trace of the saved quiet word."""
from pathlib import Path
import argparse
import ctypes
import difflib
import hashlib
import json
import subprocess
import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
OLD = OUT.parent / 'unseen-scalar-v028'
FRAME = 155194
START, COUNT = FRAME - 8, 17
KEY = Path('main-96000-b128/F0_C0_G0/quiet_periodic_multitone.wav')
FIELDS = ['HP2_output', 'Color_input', 'Color_output_double', 'Color_output_float_cast', 'InputGain_output',
    'compressor_input_float', 'compressor_reduced_float', 'compressor_output_float', 'limiter_input_float',
    'limiter_driven_float', 'limiter_argument_double', 'limiter_output_float', 'Output_gain', 'final_output_float',
    'Color_b0', 'Color_b1', 'Color_b2', 'Color_a1', 'Color_a2', 'Color_previous_x1', 'Color_previous_x2',
    'Color_previous_y1', 'Color_previous_y2', 'reduction', 'raw_makeup', 'detector_linear', 'level', 'envelope',
    'ratio', 'threshold', 'knee', 'Input_gain', 'Color_awake', 'compressor_awake', 'limiter_awake']
TRACE = r'''
static double* traceValues=nullptr;
static int traceCallOffset=0;
static void saveTrace(int localFrame,int ch,int field,double value){
 const int frame=traceCallOffset+localFrame;
 if(traceValues && frame>=155186 && frame<155203)
  traceValues[((frame-155186)*2+ch)*35+field]=value;
}
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def prepare():
    assert not (OUT / 'FROZEN-BEFORE.json').exists()
    source_path = OLD / 'native208-build/model.cpp'
    source = source_path.read_text()
    model = source
    before = '''                    filters[ch][stage].c=stage<2?p[n].hp[stage]:p[n].eq;
                    b[ch][n]=!awake?a[ch][n]:(stage<2 && identifiedHpPair)
                        ?filters[ch][stage].processMeasured(static_cast<float>(a[ch][n]))
                        :filters[ch][stage].process(a[ch][n]);'''
    after = '''                    filters[ch][stage].c=stage<2?p[n].hp[stage]:p[n].eq;
                    if(stage==2) {
                        saveTrace(offset+n,ch,1,a[ch][n]);
                        const auto& f=filters[ch][stage];
                        saveTrace(offset+n,ch,14,f.c.b0);saveTrace(offset+n,ch,15,f.c.b1);saveTrace(offset+n,ch,16,f.c.b2);
                        saveTrace(offset+n,ch,17,f.c.a1);saveTrace(offset+n,ch,18,f.c.a2);
                        saveTrace(offset+n,ch,19,f.x1);saveTrace(offset+n,ch,20,f.x2);
                        saveTrace(offset+n,ch,21,f.y1);saveTrace(offset+n,ch,22,f.y2);saveTrace(offset+n,ch,32,awake);
                    }
                    b[ch][n]=!awake?a[ch][n]:(stage<2 && identifiedHpPair)
                        ?filters[ch][stage].processMeasured(static_cast<float>(a[ch][n]))
                        :filters[ch][stage].process(a[ch][n]);
                    if(stage==1)saveTrace(offset+n,ch,0,b[ch][n]);
                    if(stage==2) {saveTrace(offset+n,ch,2,b[ch][n]);saveTrace(offset+n,ch,3,static_cast<float>(b[ch][n]));}'''
    assert model.count(before) == 1
    model = model.replace(before, after)
    point = '            idleGates[3].end(a[0],a[1],b[0],b[1],count,sampleRate);'
    extra = '''            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n){saveTrace(offset+n,ch,4,b[ch][n]);saveTrace(offset+n,ch,31,p[n].inGain);}
'''
    assert model.count(point) == 1
    model = model.replace(point, extra + point)
    point2 = '                        b[ch][n]=measuredAudioFloat(double(reduced)*static_cast<float>(p[n].rawMakeup));'
    extra2 = '''
                        saveTrace(offset+n,ch,5,input);saveTrace(offset+n,ch,6,reduced);saveTrace(offset+n,ch,7,b[ch][n]);
                        saveTrace(offset+n,ch,23,reduction);saveTrace(offset+n,ch,24,p[n].rawMakeup);
                        saveTrace(offset+n,ch,25,linear);saveTrace(offset+n,ch,26,level);saveTrace(offset+n,ch,27,envelope);
                        saveTrace(offset+n,ch,28,ratio);saveTrace(offset+n,ch,29,p[n].threshold);saveTrace(offset+n,ch,33,compAwake);'''
    assert model.count(point2) == 1
    model = model.replace(point2, point2 + extra2)
    point3 = '                    b[ch][n]=static_cast<float>(tables.limit(double(driven)*ceiling,p[n].knee));'
    extra3 = '''
                    saveTrace(offset+n,ch,8,input);saveTrace(offset+n,ch,9,driven);saveTrace(offset+n,ch,10,double(driven)*ceiling);
                    saveTrace(offset+n,ch,11,b[ch][n]);saveTrace(offset+n,ch,30,p[n].knee);saveTrace(offset+n,ch,34,limitAwake);'''
    assert model.count(point3) == 1
    model = model.replace(point3, point3 + extra3)
    point4 = '                context.outputs[ch][offset+n]=static_cast<float>(b[ch][n]*p[n].outGain);'
    after4 = '''            {
                context.outputs[ch][offset+n]=static_cast<float>(b[ch][n]*p[n].outGain);
                saveTrace(offset+n,ch,12,p[n].outGain);saveTrace(offset+n,ch,13,context.outputs[ch][offset+n]);
            }'''
    assert model.count(point4) == 1
    model = model.replace(point4, after4)
    assert model.replace(after4, point4).replace(point3 + extra3, point3).replace(point2 + extra2, point2).replace(extra + point, point).replace(after, before) == source
    (OUT / 'model.cpp').write_text(source)
    (OUT / 'model-traced.cpp').write_text(model)
    (OUT / 'trace.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True), model.splitlines(True), fromfile='frozen native208', tofile='read-only intermediate copies')))
    bridge = (OLD / 'native-bridge.cpp').read_text()
    bridge = bridge.replace('#include "model.cpp"', TRACE + '\n#include "model-traced.cpp"')
    bridge = bridge.replace('int render_schedule(', 'int render_trace(')
    bridge = bridge.replace('int block, double rate) {', 'int block, double rate, double* trace) {\n    traceValues=trace;')
    bridge = bridge.replace('        dsp.process(context);', '        traceCallOffset=offset;\n        dsp.process(context);')
    bridge = bridge.replace('    if (event != eventCount) return 3;', '    traceValues=nullptr;\n    if (event != eventCount) return 3;')
    (OUT / 'bridge.cpp').write_text(bridge)
    sdk = OUT / 'sdk'
    sdk.mkdir()
    for name in ['mpc_plugin.h', 'mpc_vst2_abi.h', 'mpc_resources.h', 'LICENSE']:
        (sdk / name).write_bytes((OLD / 'native208-build/framework' / name).read_bytes())
    (OUT / 'FastApproxMath.h').write_bytes((OLD / 'native208-build/FastApproxMath.h').read_bytes())
    dump(OUT / 'DECLARATION.json', {'scope': 'Read-only own-source trace prompted by one saved quiet output word; no correction, new model, reference output or parameter fit.',
        'source_sha256': sha(source_path), 'condition': str(KEY), 'rate': 96000, 'host_block': 128,
        'frames': [START, START + COUNT], 'fields': FIELDS,
        'guard': 'Complete traced stereo output must match the frozen actual new ARM/native208 WAV bytes before interpreting any trace.',
        'trace': 'Copies of actual HP2, Color input/output/state/coefficients, Gain, measured compressor/limiter intermediates and final output. Color float cast is a diagnostic projection; original Color audio expression is unchanged.',
        'counterfactual_limit': 'Any scalar evaluation using traced HP2 is a one-sample arithmetic diagnostic with reduction held fixed, not a new audio model, render or correction.',
        'floor': 'Do not inject, subtract or assume a reference noise floor. Independent silence-floor study belongs to dynamics.',
        'prohibited': 'No source correction, bypass, reset, coefficient/clock change, per-sample branch, fitting or product/Git/device mutation.'})
    command = ['clang++', '-std=c++17', '-O3', '-shared', '-dynamiclib', '-fvisibility=hidden', '-isystem',
        '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1', '-I' + str(sdk), str(OUT / 'bridge.cpp'), '-o', str(OUT / 'trace.dylib')]
    result = subprocess.run(command, capture_output=True, text=True)
    (OUT / 'compile.log').write_text(result.stdout + result.stderr)
    assert result.returncode == 0, result.stderr
    dump(OUT / 'BUILD.json', {'command': command, 'binary_sha256': sha(OUT / 'trace.dylib'),
        'compiler_version': subprocess.check_output(['clang++', '--version'], text=True)})
    paths = [Path(__file__), source_path, OLD / 'native-bridge.cpp', OLD / 'RESULTS.json', OLD / 'NATIVE-PREDICTIONS-FROZEN.json',
        OLD / 'input-96000/quiet_periodic_multitone.wav', OLD / 'plan-main-fatstack-96000.json', OLD / 'plan-main-reference-96000.json',
        *[OLD / 'renders' / role / KEY for role in ['reference', 'old-arm64', 'new-arm64', 'new-x86_64', 'native208']],
        *[p for p in OUT.iterdir() if p.is_file()], *list(sdk.iterdir())]
    dump(OUT / 'FROZEN-BEFORE.json', {'before_traced_output': True, 'files': {str(p): sha(p) for p in paths}})
    print('Frozen read-only trace/source/bridge/build/condition before traced output.', flush=True)


def check():
    lock = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    for path, digest in lock['files'].items():
        assert sha(path) == digest, path


def word(value):
    return f'0x{int(np.float32(value).view(np.uint32)):08x}'


def evaluate():
    check()
    assert not (OUT / 'RESULTS.json').exists()
    rate, audio = wavfile.read(OLD / 'input-96000/quiet_periodic_multitone.wav')
    rr, actual = wavfile.read(OLD / 'renders/new-arm64' / KEY)
    sr, reference = wavfile.read(OLD / 'renders/reference' / KEY)
    assert rate == rr == sr == 96000 and audio.shape == actual.shape == reference.shape
    initial = np.asarray([.8, 0., 0., .5], np.float32)
    output = np.empty_like(actual)
    trace = np.full((COUNT, 2, len(FIELDS)), np.nan)
    empty_frames = np.empty(0, np.int32)
    empty_values = np.empty(0, np.float32)
    lib = ctypes.CDLL(str(OUT / 'trace.dylib'))
    f32 = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    f64 = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
    i32 = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
    lib.render_trace.argtypes = [ctypes.c_int, f32, f32, f32, ctypes.c_int, i32, f32, ctypes.c_int, ctypes.c_double, f64]
    code = lib.render_trace(len(audio), audio, output, initial, 0, empty_frames, empty_values, 128, 96000., trace)
    assert code == 0
    assert output.tobytes() == actual.tobytes(), 'Read-only trace changed whole output'
    assert np.isfinite(trace).all()
    assert np.array_equal(trace[:, :, FIELDS.index('final_output_float')].astype(np.float32).view(np.uint32), actual[START:START+COUNT].view(np.uint32))
    rows = []
    for index in range(COUNT):
        for channel in [0, 1]:
            values = dict(zip(FIELDS, map(float, trace[index, channel])))
            rows.append({'frame': START + index, 'channel': channel, 'values': values,
                'float_words': {name: word(value) for name, value in values.items()},
                'reference_word': word(reference[START+index, channel]), 'actual_word': word(actual[START+index, channel]),
                'Color_double_minus_HP2': values['Color_output_double'] - values['HP2_output'],
                'Color_cast_equals_HP2': word(values['Color_output_float_cast']) == word(values['HP2_output'])})
    output.tofile(OUT / 'traced-output.f32')
    np.save(OUT / 'trace.npy', trace)
    check()
    dump(OUT / 'RESULTS.json', {'whole_output_bytes_equal': True, 'guard_channel_words': int(actual.size),
        'actual_sha256': sha(OLD / 'renders/new-arm64' / KEY), 'traced_raw_sha256': sha(OUT / 'traced-output.f32'),
        'source_sha256': sha(OUT / 'model.cpp'), 'traced_source_sha256': sha(OUT / 'model-traced.cpp'),
        'rows': rows, 'no_correction_no_fit_no_new_reference': True})
    print(json.dumps({'whole_output_bytes_equal': True, 'guard_channel_words': int(actual.size),
        'affected_frame': next(r for r in rows if r['frame'] == FRAME and r['channel'] == 0)}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['prepare', 'evaluate'])
    globals()[parser.parse_args().stage]()
