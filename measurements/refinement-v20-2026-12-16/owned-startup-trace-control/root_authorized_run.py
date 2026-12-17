#!/usr/bin/env python3
"""Root-authorized freeze/build/render chain; export and interpretation excluded."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

OUT = Path(__file__).resolve().parent
TRACE = OUT.parent / 'owned-startup-trace'
REVIEW = OUT.parent / 'owned-startup-trace-source-review/SOURCE-REVIEW.json'
HEAD = '9fe375a8c4d4d34d391cd5bb570cbea3421fcae0'
PYTHON = '/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python'

def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def dump(p, value):
    text = json.dumps(value, indent=2, allow_nan=False) + '\n'
    with p.open('x') as stream:
        stream.write(text)

def execute(name, tail):
    command = [PYTHON, '-B', *[str(TRACE / tail[0]), *tail[1:]]]
    log = OUT / (name + '.log')
    code, error = None, None
    with log.open('x') as stream:
        try:
            code = subprocess.run(command, cwd=TRACE, stdout=stream, stderr=subprocess.STDOUT,
                                  check=False, timeout=600).returncode
        except BaseException as caught:
            error = repr(caught)
    dump(OUT / (name + '.json'), {'command': command, 'returncode': code,
        'call_error': error, 'log_sha256': sha(log), 'all_partial_outputs_retained': True})
    assert error is None and code == 0, (name, code, error, str(log))
    print(name + ' completed.', flush=True)

assert str(Path(sys.executable).resolve()) == str(Path(PYTHON).resolve())
assert sha(TRACE / 'SOURCE-PREPARATION.json') == '0e6601a9d81608cd7977c9c1c8ef5def277936a6215c6db281bb06cb67a5c4fc'
assert sha(REVIEW) == 'dd353e6d6d4b98f1daac3224a8bd5f7cd74aa1fb1f9f186a57cf1d378cf56a05'
driver = {'path': str(Path(__file__)), 'sha256': sha(Path(__file__))}
dump(TRACE / 'ROOT-SOURCE-GO.json', {
    'source_preparation_sha256': sha(TRACE / 'SOURCE-PREPARATION.json'),
    'independent_source_review_passed': True, 'freeze_only_no_build_load_audio': True,
    'independent_source_review': {'path': str(REVIEW), 'sha256': sha(REVIEW)},
    'canonical_head': HEAD, 'Root_execution_driver': driver,
    'operational_order': 'Bind current accepted HEAD before evidence-only commit; Root holds HEAD until render and separate export finish. Science and fidelity gates unchanged.'})
execute('freeze', ['common.py', 'freeze'])
source_sha = sha(TRACE / 'SOURCE-FROZEN.json')
dump(TRACE / 'ROOT-BUILD-GO.json', {'source_freeze_sha256': source_sha,
    'allowed_command_keys': ['instrumented'], 'no_library_load_or_audio_authorized': True,
    'Root_execution_driver': driver})
execute('build', ['build_once.py', 'instrumented'])
compiled = TRACE / 'COMPILE-instrumented.json'
assert json.loads(compiled.read_text())['returncode'] == 0
dump(TRACE / 'ROOT-GO-render.json', {'stage': 'render', 'authorized': True,
    'source_freeze_sha256': source_sha, 'compiled_receipt_sha256': sha(compiled),
    'Root_execution_driver': driver})
execute('render', ['run.py', 'render'])
print(json.dumps({'source_freeze_sha256': source_sha,
    'render_receipt_sha256': sha(TRACE / 'RECEIPT-render.json'),
    'no_export_or_interpretation_authorized': True}), flush=True)
