#!/usr/bin/env python3
"""Root authorizes only freeze/synthetic/inputs/native/actual; reference held."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

OUT = Path(__file__).resolve().parent
PROBE = OUT.parent / 'gain-wake-probe'
REVIEW = OUT.parent / 'gain-wake-probe-review/SOURCE-REVIEW.json'
PYTHON = '/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python'

def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as stream:
        for data in iter(lambda: stream.read(1 << 20), b''):
            h.update(data)
    return h.hexdigest()

def dump(p, value):
    encoded = json.dumps(value, indent=2, allow_nan=False) + '\n'
    with p.open('x') as stream:
        stream.write(encoded)

def execute(stage, tail, guard=None):
    command = [PYTHON, '-B', str(PROBE / tail[0]), *tail[1:]]
    error, post_error, code = None, None, None
    if guard is not None:
        guard()
    log = OUT / ('EXECUTION-' + stage + '.log')
    with log.open('x') as stream:
        try:
            code = subprocess.run(command, cwd=PROBE, stdout=stream, stderr=subprocess.STDOUT,
                timeout=1200, check=False).returncode
        except BaseException as caught:
            error = repr(caught)
        finally:
            if guard is not None:
                try:
                    guard()
                except BaseException as caught:
                    post_error = repr(caught)
    dump(OUT / ('EXECUTION-' + stage + '.json'), {'stage': stage, 'command': command,
        'returncode': code, 'call_error': error, 'post_guard_error': post_error,
        'log_sha256': sha(log), 'partial_outputs_retained_no_retry': True})
    assert error is None and post_error is None and code == 0, (stage, code, error, post_error, str(log))
    print(stage + ' completed.', flush=True)

assert str(Path(sys.executable).resolve()) == str(Path(PYTHON).resolve())
assert sha(PROBE / 'SOURCE-PREPARATION.json') == 'c85740de0b079a3da21cad31b2354121b079819e33a1e5f149c53bc19c0c01d0'
assert sha(REVIEW) == 'a9dbd80d83e7d212340cede4bf4a920d8364b37a972a68b8d91492f3db1ceb07'
review = {'path': str(REVIEW), 'sha256': sha(REVIEW)}
dump(PROBE / 'ROOT-SOURCE-GO.json', {
    'source_preparation_sha256': sha(PROBE / 'SOURCE-PREPARATION.json'),
    'freeze_only_no_inputs_numerics_DSP_host': True, 'independent_source_review_passed': True,
    'independent_source_review': review,
    'Root_execution_driver': {'path': str(Path(__file__)), 'sha256': sha(Path(__file__))}})
execute('freeze', ['common.py', 'freeze'])
sys.path.insert(0, str(PROBE))
import common as c
for stage in ('synthetic', 'inputs', 'native', 'actual'):
    deps = {}
    for earlier in c.DEPENDENCIES[stage]:
        receipt = c.receipt(earlier)
        c.verify_receipt(earlier)
        deps[earlier] = sha(receipt)
    dump(PROBE / ('ROOT-GO-' + stage + '.json'), {
        'stage': stage, 'authorized': True,
        'source_freeze_sha256': sha(PROBE / 'SOURCE-FROZEN.json'),
        'independent_source_review': review, 'dependency_receipt_sha256': deps,
        'scope': 'Accepted H0 controls only. No reference or new DSP candidate authorized.'})
    execute(stage, ['run.py', stage], c.source_check)
assert not (PROBE / 'ROOT-GO-reference.json').exists()
assert not (PROBE / 'renders/reference').exists()
print(json.dumps({'source_freeze_sha256': sha(PROBE / 'SOURCE-FROZEN.json'),
    'actual_receipt_sha256': sha(PROBE / 'RECEIPT-actual.json'),
    'reference_explicitly_held': True}), flush=True)
