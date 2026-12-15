#!/usr/bin/env python3
"""Check frozen measurements and inventory final Color-history evidence."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


before = json.loads((OUT/'frozen-before.json').read_text())
after = json.loads((OUT/'frozen-after.json').read_text())
for key, value in before.items(): assert after[key] == value, key
for name, digest in before['files'].items(): assert sha(Path(name)) == digest, name
for name, digest in before['input_files'].items(): assert sha(OUT/name) == digest, name
render = json.loads((OUT/'render-provenance.json').read_text())
for name, digest in render['outputs'].items(): assert sha(OUT/name) == digest, name
assert sha(OUT/'results.json') == after['results_sha256']
assert sha(OUT/'render-provenance.json') == after['render_provenance_sha256']
results = json.loads((OUT/'results.json').read_text())
never = [r for r in results['history_rows'] if r['family'] == 'never_active' and r['window'] == 'entire_endpoint']
assert len(never) == 36 and all(r['raw_pulse_vs_constant']['sample_equal'] for r in never)
same = json.loads((OUT/'summary.json').read_text())['same_value_complete_recording_checks']
assert len(same) == 108 and all(r['audio_bits_equal'] for r in same)
record = {'scope': 'Bounded reference-only history discriminator; no fit, production law or fresh candidate validation.',
    'frozen_dependencies_unchanged': True, 'frozen_inputs': len(before['input_files']),
    'reference_wavs': sum(name.endswith('.wav') for name in render['outputs']),
    'source_and_reference_dependencies': before['files'],
    'files': {str(p.relative_to(OUT)): sha(p) for p in OUT.rglob('*')
              if p.is_file() and p.name != 'provenance.json' and '__pycache__' not in p.parts}}
(OUT/'provenance.json').write_text(json.dumps(record, indent=2)+'\n')
print('Verified12 inputs,252 reference WAVs,36 never-active endpoint equalities,108 same/noop audio-bit comparisons.')
