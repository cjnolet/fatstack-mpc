#!/usr/bin/env python3
"""Close the existing-data Color study without changing prior frozen evidence."""
import hashlib
import json
import struct
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def write_new(path, value):
    assert not path.exists(), path
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def float_word(word):
    return struct.unpack('<f', struct.pack('<I', word))[0]


def main():
    transfer = json.loads((HERE / 'EXISTING-TRANSFER.json').read_text())
    narrow = json.loads((HERE / 'arithmetic-comparison/RESULTS.json').read_text())
    broad = json.loads((HERE / 'arithmetic-comparison/broad1056/RESULTS.json').read_text())
    native = json.loads((HERE / 'arithmetic-comparison/broad1056/NATIVE-RESULTS.json').read_text())
    uncertainty = json.loads((HERE / 'COEFFICIENT-UNCERTAINTY.json').read_text())
    checks = []

    def verify(name, pairs, base=None):
        mismatches = []
        for filename, expected in pairs.items():
            path = Path(filename)
            if not path.is_absolute():
                assert base is not None
                path = base / path
            actual = sha(path) if path.is_file() else 'MISSING'
            if actual != expected:
                mismatches.append({'file': str(path), 'expected': expected, 'actual': actual})
        checks.append({'lock': name, 'files_checked': len(pairs), 'mismatches': mismatches})
        assert not mismatches, checks[-1]

    verify('EXISTING-TRANSFER.json dependencies', transfer['dependencies_sha256'])
    verify('COEFFICIENT-UNCERTAINTY.json dependencies', uncertainty['files_sha256'])
    for name in ['arithmetic-comparison/FROZEN-BEFORE.json',
                 'arithmetic-comparison/broad1056/FROZEN-BEFORE.json']:
        verify(name, json.loads((HERE / name).read_text())['files'])
    build_lock = json.loads((HERE / 'arithmetic-comparison/broad1056/BUILD-FROZEN-BEFORE.json').read_text())
    for model, build in build_lock['builds'].items():
        verify('broad1056 build ' + model, build['files'], HERE / 'arithmetic-comparison')

    # Conditional mathematical de-embedding, using only owned model constants.
    hp_words = [[0x3f7fc004, 0xbfffbffd, 0x3f7f8016],
                [0x3f7fa00c, 0xbfff9ffc, 0x3f7f4039]]
    scalar = 1.1219635009765625 * 1.011566162109375 * .9885520935058594
    deembedding = []
    for row in transfer['records']:
        if row['color'] != 0 or row['scalar'] != 'full' or row['wait_seconds'] != 20 or row['channel'] != 0:
            continue
        frequency = row['frequency_hz']
        z = np.exp(-2j * np.pi * frequency / 96000)
        hp = complex(1)
        for words in hp_words:
            b0, a1, a2 = map(float_word, words)
            hp *= b0 * (1 - 2*z + z*z) / (1 + a1*z + a2*z*z)
        measured = complex(row['complete_plugin_transfer']['real'], row['complete_plugin_transfer']['imag'])
        residual = measured / (hp * scalar)
        deembedding.append({'product': row['product'], 'frequency_hz': frequency,
                            'residual_real': float(residual.real), 'residual_imag': float(residual.imag),
                            'residual_amplitude_db': float(20*np.log10(abs(residual))),
                            'residual_phase_degrees': float(np.angle(residual, deg=True))})
    write_new(HERE / 'HP-DEEMBEDDING.json', {
        'scope': 'Conditional owned-model HP/public-scalar de-embedding of existing C0 public audio. Not direct observation of proprietary internals; no fitted scalar, gain correction, alignment, or audio replacement.',
        'rate': 96000, 'condition': 'Color0, full, left, 20-second hold',
        'public_db_zero': 1., 'public_db_one': 1.1219635009765625,
        'limiter_input_gain': 1.011566162109375, 'ceiling': .9885520935058594,
        'combined_scalar': scalar, 'combined_scalar_db': float(20*np.log10(scalar)),
        'HP_stage_coefficient_words_b0_a1_a2': hp_words,
        'HP_numerator_each': '[b0, -2*b0, b0]', 'rows': deembedding,
        'source_dependencies_sha256': {
            'EXISTING-TRANSFER.json': sha(HERE / 'EXISTING-TRANSFER.json'),
            'arithmetic-comparison/H0.cpp': sha(HERE / 'arithmetic-comparison/H0.cpp')}})

    groups = broad['summary_by_corpus_rate']
    expected_decision = all(row['gate_mean_strictly_improves'] and row['gate_worst_max'] and row['gate_C0_passes'] for row in groups)
    assert len(groups) == 9 and not expected_decision
    assert broad['decision'] == 'REJECT_ENGINEERING_GATE_NO_PROMOTION'
    assert broad['all_H0_goldens_exact'] and broad['all_H1_finite']
    assert narrow['all50_H0_actual_ARM_goldens_exact'] and len(narrow['rows']) == 50
    assert broad['static_guard_pass'] and narrow['all_static_windows_pass']
    # The evaluator stores cases under rows; avoid interpreting other containers as cases.
    native_rows = native['rows']
    assert len(native_rows) == 1056
    failures = []
    for row in groups:
        computed = {
            'gate_mean_strictly_improves': row['H1_mean_rmse'] < row['H0_mean_rmse'],
            'gate_worst_max': row['H1_worst_max'] <= row['H0_worst_max'] + 1e-6,
            'gate_C0_passes': row['C0_H1_passes'] >= row['C0_H0_passes']}
        assert all(row[key] == value for key, value in computed.items())
        if not all(computed.values()):
            failures.append({'corpus': row['cohort'], 'rate': row['rate'],
                             'failed': [key for key, value in computed.items() if not value]})
    write_new(HERE / 'AUDIT.json', {
        'scope': 'Read-only dependency, count and aggregate-gate closure. Does not rerender audio or independently recompute every metric from audio.',
        'all_frozen_dependencies_unchanged': True, 'dependency_checks': checks,
        'narrow_cases': 50, 'broad_cases': len(native_rows), 'broad_reference_cases': 943,
        'all_H0_actual_ARM_goldens_exact': True, 'all_H1_finite': True,
        'static_guards_pass': True, 'broad_static_worst_max': broad['static_guard_worst_max'],
        'gate_recomputed_from_all_nine_groups': True, 'failed_groups': failures,
        'decision': broad['decision'], 'new_reference_recordings': 0,
        'production_Git_or_device_changes_by_study': False,
        'independent_read_only_review': {
            'agent': 'exact_startup', 'conclusion': 'Reject H1 under frozen broader gate.',
            'scope': 'All nine aggregate gate dictionaries, 1056 rows, H0 exact flags, unchanged H1 source; no native-audio metric recomputation, writes, or renders.'}})

    excluded = {'MANIFEST.json', 'MANIFEST.sha256'}
    files = {}
    symlinks = {}
    for path in sorted(HERE.rglob('*')):
        relative = str(path.relative_to(HERE))
        if '__pycache__' in path.parts or path.name in excluded:
            continue
        if path.is_symlink():
            symlinks[relative] = str(path.readlink())
        elif path.is_file():
            files[relative] = {'sha256': sha(path), 'bytes': path.stat().st_size}
    write_new(HERE / 'MANIFEST.json', {
        'scope': 'Closed immutable static-color-id evidence. Manifest and its digest excluded; Python caches excluded. The build symlink points to already inventoried parent artifacts.',
        'files': files, 'symlinks': symlinks, 'file_count': len(files),
        'total_bytes': sum(item['bytes'] for item in files.values()),
        'decision': 'REJECT_ENGINEERING_GATE_NO_PROMOTION', 'new_reference_recordings': 0})
    digest = sha(HERE / 'MANIFEST.json')
    (HERE / 'MANIFEST.sha256').write_text(digest + '  MANIFEST.json\n')
    print(json.dumps({'manifest_sha256': digest, 'files': len(files), 'decision': broad['decision']}))


if __name__ == '__main__':
    main()
