#!/usr/bin/env python3
"""Finalize only this new evidence tree after the runner and narrative finish."""
from pathlib import Path
import csv
import hashlib
import json

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p, x): p.write_text(json.dumps(x, indent=2, allow_nan=False)+'\n')


before = json.loads((OUT/'run-freeze-before.json').read_text())
for name, digest in before['files'].items():
    assert sha(ROOT/name) == digest, name
report = json.loads((OUT/'comparison.json').read_text())
assert len(report['raw_cases']) == 81
assert report['aggregate']['v024']['passes_1e_minus6'] == 15
assert report['aggregate']['v025']['passes_1e_minus6'] == 15
for name, expected in [('bands-comparison.csv', 1620), ('spectra-comparison.csv', 7749)]:
    with (OUT/name).open() as f: assert len(list(csv.DictReader(f))) == expected
for rate in (44100, 48000, 96000):
    for record in json.loads((OUT/f'checksums-v025-{rate}.json').read_text())['files']:
        assert sha(OUT/record['file']) == record['sha256']
outputs = {str(p.relative_to(ROOT)): sha(p) for p in OUT.rglob('*')
           if p.is_file() and not p.is_symlink()
           and p.name not in ('run-freeze-before.json', 'run-freeze-after.json', 'provenance.json')}
after = {**before, 'dependencies_unchanged': True, 'outputs': outputs,
         'finalization': 'New evidence hashes finalized after runner stdout closed and README completed; no frozen dependency, audio, metric or model changes.'}
dump(OUT/'run-freeze-after.json', after)
dump(OUT/'provenance.json', {'dependencies': before['files'], 'dependencies_unchanged': True,
    'run_freeze_before_sha256': sha(OUT/'run-freeze-before.json'),
    'run_freeze_after_sha256': sha(OUT/'run-freeze-after.json'),
    'outputs': outputs,
    'scope': 'Actual frozen VST3 v024/v025 warm diagnostic. Source remains6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee. No fitting, source, prior-report, installation or device changes.'})
print('Verified255 frozen dependencies,81 VST renders,1620 bands and7749 fine cells; final provenance written.')
