#!/usr/bin/env python3
"""Exploratory no-fit threshold arithmetic comparison on the frozen v8 probe."""
import ctypes
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
MODELS = [(target, arithmetic) for target in ('standard_db_float_target', 'public_fast_db_float_target')
          for arithmetic in ('float_delta_fma_current', 'float_delta_unfused', 'float_weighted_sum_unfused', 'double_delta_fma')]
CPP = r'''
#include "FastApproxMath.h"
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstring>
extern "C" void thresholds(size_t n,int event,float initial,const double* baseline,double* output) {
 constexpr float d=.99896240234375f;
 constexpr double P=1.011566162109375*.9885520935058594;
 float state[8]={1,1,1,1,1,1,1,1};double ds[2]={1,1},envelope=0;
 for(size_t i=0;i<n;++i){
  float fat=int(i)>=event&&event>=0?1.f:initial;
  double level=std::max(std::abs(baseline[2*i]),std::abs(baseline[2*i+1]));
  envelope=std::fma(level>envelope?.00839442:.0006889700889587402,level-envelope,envelope);
  output[17*i]=envelope;
  for(int target=0;target<2;++target){
   float t=target?fatstackMath::decibels(-34.f*fat):float(std::pow(10.,-34.*double(fat)/20.));
   for(int arithmetic=0;arithmetic<4;++arithmetic){
    int k=target*4+arithmetic;double actual;
    if(arithmetic==3){double next=std::fma(double(d),ds[target]-double(t),double(t));ds[target]=next==ds[target]?double(t):next;actual=ds[target];}
    else{
     float next=arithmetic==0?std::fma(d,state[k]-t,t):arithmetic==1?t+d*(state[k]-t):d*state[k]+(1.f-d)*t;
     state[k]=next==state[k]?t:next;actual=state[k];
    }
    double ratio=envelope/(actual*(P*P));
    output[17*i+1+k]=actual;
    output[17*i+9+k]=ratio>1?double(fatstackMath::pow(float(ratio),-.9f)):1.;
   }
  }
 }
}
extern "C" void inverse(double low,double high,double* result){
 const double middle=(low+high)*.5;
 const float center=float(std::pow(middle,-1./.9));uint32_t bits;std::memcpy(&bits,&center,4);
 const uint32_t first=std::max(0x3f800000u,bits-32768u),last=bits+32768u;
 uint32_t lo=0,hi=0,count=0;double nearest=1e300,nearestRatio=0,nearestGain=0;
 for(uint32_t word=first;word<=last;++word){
  float ratio;std::memcpy(&ratio,&word,4);const double gain=fatstackMath::pow(ratio,-.9f);
  if(gain>=low&&gain<=high){if(!count)lo=word;hi=word;++count;}
  const double error=std::max(std::max(low-gain,gain-high),0.);
  if(error<nearest){nearest=error;nearestRatio=ratio;nearestGain=gain;}
 }
 float rlo=0,rhi=0;if(count){std::memcpy(&rlo,&lo,4);std::memcpy(&rhi,&hi,4);}
 result[0]=rlo;result[1]=rhi;result[2]=count;result[3]=nearest;result[4]=nearestRatio;result[5]=nearestGain;
}
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    declaration = OUT / 'THRESHOLD-ARITHMETIC-BEFORE.json'
    assert not declaration.exists()
    source = OUT / 'public-math/thresholds.cpp'
    source.write_text(CPP)
    dump(declaration, {
        'scope': 'Exploratory algebra/precision comparison prompted by frozen v8 residual; not new validation or candidate selection.',
        'models': MODELS, 'coefficient_fit': False, 'attack_release_unchanged': True,
        'control_decay_unchanged': True, 'makeup_taken_from_actual_weak_reference': True,
        'input': 'Frozen actual F0 strong reference, no limiter inversion; 7 unique block1 cases. Other blocks are duplicates, not independent evidence.',
        'inverse_samples': 'Each nonzero-F case: event+1024/+2048/+4096 and the prior fixed-envelope worst frame, if observed reduction<.999. F100 uses event0.',
        'inverse': 'Enumerate public pow on positive float ratio words within±32768words of ordinary inverse; retain min/max compatible words under conditional scalar output-quantization bounds. State/envelope coordinates remain assumptions.',
        'files': {str(OUT / 'FROZEN-BEFORE.json'): sha(OUT / 'FROZEN-BEFORE.json'),
                  str(OUT / 'RESULTS.json'): sha(OUT / 'RESULTS.json'), str(source): sha(source),
                  str(Path(__file__)): sha(__file__), str(OUT / 'public-math/FastApproxMath.h'): sha(OUT / 'public-math/FastApproxMath.h')},
    })
    command = ['clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-fno-fast-math', '-shared', '-dynamiclib',
               '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
               str(source), '-o', str(OUT / 'public-math/thresholds.dylib')]
    result = subprocess.run(command, text=True, capture_output=True)
    (OUT / 'public-math/thresholds-compile.log').write_text(result.stdout + result.stderr)
    result.check_returncode()
    lib = ctypes.CDLL(str(OUT / 'public-math/thresholds.dylib'))
    pointer = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
    lib.thresholds.argtypes = [ctypes.c_size_t, ctypes.c_int, ctypes.c_float, pointer, pointer]
    lib.inverse.argtypes = [ctypes.c_double, ctypes.c_double, pointer]
    frozen = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    initial = json.loads((OUT / 'RESULTS.json').read_text())
    def wave(case, probe):
        return wavfile.read(OUT / 'renders/reference/b1' / case / (probe + '.wav'))[1]
    base = np.ascontiguousarray(wave('F0', 'strong_right_key'), dtype=np.float64)
    rows, inverse_rows = [], []
    for case in frozen['cases']:
        name = case['name'];weak = wave(name, 'weak_uncompressed');strong = wave(name, 'strong_right_key')
        traces = np.empty((len(base), 17), dtype=np.float64)
        lib.thresholds(len(base), case['event'], case['initial_fatness'], base, traces)
        for index, model in enumerate(MODELS):
            prediction = np.asarray(weak[:, 0].astype(float) * traces[:, 9 + index], dtype=np.float32)
            difference = prediction.astype(float) - strong[:, 0].astype(float)
            rows.append({'case': name, 'target': model[0], 'arithmetic': model[1],
                         'max_abs_error_fs': float(np.max(abs(difference))),
                         'rmse_fs': float(np.sqrt(np.mean(difference * difference))),
                         'samples_over1e_minus6': int(np.count_nonzero(abs(difference) > 1e-6))})
        if name == 'F0':
            continue
        prior = next(r for r in initial['rows'] if r['block'] == 1 and r['case'] == name)
        event = max(case['event'], 0)
        points = sorted({event + 1024, event + 2048, event + 4096, prior['worst_fixed_envelope_frame']})
        for frame in points:
            x, y = abs(weak[frame, 0]), abs(strong[frame, 0])
            observed = float(y / x)
            if observed >= .999:
                inverse_rows.append({'case': name, 'frame': frame, 'observed_reduction': observed,
                                     'status': 'Uncompressed/nearunity: no inverse constraint'})
                continue
            low_x = (float(x) + float(np.nextafter(x, np.float32(0)))) * .5
            high_x = (float(x) + float(np.nextafter(x, np.float32(np.inf)))) * .5
            low_y = (float(y) + float(np.nextafter(y, np.float32(0)))) * .5
            high_y = (float(y) + float(np.nextafter(y, np.float32(np.inf)))) * .5
            low, high = low_y / high_x, high_y / low_x
            result = np.empty(6, dtype=np.float64)
            lib.inverse(low, high, result)
            P = 1.011566162109375 * .9885520935058594
            env = traces[frame, 0]
            inverse_rows.append({'case': name, 'frame': frame, 'observed_reduction': observed,
                                 'conditional_reduction_interval': [low, high],
                                 'compatible_public_pow_float_words': int(result[2]),
                                 'compatible_ratio_minmax': result[:2].tolist() if result[2] else None,
                                 'conditional_effective_threshold_interval': [float(env / (result[1] * P * P)), float(env / (result[0] * P * P))] if result[2] else None,
                                 'nearest_public_pow_interval_error': float(result[3]),
                                 'nearest_ratio': float(result[4]), 'nearest_gain': float(result[5]),
                                 'fixed_envelope': float(env),
                                 'model_thresholds': {':'.join(model): float(traces[frame, 1 + k]) for k, model in enumerate(MODELS)}})
    summary = []
    for target, arithmetic in MODELS:
        selected = [r for r in rows if r['target'] == target and r['arithmetic'] == arithmetic and r['case'] != 'F0']
        summary.append({'target': target, 'arithmetic': arithmetic, 'unique_nonzero_F_cases': len(selected),
                        'mean_recording_rmse_fs': float(np.mean([r['rmse_fs'] for r in selected])),
                        'worst_max_error_fs': max(r['max_abs_error_fs'] for r in selected),
                        'samples_over1e_minus6': sum(r['samples_over1e_minus6'] for r in selected)})
    after = json.loads(declaration.read_text())
    assert all(sha(name) == digest for name, digest in after['files'].items())
    dump(OUT / 'THRESHOLD-ARITHMETIC-RESULTS.json', {
        'declaration_sha256': sha(declaration), 'summary': summary, 'rows': rows, 'conditional_inverse_constraints': inverse_rows,
        'limitation': 'Exploratory no-fit diagnostics on one frozen probe. All variants retain fixed accepted envelope; no unique stage attribution, new validation, candidate promotion or exact reference claim.'})
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
