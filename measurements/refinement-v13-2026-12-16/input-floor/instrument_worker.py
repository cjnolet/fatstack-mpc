#!/usr/bin/env python3
"""Separate interpreter reuses unchanged frozen V12 predicates, never a renderer."""
from pathlib import Path
import hashlib
import json
import sys
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
V12 = HERE.parents[1] / 'refinement-v12-2026-12-16'
STUDY = V12 / 'color25-direct-ftz'


def sha(path):
    result = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            result.update(block)
    return result.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


frozen = read(HERE / 'FROZEN-BEFORE-BUILD.json')
for path, digest in frozen['files'].items():
    assert sha(path) == digest, path
go = read(HERE / 'ROOT-GO.json')
assert go['frozen_before_build_sha256'] == sha(HERE / 'FROZEN-BEFORE-BUILD.json') and 'assessment' in go['stages']
assert go.get('compiled_lock_sha256') == sha(HERE / 'COMPILED-BEFORE-OUTPUT.json')
assert go.get('baseline_parity_sha256') == sha(HERE / 'BASELINE-PARITY.json')
outputs = read(HERE / 'OUTPUTS-FROZEN.json')
assert outputs['source_freeze_sha256'] == sha(HERE / 'FROZEN-BEFORE-BUILD.json') and outputs['outputs'] == 846
assert outputs['compiled_lock_sha256'] == sha(HERE / 'COMPILED-BEFORE-OUTPUT.json')
assert outputs['baseline_parity_sha256'] == sha(HERE / 'BASELINE-PARITY.json')
for path, digest in outputs['files'].items():
    assert sha(path) == digest, path
sys.path.insert(0, str(STUDY))
import prepare as old
import predicates
import numpy as np
assert Path(old.__file__).resolve() == (STUDY / 'prepare.py').resolve()
assert Path(predicates.__file__).resolve() == (STUDY / 'predicates.py').resolve()
arrays = {}
for job in old.jobs():
    for scalar in ['quarter', 'eighth']:
        for probe in job['probes']:
            path = HERE / 'renders/input-floor/color25' / job['name'] / scalar / probe
            arrays[job['name'], scalar, probe] = old.load(path, job)
# This role deliberately applies the fixed inherited reference-floor predicate;
# canonical/native b=0 remains part of the separate mandatory baseline proof.
gates = predicates.evaluate('reference', arrays)
receipt = dict(source_freeze_sha256=sha(HERE / 'FROZEN-BEFORE-BUILD.json'),
    output_lock_sha256=sha(HERE / 'OUTPUTS-FROZEN.json'), gates=gates,
    unchanged_V12_predicate_source_sha256=sha(STUDY / 'predicates.py'),
    candidate_assessed_with_fixed_reference_floor_predicate=True,
    no_plugin_renderer_or_DSP_library_loaded=True, no_new_reference_or_fit=True)
def scalar(value):
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)
with (HERE / 'INSTRUMENT-GATES.json').open('x') as stream:
    stream.write(json.dumps(receipt, indent=2, allow_nan=False,
        default=scalar) + '\n')
print(json.dumps({'all10_instrument_gates': gates['all_pass'], 'receipt_sha256': sha(HERE / 'INSTRUMENT-GATES.json')}))
