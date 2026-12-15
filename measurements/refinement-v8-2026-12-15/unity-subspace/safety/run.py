#!/usr/bin/env python3
"""Separately frozen identity-subspace, fallback and finite-stress safety verification."""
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
EXTRA = '\n  size_t identityChecks=0,falsePredicateChecks=0;\n  auto bits64=[](double value){uint64_t result=0;std::memcpy(&result,&value,8);return result;};\n  auto equalState=[&](const Biquad& a,const Biquad& b){return bits64(a.x1)==bits64(b.x1)&&bits64(a.x2)==bits64(b.x2)&&bits64(a.y1)==bits64(b.y1)&&bits64(a.y2)==bits64(b.y2);};\n  const double inputs[]={0.,-0.,1.,-1.,double(std::numeric_limits<float>::max()),-double(std::numeric_limits<float>::max()),double(std::numeric_limits<float>::denorm_min())};\n  std::mt19937 identityRandom(20261216);\n  std::uniform_real_distribution<double> identityValue(-.25,.25);\n  for(double a1:{-1.9963130168105834,-1.5,-.5,0.,.5}){\n   Biquad b;b.c={1.,a1,.9963198580869734,a1,.9963198580869734};b.x1=b.y1=.125;b.x2=b.y2=-.25;\n   for(int n=0;n<10000;++n){const double x=n<7?inputs[n]:identityValue(identityRandom);const double y=b.processUnityAware(x);\n    require(bits64(x)==bits64(y),"Exact identity subspace changed input word");require(bits64(b.x1)==bits64(b.y1)&&bits64(b.x2)==bits64(b.y2),"Exact identity subspace lost equal histories");++identityChecks;}\n  }\n  {Biquad b;b.c={1.,0.,0.,0.,0.};b.x1=0.;b.y1=-0.;b.x2=-0.;b.y2=0.;const double y=b.processUnityAware(-0.);\n   require(bits64(y)==bits64(-0.),"Identity signed-zero input sign lost");require(bits64(b.x1)==bits64(b.y1)&&bits64(b.x2)==bits64(b.y2),"Identity signed-zero histories differ");++identityChecks;}\n  for(int n=0;n<1000;++n)for(int variant=0;variant<6;++variant)for(double x:inputs){\n   Biquad original;original.c={1.,-1.9963130168105834,.9963198580869734,-1.9963130168105834,.9963198580869734};\n   original.x1=original.y1=.5+identityValue(identityRandom);original.x2=original.y2=-.5+identityValue(identityRandom);\n   if(variant==0)original.c.b0=std::nextafter(1.,2.);\n   if(variant==1)original.c.b1=std::nextafter(original.c.a1,0.);\n   if(variant==2)original.c.b2=std::nextafter(original.c.a2,2.);\n   if(variant==3)original.y1=std::nextafter(original.x1,2.);\n   if(variant==4)original.y2=std::nextafter(original.x2,-2.);\n   if(variant==5){original.y1+=.125;original.y2-=.25;}\n   Biquad aware=original;\n   require(!(aware.c.b0==1.&&aware.c.b1==aware.c.a1&&aware.c.b2==aware.c.a2&&aware.x1==aware.y1&&aware.x2==aware.y2),"Tail fixture accidentally entered identity subspace");\n   const double expected=original.process(x),actual=aware.processUnityAware(x);\n   require(bits64(expected)==bits64(actual)&&equalState(original,aware),"False-predicate path differs from original process");++falsePredicateChecks;\n  }\n  std::cerr<<"UNITY_SAFETY {\\"identity_checks\\":"<<identityChecks<<",\\"false_predicate_checks\\":"<<falsePredicateChecks<<",\\"status\\":\\"PASS\\"}\\n";\n'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, data):
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def api():
    spec = importlib.util.spec_from_file_location('frozen_scalar_graph', STUDY / 'evaluate.py')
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
        'scope': 'Functional safety of one exact identity-subspace hypothesis; no reference recording or fitting.',
        'sanitizer': 'Reuse entire established baseline table/stress/alias/nonfinite harness unchanged except source include; add exact-identity and original-false-predicate state/output word checks, including one-ULP unequal histories.',
        'identity_subspace': '50001 exact-input/state checks including signed zeros;42000 false-predicate comparisons against original process, covering nonunity coefficient and one-ULP or larger unequal audio histories.',
        'fallback': {'rates': RATES, 'blocks': BLOCKS, 'cases': CASES, 'input': '32771 stereo frames from PCG64 seed 20261215 uniform(-2,2), then declared finite-extreme/nonfinite/subnormal prefix.',
            'events': [{'frame': 8192, 'parameters': {'Output': .317, 'Fatness': .791, 'Color': .111, 'Gain': .911}},
                       {'frame': 16384, 'parameters': {'Output': .8, 'Fatness': 0., 'Color': 0., 'Gain': .5}}],
            'gate': 'Every H1 output sample finite and every complete H1 output byte equal to H0; all these rates have identifiedHpPair=0.'},
        'source_sha256': sha(STUDY / 'H1.cpp'), 'no_source_or_model_change': True,
    })
    flags = ['clang++', '-std=c++17', '-O1', '-g', '-fno-omit-frame-pointer', '-fsanitize=address,undefined,float-cast-overflow',
             '-fno-sanitize-recover=all', '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1', '-I' + str(STUDY / 'sdk/broad1056')]
    command = flags + [str(OUT / 'sanitizer.cpp'), '-o', str(OUT / 'sanitizer')]
    result = subprocess.run(command, capture_output=True, text=True)
    (OUT / 'compile.log').write_text(result.stdout + result.stderr)
    assert result.returncode == 0, result.stderr
    dump(OUT / 'BUILD.json', {'command': command, 'returncode': result.returncode, 'binary_sha256': sha(OUT / 'sanitizer')})
    paths = [Path(__file__), PRIOR, OUT / 'sanitizer.cpp', OUT / 'fallback-input.f32', OUT / 'DECLARATION.json', OUT / 'BUILD.json', OUT / 'compile.log', OUT / 'sanitizer',
        STUDY / 'H0.cpp', STUDY / 'H1.cpp', STUDY / 'FastApproxMath.h', STUDY / 'FROZEN-BEFORE.json', STUDY / 'DECLARATION.json',
        STUDY / 'native-build/broad1056/H0/render.dylib', STUDY / 'native-build/broad1056/H1/render.dylib', ROOT / 'tools/validate_idle_gate_regression_v5.py', *list((STUDY / 'sdk/broad1056').iterdir())]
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
    env = dict(os.environ, ASAN_OPTIONS='detect_leaks=0:halt_on_error=1', UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
    result = subprocess.run([str(OUT / 'sanitizer')], capture_output=True, text=True, env=env)
    (OUT / 'sanitizer.stdout.log').write_text(result.stdout)
    (OUT / 'sanitizer.stderr.log').write_text(result.stderr)
    dump(OUT / 'SANITIZER-RUN.json', {'returncode': result.returncode, 'stdout_sha256': sha(OUT / 'sanitizer.stdout.log'), 'stderr_sha256': sha(OUT / 'sanitizer.stderr.log')})
    result.check_returncode()
    assert '"status":"PASS"' in result.stdout and 'UNITY_SAFETY' in result.stderr
    engine = api()
    renderers = {m: engine.NativeRenderer(STUDY / 'native-build/broad1056' / m / 'render.dylib') for m in ['H0', 'H1']}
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
