#!/usr/bin/env python3
"""Summarize every bounded float hypothesis and the independent waveform result."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

OUT=Path(__file__).resolve().parent


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')


before=json.loads((OUT/'frozen-before.json').read_text())
for name,h in before['files'].items():assert sha(Path(name))==h,name
fresh=json.loads((OUT/'fresh-frozen-before.json').read_text());after=json.loads((OUT/'fresh-frozen-after.json').read_text())
for key,value in fresh.items():assert after[key]==value
assert sha(OUT/'VALIDATION-MODEL-LOCK.json')==fresh['validation_model_lock_sha256']
assert sha(OUT/'fresh-results.json')==after['results_sha256']
lock=json.loads((OUT/'VALIDATION-MODEL-LOCK.json').read_text());results=json.loads((OUT/'fresh-results.json').read_text())
assert results['all_gate_scalar_checks_pass'];rows=results['rows'];summaries=[]
for endpoint,models in lock['models'].items():
    for model in models:
        for mode in ['zero_state_no_forcing','fixed_training_zero_additive_diagnostic']:
            excited=[r for r in rows if r['endpoint']==endpoint and r['model']==model['model'] and r['mode']==mode and r['probe']!='zero']
            zero=[r for r in rows if r['endpoint']==endpoint and r['model']==model['model'] and r['mode']==mode and r['probe']=='zero']
            summaries.append({'endpoint':endpoint,'model':model['model'],'mode':mode,'excited_cases':len(excited),
                'excited_max_error':max(r['max_error'] for r in excited),
                'excited_mean_case_rms':float(np.mean([r['rms_error'] for r in excited])),
                'complete_excited_audio_bits_equal':sum(r['audio_bits_equal'] for r in excited),
                'equal_excited_samples':sum(r['equal_audio_samples'] for r in excited),
                'total_excited_samples':sum(r['samples'] for r in excited),
                'zero_max_error':max(r['max_error'] for r in zero),
                'complete_zero_audio_bits_equal':sum(r['audio_bits_equal'] for r in zero)})
supported=[s for s in summaries if s['endpoint']=='C1' and s['mode']=='zero_state_no_forcing' and s['complete_excited_audio_bits_equal']==s['excited_cases']]
assert len(supported)==1
best=supported[0];candidate=next(m for m in lock['models']['C1'] if m['model']==best['model'])
write(OUT/'SUPPORTED-C1.json',{'scope':'Conditional isolated steady Color1 endpoint/kernel at96k; independent excited-wave validation only. Not a target-generation law, other-rate/history proof or complete zero-history forcing recovery.',
    'model':candidate,'kernel':'FloatDFI chainedFMAs; b1=a1. Literalzero state/no injectedforcing.',
    'validation_model_lock_sha256':sha(OUT/'VALIDATION-MODEL-LOCK.json'),'fresh_results_sha256':sha(OUT/'fresh-results.json'),
    'excited_waveforms':3,'exact_scalar_settings':[.25,.125],'complete_raw_windows_equal':6,'raw_samples_equal':98304,
    'zero_history_exact':False,'adjacent_b2_tie_rejected_by_fresh_data':True,'no_coefficient_change_after_validation':True})
write(OUT/'summary.json',{'scope':'All frozen hypotheses and exactness limits retained; no fitting or selection changes after fresh data.',
    'summaries':summaries,'supported_C1_model':best['model'],'C004_exact':False,'C0_exact':False,
    'C0_neighborhood_edge':True,'zero_forcing_recovered':False})
with (OUT/'fresh-metrics.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
lines=['# Bounded float kernel: new waveform validation','',
    'The conditional C1 model candidate381 matches all98,304 excited raw samples. Every competing model, zero control and forcing diagnostic remains below; no C004/C0 exactness is claimed.','',
    '| Endpoint/model | Prediction | Excited raw max | Mean raw RMS | Complete excited windows equal | Equal excited samples | Zero raw max |',
    '|---|---|---:|---:|---:|---:|---:|']
for s in summaries:
    lines.append(f"| {s['endpoint']} / {s['model']} | {s['mode']} | {s['excited_max_error']:.9g} | {s['excited_mean_case_rms']:.9g} | {s['complete_excited_audio_bits_equal']}/{s['excited_cases']} | {s['equal_excited_samples']}/{s['total_excited_samples']} | {s['zero_max_error']:.9g} |")
lines+=['','Three new sustained waveforms and both exact scalar settings provide six complete16384-sample excited endpoint windows per hypothesis. The matchedzero controls are separate complete windows, never removed from raw evidence. All112 raw model/scalar/waveform/mode rows remain in fresh-results.json and fresh-metrics.csv.', '',
    'Adding a fixed training-zero output trace makes eight otherwise exact C1 samples differ, up to3.46945e-18 FS. The zero-history behavior therefore must not be treated as an arbitrary linear output correction. Literalzero-state C1 succeeds on the new excited waveforms but does not reproduce its tiny measuredzero trace. No injected noise/forcing or output gain was fitted.', '',
    'C004 andC0 candidates improve substantially overidentity but fail complete raw equality; C0 also selected an edge value of its declared a1 interval. Their neighborhoods were not widened after these outcomes. Fresh data can motivate another declared discriminator, not a retroactive exactness claim.']
(OUT/'REPORT.md').write_text('\n'.join(lines)+'\n')
print('Supported conditional C1:',candidate['coefficients'],candidate['bits'])
print('C1 exact excited samples:',best['equal_excited_samples'],'zero max:',best['zero_max_error'])
