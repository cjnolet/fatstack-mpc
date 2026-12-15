#!/usr/bin/env python3
"""Summarize frozen direct-response identification and fresh validation."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')


before=json.loads((OUT/'frozen-before.json').read_text())
for name,h in before['files'].items():assert sha(Path(name))==h,name
lock=json.loads((OUT/'MODEL-LOCK.json').read_text());fresh=json.loads((OUT/'fresh-frozen-before.json').read_text())
assert sha(OUT/'MODEL-LOCK.json')==fresh['model_lock_sha256']
assert sha(OUT/'direct-identification.json')==lock['identification_sha256']
assert sha(OUT/'run-serialization-corrected.py')==lock['source_sha256']==fresh['source_sha256']
for name,h in fresh['files'].items():assert sha(OUT/name)==h,name
rows=json.loads((OUT/'fresh-results.json').read_text())['rows'];summaries=[];endpoints=[]
for endpoint,models in lock['models'].items():
    fir=next(m for m in models if m['model']=='measured_FIR8192')['response']
    endpoints.append({'endpoint':endpoint,'conditional_FIR_integral8192':float(sum(fir)),
                      'note':'Conditional impulse integral, not an independently established stationary DC gain.'})
    for model in models:
        selected=[r for r in rows if r['endpoint']==endpoint and r['model']==model['model']]
        if not selected:continue
        identity={(r['probe'],r['scalar']):r for r in rows if r['endpoint']==endpoint and r['model']=='identity'}
        summaries.append({'endpoint':endpoint,'model':model['model'],'cases':len(selected),
            'max_raw_error':max(r['raw_max_abs_error'] for r in selected),
            'mean_case_raw_rms':float(np.mean([r['raw_rms_error'] for r in selected])),
            'max_input_normalized_error':max(r['input_normalized_max_error'] for r in selected),
            'raw1e_minus6_passes':sum(r['passes_raw_1e_minus6'] for r in selected),
            'raw1e_minus12_passes':sum(r['passes_raw_1e_minus12'] for r in selected),
            'complete_audio_bits_equal_cases':sum(r['audio_bits_equal'] for r in selected),
            'max_float_ULP_including_near_zero':max(r['max_float_ULP'] for r in selected),
            'max_regressions_vs_identity':sum(r['raw_max_abs_error']>identity[r['probe'],r['scalar']]['raw_max_abs_error'] for r in selected),
            'rms_regressions_vs_identity':sum(r['raw_rms_error']>identity[r['probe'],r['scalar']]['raw_rms_error'] for r in selected)})
prefix_checks=[]
for stage,input_folder,reference in [('training','input','reference'),('fresh','fresh-input','fresh-reference')]:
    for scalar in ['quarter','eighth']:
        for p in (OUT/input_folder).glob('*.wav'):
            _,a=wavfile.read(OUT/reference/scalar/p.name);_,b=wavfile.read(OUT/reference/('C0_'+scalar)/p.name)
            equal=bool(np.array_equal(a[:384000].view(np.uint32),b[:384000].view(np.uint32)))
            assert equal
            prefix_checks.append({'stage':stage,'scalar':scalar,'probe':p.name,'pre_final_step_audio_bits_equal':equal})
report={'scope':'All declared direct-response models; no selection/refit after fresh audio. Quiet absolute passes are not sample equality.',
    'model_lock_sha256':sha(OUT/'MODEL-LOCK.json'),'summaries':summaries,'conditional_impulse_integrals':endpoints,
    'same_prime_C0_control_prefix_checks':prefix_checks,
    'exact_coefficients_identified':False,'production_algorithm_identified':False,
    'interpretation':'C1 models predict fresh low-level waveforms closely. C004/C0 retain larger finite-precision/dynamic residuals. C0 is measurably nontransparent under Color1-to0 history250ms afterstep. No exact original coefficient bits or general control law follows.'}
write(OUT/'summary.json',report)
with (OUT/'fresh-metrics.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
lines=['# Direct Color response: fresh waveform validation','',report['scope'],'',
    '| Endpoint | Frozen model | Worst raw error | Mean raw RMS | Max residual / known scalar-input peak | ≤1e-12 | Complete audio bits equal |',
    '|---|---|---:|---:|---:|---:|---:|']
for r in summaries:
    lines.append(f"| {r['endpoint']} | {r['model']} | {r['max_raw_error']:.9g} | {r['mean_case_raw_rms']:.9g} | {r['max_input_normalized_error']:.9g} | {r['raw1e_minus12_passes']}/{r['cases']} | {r['complete_audio_bits_equal_cases']}/{r['cases']} |")
lines += ['', 'Each endpoint/model has three newly generated waveforms and both exact power-of-two scalar settings. Full16384-sample left windows are compared at original positions and levels. All72 model/scalar/waveform rows pass1e-6, including identity; that tolerance is too loose to establish accuracy at these input levels. None reproduces complete audio bits. No model/coefficients were changed after observing the fresh data.', '',
    'All nonidentity models improve maximum and RMS against identity in all declared comparisons. Differences between models, every raw/normalized error, near-zero-inclusive floatULP maximum and exact-sample count remain in fresh-results.json and fresh-metrics.csv. Large ULP distances can include tiny zero-crossing/tail values; raw maxima and RMS are retained without sample exclusion.', '',
    'The known scalar factors4/8 de-embed only the publicly selected quarter/eighth Gain values. No output scalar is fitted. A fixed measured training-zero trace represents the additive zero-input response; fresh-zero output is not used to adjust predictions. C0 is a separate highColor-to0 history-specific control, not a C0 source proxy.']
(OUT/'REPORT.md').write_text('\n'.join(lines)+'\n')
print('Summarized',len(rows),'fresh model/scalar/waveform rows;',len(prefix_checks),'identical-prime prefix checks.')
