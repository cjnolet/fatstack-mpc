#!/usr/bin/env python3
"""Separately frozen scalar-boundary and finite-stress safety verification."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import subprocess

import numpy as np

OUT = Path(__file__).resolve().parent
STUDY = OUT.parent
ROOT = STUDY.parents[2]
PRIOR = ROOT / 'measurements/refinement-v7-2026-12-15/candidate/sanitizer/results/baseline.cpp'
RATES = [8000., 16000., 32000., 44099.4, 44100.6, 47999.4, 48000.6, 88200., 95999.4, 96000.6, 192000., 384000.]
BLOCKS = [1, 63, 65, 157]
CASES = [
    {'Output': .8, 'Fatness': 0., 'Color': 0., 'Gain': .5},
    {'Output': 1., 'Fatness': 1., 'Color': 1., 'Gain': 1.},
    {'Output': 0., 'Fatness': .173, 'Color': .117, 'Gain': .071},
]
EXTRA = r'''
  size_t scalarMultiplyChecks=0,scalarSaturationChecks=0,edgeScalarChecks=0;
  auto bits=[](float value){uint32_t result=0;std::memcpy(&result,&value,4);return result;};
  auto real=[](uint32_t value){float result=0;std::memcpy(&result,&value,4);return result;};
  auto multiplication=[&](float a,float b){
   volatile float observed=a*b;
   const float predicted=measuredAudioFloat(double(a)*double(b));
   require(std::isfinite(predicted),"Scalar saturation returned nonfinite result");
   if(std::isfinite(observed))require(bits(predicted)==bits(observed),"Scalar finite multiply rounding differs");
   else {require(predicted==std::copysign(std::numeric_limits<float>::max(),double(a)*double(b)),"Scalar overflow did not saturate");++scalarSaturationChecks;}
   ++scalarMultiplyChecks;
  };
  auto scalarBatch=[&](){
   const uint32_t words[]={0,0x80000000,1,0x80000001,0x007fffff,0x807fffff,0x00800000,0x80800000,
      0x00800001,0x3f7fffff,0x3f800000,0x3f800001,0xbf800000,0x7f7ffffe,0x7f7fffff,0xff7fffff};
   for(auto a:words)for(auto b:words)multiplication(real(a),real(b));
   std::mt19937 randomScalar(20261215);
   for(int i=0;i<100000;++i){
    const uint32_t wa=randomScalar(),wb=randomScalar();
    if((wa&0x7f800000u)==0x7f800000u || (wb&0x7f800000u)==0x7f800000u)continue;
    multiplication(real(wa),real(wb));
   }
   for(double value:{std::numeric_limits<double>::max(),-std::numeric_limits<double>::max(),
       double(std::numeric_limits<float>::max())*2.,-double(std::numeric_limits<float>::max())*2.}){
    require(measuredAudioFloat(value)==std::copysign(std::numeric_limits<float>::max(),value),"Finite scalar input failed saturation");++scalarSaturationChecks;
   }
  };
  scalarBatch();
  {mpc::ScopedDenormalsOff denormals;scalarBatch();}
  for(double rate:{8000.,44100.,48000.,96000.,192000.,384000.})for(int block:{0,1,63,64,65,127,128,129,1024}){
   Fatstack dsp;dsp.set(0,6);dsp.set(1,100);dsp.set(2,100);dsp.set(3,24);dsp.prepare(rate,1024);
   std::vector<float> left(block+2,.125f),right(block+2,-.25f),outLeft(block+2,12345.f),outRight(block+2,-12345.f);
   const float* inputs[]={left.data()+1,right.data()+1};float* outputs[]={outLeft.data()+1,outRight.data()+1};
   mpc::ProcessContext context;context.inputs=inputs;context.outputs=outputs;context.numInputs=context.numOutputs=2;context.numFrames=block;context.sampleRate=rate;
   for(int pass=0;pass<8;++pass){
    if(block){left[1]=pass==0?std::numeric_limits<float>::max():pass==1?-std::numeric_limits<float>::max():
      pass==2?std::numeric_limits<float>::quiet_NaN():pass==3?std::numeric_limits<float>::infinity():.125f;
      right[1]=pass==4?-std::numeric_limits<float>::infinity():-.25f;}
    dsp.process(context);
    require(outLeft.front()==12345.f&&outLeft.back()==12345.f&&outRight.front()==-12345.f&&outRight.back()==-12345.f,"Scalar edge buffer overrun");
    for(int i=0;i<block;++i){require(std::isfinite(outputs[0][i])&&std::isfinite(outputs[1][i]),"Nonfinite scalar edge audio");edgeScalarChecks+=2;}
   }
  }
  std::cerr<<"SCALAR_SAFETY {\"multiply_checks\":"<<scalarMultiplyChecks<<",\"saturation_checks\":"<<scalarSaturationChecks
    <<",\"edge_output_checks\":"<<edgeScalarChecks<<",\"default_and_denormals_off\":true,\"status\":\"PASS\"}\n";
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, data):
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def api():
    spec = importlib.util.spec_from_file_location('frozen_scalar_graph', STUDY / 'run.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.check()
    return mod.api


def prepare():
    assert not (OUT / 'FROZEN-BEFORE.json').exists()
    api()
    text = PRIOR.read_text()
    prior_include = '#include "' + str(PRIOR.parent / 'Fatstack.cpp') + '"'
    assert text.count(prior_include) == 1
    text = text.replace(prior_include, '#include "../H1.cpp"')
    assert text.count(' try {') == 1
    text = text.replace(' try {', ' try {' + EXTRA)
    (OUT / 'sanitizer.cpp').write_text(text)
    rng = np.random.default_rng(20261215)
    input_audio = rng.uniform(-2., 2., (32771, 2)).astype(np.float32)
    input_audio[0:9, 0] = [np.finfo(np.float32).max, -np.finfo(np.float32).max, np.inf, -np.inf, np.nan, 0., -0., np.nextafter(np.float32(0), np.float32(1)), -.25]
    input_audio[0:9, 1] = input_audio[0:9, 0][::-1]
    input_audio.tofile(OUT / 'fallback-input.f32')
    dump(OUT / 'DECLARATION.json', {
        'scope': 'Functional safety only after scalar known-data selection; no reference or fitting.',
        'sanitizer': 'Reuse entire established baseline table/stress/alias/nonfinite harness unchanged except source include; add exact float multiply/saturation and 0/63/64/65/127/128/129/1024-frame buffer-edge checks.',
        'scalar_multiply': 'Finite float corner-word Cartesian product plus deterministic random float words, under default and ScopedDenormalsOff modes. Compare bitwise against volatile direct float multiply when finite; require signed float-max saturation on overflow.',
        'fallback': {'rates': RATES, 'blocks': BLOCKS, 'cases': CASES, 'input': '32771 stereo frames from PCG64 seed 20261215 uniform(-2,2), then declared finite-extreme/nonfinite/subnormal prefix.',
            'events': [{'frame': 8192, 'parameters': {'Output': .317, 'Fatness': .791, 'Color': .111, 'Gain': .911}},
                       {'frame': 16384, 'parameters': {'Output': .8, 'Fatness': 0., 'Color': 0., 'Gain': .5}}],
            'gate': 'Every H1 output sample finite and every complete H1 output byte equal to H0; all these rates have identifiedHpPair=0.'},
        'source_sha256': sha(STUDY / 'H1.cpp'), 'no_source_or_model_change': True,
    })
    flags = ['clang++', '-std=c++17', '-O1', '-g', '-fno-omit-frame-pointer', '-fsanitize=address,undefined,float-cast-overflow',
             '-fno-sanitize-recover=all', '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1', '-I' + str(STUDY / 'sdk')]
    command = flags + [str(OUT / 'sanitizer.cpp'), '-o', str(OUT / 'sanitizer')]
    result = subprocess.run(command, capture_output=True, text=True)
    (OUT / 'compile.log').write_text(result.stdout + result.stderr)
    assert result.returncode == 0, result.stderr
    dump(OUT / 'BUILD.json', {'command': command, 'returncode': result.returncode, 'binary_sha256': sha(OUT / 'sanitizer')})
    paths = [Path(__file__), PRIOR, OUT / 'sanitizer.cpp', OUT / 'fallback-input.f32', OUT / 'DECLARATION.json', OUT / 'BUILD.json', OUT / 'compile.log', OUT / 'sanitizer',
        STUDY / 'H0.cpp', STUDY / 'H1.cpp', STUDY / 'FastApproxMath.h', STUDY / 'FROZEN-BEFORE.json', STUDY / 'POLICY-UPDATE-BEFORE.json',
        STUDY / 'native-build/H0/render.dylib', STUDY / 'native-build/H1/render.dylib', ROOT / 'tools/validate_idle_gate_regression_v5.py', *list((STUDY / 'sdk').iterdir())]
    dump(OUT / 'FROZEN-BEFORE.json', {'before_safety_output': True, 'files': {str(p): sha(p) for p in paths},
        'compiler_version': subprocess.check_output(['clang++', '--version'], text=True)})
    print('Frozen safety harness, build and deterministic fallback input before safety outputs.', flush=True)


def check():
    api()
    lock = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    for path, digest in lock['files'].items():
        assert sha(path) == digest, path


def evaluate():
    check()
    assert not (OUT / 'RESULTS.json').exists()
    env = dict(os.environ, ASAN_OPTIONS='detect_leaks=1:halt_on_error=1', UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
    result = subprocess.run([str(OUT / 'sanitizer')], capture_output=True, text=True, env=env)
    (OUT / 'sanitizer.stdout.log').write_text(result.stdout)
    (OUT / 'sanitizer.stderr.log').write_text(result.stderr)
    dump(OUT / 'SANITIZER-RUN.json', {'returncode': result.returncode, 'stdout_sha256': sha(OUT / 'sanitizer.stdout.log'), 'stderr_sha256': sha(OUT / 'sanitizer.stderr.log')})
    result.check_returncode()
    assert '"status":"PASS"' in result.stdout and 'SCALAR_SAFETY' in result.stderr
    engine = api()
    renderers = {m: engine.NativeRenderer(STUDY / 'native-build' / m / 'render.dylib') for m in ['H0', 'H1']}
    audio = np.fromfile(OUT / 'fallback-input.f32', np.float32).reshape((-1, 2))
    plan = json.loads((OUT / 'DECLARATION.json').read_text())['fallback']
    rows = []
    for rate in RATES:
        for block in BLOCKS:
            for index, params in enumerate(CASES):
                output = {m: engine.render_audio(r, audio, rate, block, params, plan['events']) for m, r in renderers.items()}
                assert np.isfinite(output['H1']).all(), (rate, block, index)
                exact = output['H0'].tobytes() == output['H1'].tobytes()
                rows.append({'rate': rate, 'block': block, 'case': index, 'exact': exact, 'finite': True, 'channel_samples': output['H1'].size,
                    'H0_sha256': hashlib.sha256(output['H0'].tobytes()).hexdigest(), 'H1_sha256': hashlib.sha256(output['H1'].tobytes()).hexdigest()})
    check()
    dump(OUT / 'RESULTS.json', {'sanitizer_pass': True, 'all_fallback_outputs_exact': all(r['exact'] for r in rows),
        'fallback_cases': len(rows), 'fallback_channel_samples': sum(r['channel_samples'] for r in rows), 'rows': rows,
        'no_fit_no_reference_no_source_change': True})
    print(json.dumps({'sanitizer_returncode': result.returncode, 'all_fallback_outputs_exact': all(r['exact'] for r in rows), 'fallback_cases': len(rows)}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['prepare', 'evaluate'])
    globals()[parser.parse_args().stage]()
