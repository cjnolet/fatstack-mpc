"""Read-only check of the omitted local evidence hashes recorded by this archive.

Uses Python's standard library. It performs no plugin/host/device/network action
and does not regenerate audio. The large evidence files must still exist locally.
"""
from pathlib import Path
import hashlib
import json
import sys

root = Path(__file__).resolve().parent
index = json.loads((root/'SOURCE-DATA-PINS.json').read_text())
evidence = json.loads((root/'EVIDENCE.json').read_text())
files = dict(index['local_files'])
for row in evidence['receipt_files']:
    assert row['local_path'] not in files or files[row['local_path']] == row['sha256']
    files[row['local_path']] = row['sha256']
errors = []
for name, expected in files.items():
    path = Path(name)
    try:
        with path.open('rb') as handle:
            observed = hashlib.file_digest(handle,'sha256').hexdigest()
    except OSError as error:
        errors.append({'path': name, 'error': str(error)})
        continue
    if observed != expected:
        errors.append({'path': name, 'expected_sha256': expected, 'observed_sha256': observed})
print(json.dumps({'technical_pass': not errors, 'files_checked': len(files), 'errors': errors},indent=2))
sys.exit(bool(errors))
