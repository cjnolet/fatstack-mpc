#!/usr/bin/env python3
"""Root execution envelope: exact existing Python environment before/after stages."""
from pathlib import Path
import hashlib
import importlib.metadata
import json
import platform
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
V19 = OUT.parent
STUDY = V19 / 'sleep-target-snap'
RUNTIME = V19 / 'automation-localization/PYTHON-RUNTIME.json'
COMMANDS = {
    'freeze': ['prepare.py', 'freeze'],
    'build-refactor': ['build_once.py', 'refactor'],
    'build-candidate': ['build_once.py', 'sleep-target-snap'],
    'baseline': ['run.py', 'adopt-baseline'],
    'refactor': ['run.py', 'refactor-parity'],
    'candidate': ['run.py', 'candidate930'],
}

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for data in iter(lambda: stream.read(1 << 20), b''):
            h.update(data)
    return h.hexdigest()

def dump(path, data):
    serialized = json.dumps(data, indent=2, allow_nan=False) + '\n'
    with path.open('x') as stream:
        stream.write(serialized)

def verify_runtime():
    pins = json.loads((OUT / 'ENVELOPE-PINS.json').read_text())
    assert sha(Path(__file__)) == pins['source_sha256']
    assert str(RUNTIME) == pins['runtime_manifest_path']
    assert sha(RUNTIME) == pins['runtime_manifest_sha256']
    r = json.loads(RUNTIME.read_text())
    for name, digest in r['files'].items():
        assert sha(name) == digest, name
    identity = {'executable': str(Path(sys.executable).resolve()), 'version': sys.version,
        'machine': platform.machine(), 'pointer_bits': struct.calcsize('P') * 8,
        'numpy_version': importlib.metadata.version('numpy'),
        'scipy_version': importlib.metadata.version('scipy')}
    assert identity == r['identity']
    for folder, expected in r['package_file_sets'].items():
        actual = sorted(str(p.resolve()) for p in Path(folder).rglob('*')
            if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
        assert actual == expected, folder
    return {'runtime_manifest_sha256': sha(RUNTIME), 'verified_files': len(r['files']),
        'exact_package_sets_and_identity': True, 'envelope_source_sha256': sha(Path(__file__))}

def main(stage):
    assert stage in COMMANDS and not sys.flags.optimize
    before = verify_runtime()
    go = STUDY / ('ROOT-SOURCE-GO.json' if stage == 'freeze' else
        'ROOT-BUILD-GO.json' if stage.startswith('build-') else 'ROOT-GO.json')
    expected = json.loads(go.read_text())['python_execution_envelope']
    assert expected == {'path': str(OUT / 'ENVELOPE-PINS.json'),
        'sha256': sha(OUT / 'ENVELOPE-PINS.json')}
    auth = OUT / ('AUTHORIZATION-' + stage + '.json')
    with auth.open('xb') as stream:
        stream.write(go.read_bytes())
    command = [sys.executable, '-B', *COMMANDS[stage]]
    log = OUT / ('EXECUTION-' + stage + '.log')
    returncode, timed_out, call_error, runtime_error = None, False, None, None
    after = None
    with log.open('x') as stream:
        try:
            result = subprocess.run(command, cwd=STUDY, stdout=stream, stderr=subprocess.STDOUT,
                timeout=1800, check=False)
            returncode = result.returncode
        except subprocess.TimeoutExpired as error:
            timed_out, call_error = True, repr(error)
        except BaseException as error:
            call_error = repr(error)
        finally:
            try:
                after = verify_runtime()
            except BaseException as error:
                runtime_error = repr(error)
    dump(OUT / ('EXECUTION-' + stage + '.json'), {'stage': stage, 'command': command,
        'returncode': returncode, 'timed_out': timed_out, 'timeout_seconds': 1800,
        'call_error': call_error, 'post_runtime_error': runtime_error,
        'before': before, 'after': after,
        'authorization_sha256': sha(auth), 'log_path': str(log), 'log_sha256': sha(log),
        'all_child_partial_outputs_preserved': True})
    assert call_error is None and runtime_error is None and before == after and returncode == 0, (
        stage, returncode, timed_out, call_error, runtime_error, str(log))
    print(stage + ' completed; Python runtime checked before and after.', flush=True)

if __name__ == '__main__':
    assert len(sys.argv) == 2
    main(sys.argv[1])
