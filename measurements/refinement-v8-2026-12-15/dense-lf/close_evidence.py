#!/usr/bin/env python3
"""Audit and inventory the bounded study; never rerender or alter frozen files."""
import json
from pathlib import Path

import numpy as np

import analysis as fixed
import run as study


def main():
    recordings = fixed.verify_renders()
    wavs = sorted((study.OUT / 'renders').rglob('*.wav'))
    assert recordings == len(wavs) == 84
    assert not list((study.OUT / 'renders').rglob('*reserved*'))
    native = json.loads((study.OUT / 'NATIVE-RESULTS.json').read_text())
    result = json.loads((study.OUT / 'RESULTS.json').read_text())
    assert len(native['rows']) == len(result['primary_raw_comparisons']) == 42
    assert native['all42_H0_actual_baselines_exact']
    native_count = 0
    for row in native['rows']:
        for name, model in row['models'].items():
            path = study.OUT / model['file']
            assert study.sha(path) == model['sha256']
            data = np.fromfile(path, np.float32).reshape(-1, 2)
            assert np.isfinite(data).all()
            if name == 'H0':
                actual = fixed.load('fatstack', row['kind'], row['rate'], row['color'], row['level'])
                assert data.tobytes() == actual.tobytes()
            native_count += 1
    assert native_count == 126
    assert result['all_peaks_below_point2'] is False
    assert result['all_complete_power2_exact'] is False
    assert result['all_preimpulse_left_numeric_zero'] is False
    assert result['all_right_linked_guards_pass'] is False
    supplement = json.loads((study.OUT / 'DESCRIPTIVE-SUPPLEMENT.json').read_text())
    dense_windows = [window for row in supplement['power2_windows'] if row['kind'] == 'dense'
                     for window in row['windows'] if window['start_seconds'] in [2, 10, 14]]
    assert len(dense_windows) == 72
    assert all(window['full_vs_twice_half']['exact_words'] for window in dense_windows)
    for filename in ['DESCRIPTIVE-SUPPLEMENT.json', 'COMBINATION-UNCERTAINTY.json', 'LATTICE-DIAGNOSTIC.json']:
        data = json.loads((study.OUT / filename).read_text())
        script = {'DESCRIPTIVE-SUPPLEMENT.json': 'descriptive_supplement.py',
                  'COMBINATION-UNCERTAINTY.json': 'combination_uncertainty.py',
                  'LATTICE-DIAGNOSTIC.json': 'lattice_diagnostic.py'}[filename]
        assert study.sha(study.OUT / script) == data['script_sha256']
        assert data['reserved_outputs'] == 0
    study.check()
    study.dump(study.OUT / 'AUDIT.json', {
        'scope': 'Dependency hashes, planned/actual recording counts, native actual parity, finite output and aggregate guard preservation. No new rendering, selected candidate or coefficient quantization.',
        'all_83_frozen_dependencies_unchanged': True, 'frozen_before_sha256': study.sha(study.OUT / 'FROZEN-BEFORE.json'),
        'actual_identification_recordings': recordings, 'reserved_actual_recordings': 0,
        'native_diagnostic_outputs': native_count, 'all42_H0_actual_baselines_independently_byte_checked': True,
        'all_native_outputs_finite': True, 'all_four_original_aggregate_guard_failures_preserved': True,
        'dense_held_power2_windows_exact': 72,
        'failed_guard_interpretation': 'No full-record LTI isolation or literal zero reference state. Held fits and lattice sums remain descriptive/conditional.',
        'source_model_or_device_changes': False, 'new_candidate_selected': False,
        'native_first_attempt': 'NATIVE-ATTEMPT1.json; unchanged retry used the required tools PYTHONPATH.',
        'independent_source_review': 'Requested from exact_startup; not completed as a pre-render review. No pre-render independent-review claim.'})

    exclusions = {'MANIFEST.json', 'MANIFEST.sha256', 'SELECTED-TEXT-MANIFEST.json', 'SELECTED-TEXT-MANIFEST.sha256'}
    files = {}
    for path in sorted(study.OUT.rglob('*')):
        if '__pycache__' in path.parts or path.name in exclusions or path.is_symlink() or not path.is_file():
            continue
        files[str(path.relative_to(study.OUT))] = {'sha256': study.sha(path), 'bytes': path.stat().st_size}
    study.dump(study.OUT / 'MANIFEST.json', {'scope': 'Immutable complete local dense-LF evidence. Manifest/digest and later selective-text supplement excluded; Python caches excluded. No source/model changes or reserved outputs.',
               'files': files, 'file_count': len(files), 'total_bytes': sum(row['bytes'] for row in files.values())})
    manifest_hash = study.sha(study.OUT / 'MANIFEST.json')
    (study.OUT / 'MANIFEST.sha256').write_text(manifest_hash + '  MANIFEST.json\n')

    text_files = {}
    extensions = {'.py', '.md', '.json', '.csv', '.cpp', '.h', '.hpp', '.patch', '.log', '.txt', '.sha256'}
    for path in sorted(study.OUT.rglob('*')):
        if '__pycache__' in path.parts or path.name.startswith('SELECTED-TEXT-MANIFEST') or path.is_symlink() or not path.is_file():
            continue
        if path.suffix not in extensions and not path.name.startswith(('LICENSE', 'COPYING', 'NOTICE')):
            continue
        path.read_text(encoding='utf-8')
        text_files[str(path.relative_to(study.OUT))] = {'sha256': study.sha(path), 'bytes': path.stat().st_size}
    study.dump(study.OUT / 'SELECTED-TEXT-MANIFEST.json', {
        'scope': 'Source/reports/plans/logs/JSON text checkpoint. Full binary-inclusive hash manifest is included, but its audio/native arrays stay local. No symlink/audio/array/library/compiled executable/cache.',
        'base_full_manifest_sha256': manifest_hash, 'files': text_files,
        'file_count': len(text_files), 'total_bytes': sum(row['bytes'] for row in text_files.values())})
    selected_hash = study.sha(study.OUT / 'SELECTED-TEXT-MANIFEST.json')
    (study.OUT / 'SELECTED-TEXT-MANIFEST.sha256').write_text(selected_hash + '  SELECTED-TEXT-MANIFEST.json\n')
    print(json.dumps({'actual_recordings': recordings, 'reserved_outputs': 0, 'manifest_sha256': manifest_hash,
                      'selected_text_manifest_sha256': selected_hash, 'selected_files': len(text_files)}))


if __name__ == '__main__':
    main()
