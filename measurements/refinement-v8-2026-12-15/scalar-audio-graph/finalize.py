#!/usr/bin/env python3
"""Audit unchanged pre-output locks and produce the selective text handoff."""
from pathlib import Path
import hashlib
import json

OUT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, data):
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def main():
    assert not (OUT / 'MANIFEST.json').exists()
    assert not (OUT / 'FINAL-HASH-AUDIT.json').exists()
    locks = [OUT / 'FROZEN-BEFORE.json', OUT / 'safety/FROZEN-BEFORE.json',
        OUT / 'safety-platform-retry/FROZEN-BEFORE.json', OUT / 'safety-platform-retry/PLATFORM-RETRY-BEFORE.json']
    expected = {}
    for lock in locks:
        for path, digest in json.loads(lock.read_text())['files'].items():
            assert path not in expected or expected[path] == digest, path
            expected[path] = digest
    for path, digest in expected.items():
        assert sha(path) == digest, path
    assert sha(OUT / 'POLICY-UPDATE-BEFORE.json') == '716f08c38a2c546fc0313647e88813802501e1bc250a85015ff607a225dae201'
    assert sha(OUT / 'H0.cpp') == 'ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
    assert sha(OUT / 'H1.cpp') == '85e1f00f6324dedfb102a526fba66e20ba0af4d209dd8bc8e95a0043002b3408'
    safety = OUT / 'safety'
    retry = OUT / 'safety-platform-retry'
    assert (safety / 'sanitizer.cpp').read_bytes() == (retry / 'sanitizer.cpp').read_bytes()
    assert sha(safety / 'fallback-input.f32') == sha(retry / 'fallback-input.f32')
    assert (safety / 'run.py').read_text().replace("ASAN_OPTIONS='detect_leaks=1:halt_on_error=1'", "ASAN_OPTIONS='detect_leaks=0:halt_on_error=1'") == (retry / 'run.py').read_text()
    result = json.loads((OUT / 'RESULTS.json').read_text())
    assert all(all(r['gates_mean_max_C0']) for r in result['summary'])
    assert json.loads((OUT / 'WITNESS-RESULTS.json').read_text())['H1_all_288051_reference_left_words_exact']
    safety_result = json.loads((retry / 'RESULTS.json').read_text())
    assert safety_result['sanitizer_pass'] and safety_result['all_fallback_outputs_exact']
    allowed = {'.cpp', '.h', '.py', '.json', '.md', '.patch', '.log'}
    files = []
    for path in sorted(OUT.rglob('*')):
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(OUT)
        if any(part == '__pycache__' or part.endswith('.dSYM') or part == 'native-audio' for part in rel.parts):
            continue
        if path.suffix not in allowed and path.name != 'LICENSE':
            continue
        assert path.name not in ['MANIFEST.json', 'FINAL-HASH-AUDIT.json']
        path.read_text()
        files.append({'path': str(rel), 'sha256': sha(path), 'bytes': path.stat().st_size})
    dump(OUT / 'MANIFEST.json', {'scope': 'Selective source/text handoff. Copy this manifest and FINAL-HASH-AUDIT.json separately.',
        'excluded': 'Native audio/input arrays, shared libraries, executables, debug bundles, caches and symlinks.',
        'files': files, 'file_count': len(files), 'total_bytes': sum(r['bytes'] for r in files)})
    manifest = json.loads((OUT / 'MANIFEST.json').read_text())
    for record in manifest['files']:
        assert sha(OUT / record['path']) == record['sha256']
    dump(OUT / 'FINAL-HASH-AUDIT.json', {'all_frozen_files_unchanged': True, 'unique_frozen_files_checked': len(expected),
        'frozen_locks': {str(p.relative_to(OUT)): sha(p) for p in locks},
        'manifest_sha256': sha(OUT / 'MANIFEST.json'), 'report_sha256': sha(OUT / 'REPORT.md'),
        'manifest_source_text_files': len(files), 'manifest_source_text_bytes': sum(r['bytes'] for r in files),
        'all_manifest_hashes_verified': True, 'candidate_source_unchanged_after_scores': True,
        'safety_retry_test_and_input_bytes_identical': True, 'platform_retry_only_runtime_option_change': True,
        'witness_broad_safety_selection_pass': True, 'fresh_reference_validation_complete': False,
        'no_product_original_Git_or_device_changes': True})
    print(json.dumps({'manifest_sha256': sha(OUT / 'MANIFEST.json'), 'audit_sha256': sha(OUT / 'FINAL-HASH-AUDIT.json'),
        'report_sha256': sha(OUT / 'REPORT.md'), 'files': len(files), 'bytes': sum(r['bytes'] for r in files)}, indent=2))


if __name__ == '__main__':
    main()
