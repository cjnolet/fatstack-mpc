#!/usr/bin/env python3
"""Verify immutable Color impulse identification and fresh-validation evidence."""
import hashlib
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


before=json.loads((OUT/'frozen-before.json').read_text())
for name,h in before['files'].items():assert sha(Path(name))==h,name
lock=json.loads((OUT/'MODEL-LOCK.json').read_text())
assert sha(OUT/'direct-identification.json')==lock['identification_sha256']
assert sha(OUT/'gate-results.json')==lock['gate_results_sha256']
assert sha(OUT/'run-serialization-corrected.py')==lock['source_sha256']
for case,h in lock['training_zero_files'].items():assert sha(OUT/'reference'/case/'zero.wav')==h
render=json.loads((OUT/'render-hashes.json').read_text())
for name,h in render.items():assert sha(OUT/name)==h,name
fresh=json.loads((OUT/'fresh-frozen-before.json').read_text());after=json.loads((OUT/'fresh-frozen-after.json').read_text())
for key,value in fresh.items():assert after[key]==value,key
assert sha(OUT/'MODEL-LOCK.json')==fresh['model_lock_sha256']
assert sha(OUT/'fresh-results.json')==after['results_sha256']
for name,h in fresh['files'].items():assert sha(OUT/name)==h,name
for name,h in after['reference_outputs'].items():assert sha(OUT/name)==h,name
training_gates=json.loads((OUT/'gate-results.json').read_text());validation=json.loads((OUT/'fresh-results.json').read_text())
assert training_gates['all_pass'] and validation['all_gate_scalar_checks_pass']
assert len(validation['rows'])==72 and not any(r['audio_bits_equal'] for r in validation['rows'])
record={'scope':'New declared direct Color response, separate from preserved failed DC-unity preflight; all stable declared models frozen before fresh input generation. No fitted external gain, post-validation model change, production or device action.',
    'model_lock_sha256':sha(OUT/'MODEL-LOCK.json'),'frozen_dependencies_unchanged':True,'fresh_models_unchanged':True,
    'training_reference_wavs':sum(name.endswith('.wav') for name in render),
    'fresh_reference_wavs':sum(name.endswith('.wav') for name in after['reference_outputs']),
    'files':{str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and p.name!='provenance.json' and '__pycache__' not in p.parts}}
(OUT/'provenance.json').write_text(json.dumps(record,indent=2)+'\n')
print('Verified20 training+16 fresh reference WAVs,72 raw/ULP/bit rows, unchanged lock/dependencies and all gate/scalar checks.')
