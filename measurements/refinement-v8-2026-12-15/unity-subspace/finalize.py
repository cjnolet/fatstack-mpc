#!/usr/bin/env python3
"""Close immutable known-data unity-subspace evidence and selective handoff."""
from pathlib import Path
import hashlib
import json

OUT = Path(__file__).resolve().parent


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
def dump(path, data): Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def main():
    assert not (OUT / 'MANIFEST.json').exists() and not (OUT / 'FINAL-HASH-AUDIT.json').exists()
    locks = [OUT / 'FROZEN-BEFORE.json', OUT / 'EVALUATION-FROZEN-BEFORE.json', OUT / 'safety/FROZEN-BEFORE.json']
    files = {}
    for lock in locks:
        for path, digest in read(lock)['files'].items():
            assert path not in files or files[path] == digest, path
            files[path] = digest
    for path, digest in files.items(): assert sha(path) == digest, path
    assert sha(OUT / 'H0.cpp') == '6bd2c88957a42fce6d155fd3069ef574a9cfae05f980886b9f2de4dbe5c138cd'
    assert sha(OUT / 'H1.cpp') == 'f1097e6bd044fddc6da77bff05c4562a4b99e90dd7ab70f213fd3588ad242119'
    broad = read(OUT / 'BROAD-RESULTS.json'); known = read(OUT / 'KNOWN102-RESULTS.json'); result = read(OUT / 'RESULTS.json')
    assert len(broad['rows']) == 1056 and len(known['rows']) == 102
    assert broad['all1056_H0_saved_H4_exact'] and known['all102_H0_actual_native208_exact']
    assert result['quiet3_reference_bitexact'] and not result['lost_previous_1e_minus6_passes'] and not result['individual_max_regressions_over1e_minus6']
    assert all(r['mean_budget_1e_minus12_pass'] for r in result['summary'])
    assert len(result['all_strict_regressions']) == 6
    assert len(result['own_static_diagnostics']) == 234 and len(result['measured_reference_history_windows']) == 96
    for row in broad['rows']:
        assert sha(OUT / 'native-audio/broad1056' / (row['id'] + '.f32')) == row['H1_sha256'], row['id']
    for row in known['rows']:
        key = row['id'].removeprefix('known102/')
        assert sha(OUT / 'native-audio/known102' / (key + '.f32')) == row['H1_sha256'], row['id']
    safety = read(OUT / 'safety/RESULTS.json')
    assert safety['sanitizer_pass'] and safety['all_fallback_outputs_exact'] and safety['fallback_cases'] == 144
    stderr = (OUT / 'safety/sanitizer.stderr.log').read_text().strip()
    assert stderr.startswith('UNITY_SAFETY ')
    units = json.loads(stderr.removeprefix('UNITY_SAFETY '))
    assert units == {'identity_checks': 50001, 'false_predicate_checks': 42000, 'status': 'PASS'}
    assert json.loads((OUT / 'safety/sanitizer.stdout.log').read_text())['status'] == 'PASS'
    allowed = {'.cpp', '.h', '.py', '.json', '.md', '.patch', '.log'}
    selected = []
    for path in sorted(OUT.rglob('*')):
        if not path.is_file() or path.is_symlink(): continue
        rel = path.relative_to(OUT)
        if any(part == '__pycache__' or part == 'native-audio' or part.endswith('.dSYM') for part in rel.parts): continue
        if path.suffix not in allowed and path.name != 'LICENSE': continue
        path.read_text()
        selected.append({'path': str(rel), 'sha256': sha(path), 'bytes': path.stat().st_size})
    dump(OUT / 'MANIFEST.json', {'scope': 'Selective regular source/text evidence only; copy manifest and final audit separately.',
        'excluded': 'Generated input/audio arrays, shared libraries, executables, debug bundles, caches and symlinks.',
        'files': selected, 'count': len(selected), 'bytes': sum(r['bytes'] for r in selected)})
    for row in read(OUT / 'MANIFEST.json')['files']: assert sha(OUT / row['path']) == row['sha256']
    dump(OUT / 'FINAL-HASH-AUDIT.json', {'all_preoutput_frozen_files_unchanged': True, 'unique_frozen_files_checked': len(files),
        'locks': {str(p.relative_to(OUT)): sha(p) for p in locks}, 'all1158_saved_output_hashes_verified': True,
        'baseline_H4_parity_guards_pass': True, 'candidate_known_selection_and_safety_gates_pass': True,
        'manifest_sha256': sha(OUT / 'MANIFEST.json'), 'report_sha256': sha(OUT / 'REPORT.md'),
        'source_text_count': len(selected), 'source_text_bytes': sum(r['bytes'] for r in selected),
        'candidate_source_unchanged_after_scores': True, 'genuinely_new_actual_plugin_validation_complete': False,
        'no_product_original_Git_or_device_changes': True})
    print(json.dumps({'manifest_sha256': sha(OUT / 'MANIFEST.json'), 'audit_sha256': sha(OUT / 'FINAL-HASH-AUDIT.json'),
        'report_sha256': sha(OUT / 'REPORT.md'), 'source_text_count': len(selected), 'source_text_bytes': sum(r['bytes'] for r in selected)}, indent=2))


if __name__ == '__main__': main()
