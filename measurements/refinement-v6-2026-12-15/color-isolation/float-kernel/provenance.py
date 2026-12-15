#!/usr/bin/env python3
"""Verify the bounded float recovery and complete new-waveform proof."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode=True
import numpy as np

OUT=Path(__file__).resolve().parent


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


before=json.loads((OUT/'frozen-before.json').read_text())
for name,h in before['files'].items():assert sha(Path(name))==h,name
initial=json.loads((OUT/'MODEL-LOCK.json').read_text());lock=json.loads((OUT/'VALIDATION-MODEL-LOCK.json').read_text())
assert sha(OUT/'MODEL-LOCK.json')==lock['initial_model_lock_sha256']
assert sha(OUT/'search-results.json')==initial['search_results_sha256']
assert sha(OUT/'DECLARATION.json')==initial['declaration_sha256']
assert sha(OUT/'run.py')==initial['source_sha256']
assert sha(OUT/'kernel.cpp')==initial['kernel_sha256']==lock['kernel_sha256']
assert sha(OUT/'kernel.dylib')==initial['library_sha256']==lock['library_sha256']
assert sha(OUT/'fresh.py')==lock['source_sha256']
fresh=json.loads((OUT/'fresh-frozen-before.json').read_text());after=json.loads((OUT/'fresh-frozen-after.json').read_text())
for key,value in fresh.items():assert after[key]==value,key
assert sha(OUT/'VALIDATION-MODEL-LOCK.json')==fresh['validation_model_lock_sha256']
assert sha(OUT/'fresh-results.json')==after['results_sha256']
for name,h in fresh['inputs'].items():assert sha(OUT/'fresh-input'/name)==h,name
for name,h in after['reference_outputs'].items():assert sha(OUT/name)==h,name
result=json.loads((OUT/'fresh-results.json').read_text());assert result['all_gate_scalar_checks_pass']
rows=[r for r in result['rows'] if r['endpoint']=='C1' and r['model']=='candidate_381' and r['mode']=='zero_state_no_forcing' and r['probe']!='zero']
assert len(rows)==6 and all(r['audio_bits_equal'] and r['max_error']==0 for r in rows)
assert sum(r['samples'] for r in rows)==98304
spec=importlib.util.spec_from_file_location('verify_color_kernel',OUT/'run.py');core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)
lib=core.library();models=[m for m in lock['models']['C1'] if m['model']!='identity']
tie_checks=[]
for amplitude in [2.**-17,2.**-18]:
    x=np.zeros(core.N,np.float32);x[0]=amplitude
    a,b=[core.render_signal(lib,x,m['coefficients']) for m in models]
    equal=bool(np.array_equal(a.view(np.uint32),b.view(np.uint32)));assert equal
    tie_checks.append({'amplitude':amplitude,'tied_C1_impulse_predictions_audio_bits_equal':equal})
for endpoint in core.ENDPOINTS:
    expected=initial['selected'][endpoint]['bits'][0]
    for case,gain in [('quarter',.25),('eighth',.125)]:
        for probe,amplitude in [('positive_full',2.**-17),('negative_full',-2.**-17),('positive_half',2.**-18),('negative_half',-2.**-18)]:
            observed=np.float32(float(core.read(endpoint,case,probe)[0])/gain/amplitude)
            assert int(observed.view(np.uint32))==expected
record={'scope':'Conditional isolatedC1 excited-signal coefficient/kernel proof. Full zero-history/low-Color failures remain explicit; no production law, gain fit, post-validation model changes or device action.',
    'frozen_dependencies_unchanged':True,'validation_models_unchanged':True,'exact_new_C1_left_samples':98304,
    'C1_impulse_tie_checks':tie_checks,'fresh_reference_wavs':sum(name.endswith('.wav') for name in after['reference_outputs']),
    'files':{str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and p.name!='provenance.json' and '__pycache__' not in p.parts}}
(OUT/'provenance.json').write_text(json.dumps(record,indent=2)+'\n')
print('Verified all frozen data/models;24 b0 corroborations,exact C1 impulse ties,and98,304 exact fresh excited leftsamples.')
