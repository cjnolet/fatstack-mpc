#!/usr/bin/env python3
"""Unchanged-source output-guarded trace versus conditional H4 reduction words."""
from collections import defaultdict
import ctypes
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
PRIMARY = OUT.parents[1]
ROOT = PRIMARY.parents[2]
SOURCE = ROOT / 'plugins/Fatstack/src/Fatstack.cpp'
SOURCE_SHA = 'ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
NAMES = [(target, arithmetic) for target in ('standard_db_float_target', 'public_fast_db_float_target')
         for arithmetic in ('float_delta_fma_current', 'float_delta_unfused', 'float_weighted_sum_unfused', 'double_delta_fma')]
BRIDGE = r'''
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
static float* traceReduction=nullptr;
static double* traceEnvelope=nullptr;
static double* traceLevel=nullptr;
static float* traceThreshold=nullptr;
static int traceIndex=0,traceCapacity=0;
#include "model-traced.cpp"
#include <vector>
extern "C" int render_trace(int count,const float* input,float* output,float initialFat,int event,
                            float* reduction,double* envelope,double* level,float* threshold){
 mpc::ScopedDenormalsOff denormals;
 Fatstack dsp;dsp.set(0,0.f);dsp.set(1,initialFat*100.f);dsp.set(2,0.f);dsp.set(3,0.f);
 dsp.prepare(96000,64);dsp.reset();
 std::vector<float> left(count),right(count),outLeft(count),outRight(count);
 for(int i=0;i<count;++i){left[i]=input[2*i];right[i]=input[2*i+1];}
 traceReduction=reduction;traceEnvelope=envelope;traceLevel=level;traceThreshold=threshold;
 traceIndex=0;traceCapacity=count;
 for(int offset=0;offset<count;){
  if(offset==event)dsp.set(1,100.f);
  int end=offset+std::min(64,count-offset);if(event>offset)end=std::min(end,event);
  const float* in[]={left.data()+offset,right.data()+offset};float* out[]={outLeft.data()+offset,outRight.data()+offset};
  mpc::ProcessContext context;context.inputs=in;context.outputs=out;context.numInputs=context.numOutputs=2;
  context.numFrames=end-offset;context.sampleRate=96000;dsp.process(context);offset=end;
 }
 traceReduction=nullptr;
 for(int i=0;i<count;++i){output[2*i]=outLeft[i];output[2*i+1]=outRight[i];}
 return traceIndex;
}
'''
PREDICT = r'''
#include "FastApproxMath.h"
#include <cmath>
#include <cstddef>
// EXACT same eight target/arithmetic formulas as the prior locked comparison.
// The accepted envelope comes from unchanged source, not a newly fitted curve.
extern "C" void predict_thresholds(size_t n,int event,float initial,const double* envelope,float* out){
 constexpr float d=.99896240234375f;
 constexpr double P=1.011566162109375*.9885520935058594;
 float state[8]={1,1,1,1,1,1,1,1};double ds[2]={1,1};
 for(size_t i=0;i<n;++i){
  const float fat=event>=0&&int(i)>=event?1.f:initial;
  for(int target=0;target<2;++target){
   const float t=target?fatstackMath::decibels(-34.f*fat):float(std::pow(10.,-34.*double(fat)/20.));
   for(int arithmetic=0;arithmetic<4;++arithmetic){
    const int k=target*4+arithmetic;double actual;
    if(arithmetic==3){const double next=std::fma(double(d),ds[target]-double(t),double(t));ds[target]=next==ds[target]?double(t):next;actual=ds[target];}
    else{const float next=arithmetic==0?std::fma(d,state[k]-t,t):arithmetic==1?t+d*(state[k]-t):d*state[k]+(1.f-d)*t;
     state[k]=next==state[k]?t:next;actual=state[k];}
    const double ratio=envelope[i]/(actual*(P*P));
    out[8*i+k]=ratio>1?fatstackMath::pow(float(ratio),-.9f):1.f;
   }
  }
 }
}
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def real(bits):
    return float(np.asarray(bits, dtype=np.uint32).view(np.float32))


def main():
    before_path = OUT / 'FROZEN-BEFORE.json'
    assert not before_path.exists()
    assert sha(SOURCE) == SOURCE_SHA
    stock = SOURCE.read_text()
    needle = '?fatstackMath::pow(static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max()))),-.9f):1;'
    assert stock.count(needle) == 1
    insertion = '''
                if(traceReduction && traceIndex<traceCapacity){
                    traceReduction[traceIndex]=static_cast<float>(reduction);
                    traceEnvelope[traceIndex]=envelope;traceLevel[traceIndex]=level;
                    traceThreshold[traceIndex]=p[n].threshold;++traceIndex;
                }'''
    (OUT / 'model-frozen.cpp').write_text(stock)
    (OUT / 'model-traced.cpp').write_text(stock.replace(needle, needle + insertion))
    (OUT / 'bridge.cpp').write_text(BRIDGE)
    (OUT / 'predict.cpp').write_text(PREDICT)
    shutil.copy2(PRIMARY / 'FastApproxMath.h', OUT / 'FastApproxMath.h')
    sdk = ROOT.parent / 'mpc-plugin-builder-sdk'
    header_files = sorted((sdk / 'framework').glob('*.h'))
    paths = [Path(__file__), SOURCE, *sorted(OUT.glob('*.cpp')), OUT / 'FastApproxMath.h',
             PRIMARY / 'FROZEN-BEFORE.json', PRIMARY / 'RENDER-PROVENANCE.json', PRIMARY / 'PUBLIC-MAKEUP-PREDICTIONS.json',
             PRIMARY / 'CONSTRAINTS.json', PRIMARY / 'FINAL-AUDIT.json',
             PRIMARY / 'post-primary/reduction-first/RESULTS.json', PRIMARY / 'post-primary/reduction-first/CONSTRAINTS.json',
             ROOT / 'measurements/refinement-v8-2026-12-15/dynamics-isolation/threshold_arithmetic.py', *header_files]
    dump(before_path, {
        'scope': 'Post-primary known-data identification only: unchanged-source output-guarded current reduction words, plus SAME eight threshold predictions with its accepted fixed envelope.',
        'source_sha256': SOURCE_SHA, 'trace_change': 'Read-only copies of reduction/envelope/level/threshold locals; original audio arithmetic unchanged.',
        'audio_guard': 'All9 complete native output arrays must match actual frozen FATSTACK WAV channel words before any reference-word comparison.',
        'prediction_guard': 'Current standard-target/float-delta-FMA prediction must match logged source reduction words on every frame.',
        'reference_coordinates': 'The H4 common necessary-lattice word is a conditional constraint, not an observed internal state. It was never fitted or used to correct audio.',
        'formula_names': NAMES, 'no_new_parameter_fit_or_model_law': True,
        'promotion': 'No promotion from these known-data results; genuinely new validation remains required.',
        'files': {str(p): sha(p) for p in paths}})
    command = ['clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-fno-fast-math', '-shared', '-dynamiclib',
               '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
               '-I' + str(sdk / 'framework'), str(OUT / 'bridge.cpp'), str(OUT / 'predict.cpp'), '-o', str(OUT / 'trace.dylib')]
    r = subprocess.run(command, text=True, capture_output=True)
    (OUT / 'compile.log').write_text(r.stdout + r.stderr)
    dump(OUT / 'BUILD.json', {'command': command, 'returncode': r.returncode})
    r.check_returncode()
    lib = ctypes.CDLL(str(OUT / 'trace.dylib'))
    f32 = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    f64 = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
    lib.render_trace.argtypes = [ctypes.c_int, f32, f32, ctypes.c_float, ctypes.c_int, f32, f64, f64, f32]
    lib.predict_thresholds.argtypes = [ctypes.c_size_t, ctypes.c_int, ctypes.c_float, f64, f32]
    cases = json.loads((PRIMARY / 'FROZEN-BEFORE.json').read_text())['cases']
    traces = {}
    proof = []
    local = OUT / 'generated-local'
    local.mkdir()
    for case in cases:
        for probe in ('w9', 'w11', 'w13'):
            _, input_audio = wavfile.read(PRIMARY / 'input-96000' / (probe + '.wav'))
            _, actual = wavfile.read(PRIMARY / 'renders/fatstack' / case['name'] / (probe + '.wav'))
            n = len(actual);output = np.empty_like(actual);R = np.empty(n, np.float32)
            envelope, level, threshold = np.empty(n), np.empty(n), np.empty(n, np.float32)
            count = lib.render_trace(n, input_audio, output, case['initial_fatness'], case['event'], R, envelope, level, threshold)
            assert count == n
            equal = int(np.count_nonzero(output.view(np.uint32) == actual.view(np.uint32)))
            record = {'case': case['name'], 'probe': probe, 'literal_equal_channel_samples': equal,
                      'channel_samples': actual.size, 'complete_output_bytes_equal': equal == actual.size}
            proof.append(record)
            for suffix, values in (('output', output), ('R', R), ('E', envelope), ('level', level), ('threshold', threshold)):
                np.save(local / (case['name'] + '-' + probe + '-' + suffix + '.npy'), values)
            traces[case['name'], probe] = R, envelope, level, threshold
    dump(OUT / 'OUTPUT-GUARD.json', {'rows': proof, 'all_complete_outputs_literal_equal': all(x['complete_output_bytes_equal'] for x in proof),
                                    'literal_channel_samples': sum(x['channel_samples'] for x in proof)})
    assert all(x['complete_output_bytes_equal'] for x in proof), 'Trace output guard failed; do not interpret reduction comparison'
    common_envelope = traces['F0', 'w9'][1]
    envelopes_equal = all(np.array_equal(trace[1].view(np.uint64), common_envelope.view(np.uint64)) for trace in traces.values())
    assert envelopes_equal
    predictions = {}
    prediction_guard = []
    for case in cases:
        values = np.empty((len(common_envelope), 8), np.float32)
        lib.predict_thresholds(len(common_envelope), case['event'], case['initial_fatness'], common_envelope, values)
        predictions[case['name']] = values
        np.save(local / (case['name'] + '-eight-predictions.npy'), values)
        actual_R = traces[case['name'], 'w9'][0]
        equal = bool(np.array_equal(values[:, 0].view(np.uint32), actual_R.view(np.uint32)))
        prediction_guard.append({'case': case['name'], 'all_frames_current_formula_equals_logged_R_words': equal})
    assert all(row['all_frames_current_formula_equals_logged_R_words'] for row in prediction_guard)
    h4 = json.loads((PRIMARY / 'post-primary/reduction-first/CONSTRAINTS.json').read_text())['rows']
    own = json.loads((PRIMARY / 'CONSTRAINTS.json').read_text())['rows']
    reference_rows = [row for row in h4 if row['role'] == 'reference']
    own_rows = {(row['case'], row['frame']): row for row in own if row['role'] == 'fatstack' and row['model_id'] == 0}
    rows, positive_checks = [], []
    for constraint in reference_rows:
        assert constraint['necessary_public_lattice_word_count'] == 1
        candidates = [word for lo, hi in constraint['common_ranges'] for word in range(lo, hi + 1)
                      if 0x3b800000 <= word <= 0x3f800000 and word % 64 == 0]
        assert len(candidates) == 1
        ref_word = candidates[0];case, frame = constraint['case'], constraint['frame']
        own_constraint = own_rows[case, frame]
        own_candidates = [word for lo, hi in own_constraint['common_ranges'] for word in range(lo, hi + 1)
                          if 0x3b800000 <= word <= 0x3f800000 and word % 64 == 0]
        current_R = traces[case, 'w9'][0]
        current_word = int(current_R[frame].view(np.uint32))
        assert own_candidates == [current_word]
        positive_checks.append((case, frame))
        words = predictions[case][frame].view(np.uint32)
        rows.append({'case': case, 'frame': frame, 'cohort': constraint['cohort'],
                     'conditional_reference_H4_lattice_word': ref_word,
                     'current_source_predicted_R_word': current_word,
                     'eight_prediction_words': [int(x) for x in words],
                     'current_envelope_hex': float(common_envelope[frame]).hex(),
                     'current_threshold_word': int(traces[case, 'w9'][3][frame].view(np.uint32)),
                     'current_source_gain_difference': real(current_word) - real(ref_word)})
    summaries = []
    for index, name in enumerate(NAMES):
        for cohort in ('F0_calibration', 'makeup_transient', 'predicted_makeup_settled'):
            selected = [r for r in rows if r['cohort'] == cohort]
            distance = [abs(r['eight_prediction_words'][index] - r['conditional_reference_H4_lattice_word']) for r in selected]
            difference = [abs(real(r['eight_prediction_words'][index]) - real(r['conditional_reference_H4_lattice_word'])) for r in selected]
            summaries.append({'formula': ':'.join(name), 'cohort': cohort, 'points': len(selected),
                              'exact_R_words': sum(x == 0 for x in distance), 'different_R_words': sum(x != 0 for x in distance),
                              'maximum_absolute_word_distance': max(distance), 'maximum_absolute_gain_difference': max(difference)})
    frozen = json.loads(before_path.read_text())
    assert all(sha(name) == expected for name, expected in frozen['files'].items())
    dump(OUT / 'COMPARISONS.json', {'rows': rows, 'no_gain_fit_or_audio_correction': True})
    dump(OUT / 'RESULTS.json', {'scope': frozen['scope'], 'frozen_before_sha256': sha(before_path),
                               'all9_complete_outputs_literal_equal': True,
                               'literal_audio_channel_samples': sum(x['channel_samples'] for x in proof),
                               'all_current_envelopes_identical_across_controls_and_witnesses': envelopes_equal,
                               'prediction_guard': prediction_guard,
                               'actual_FAT_M0_inference_equals_logged_source_R_points': len(positive_checks),
                               'summaries': summaries, 'comparisons_sha256': sha(OUT / 'COMPARISONS.json'),
                               'binary_sha256': sha(OUT / 'trace.dylib'), 'all_pinned_files_unchanged': True,
                               'promotion': frozen['promotion'], 'no_parameter_fit_no_candidate': True})
    print(json.dumps({'guard_audio_samples': sum(x['channel_samples'] for x in proof), 'summaries': summaries}, indent=2))


if __name__ == '__main__':
    main()
