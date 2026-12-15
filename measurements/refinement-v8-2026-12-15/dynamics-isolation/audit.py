#!/usr/bin/env python3
"""Independent read-only hashes, host-plan checks, raw metrics and literal bits."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    destination = OUT / 'INDEPENDENT-AUDIT.json'
    assert not destination.exists()
    frozen = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    provenance = json.loads((OUT / 'RENDER-PROVENANCE.json').read_text())
    results = json.loads((OUT / 'RESULTS.json').read_text())
    existing = json.loads((OUT / 'EXISTING-DATA.json').read_text())
    for name, expected in frozen['files'].items():
        assert sha(name) == expected, name
    for name, expected in existing['frozen_wav_file_sha256'].items():
        assert sha(name) == expected, name
    assert provenance['frozen_before_sha256'] == sha(OUT / 'FROZEN-BEFORE.json')
    audio, manifests = {}, {}
    for run in provenance['runs']:
        role, block = run['role'], run['block']
        assert run['returncode'] == 0
        plan = json.loads((OUT / ('plan-' + role + '.json')).read_text())
        for relative, expected in run['wav_sha256'].items():
            path = OUT / relative
            assert sha(path) == expected
            rate, values = wavfile.read(path)
            assert rate == 96000 and values.shape == (32785, 2) and values.dtype == np.float32
            assert np.isfinite(values).all()
            audio[role, block, path.parent.name, path.stem] = values
        for case in plan['cases']:
            path = OUT / 'renders' / role / f'b{block}' / case['name'] / 'manifest.json'
            report = json.loads(path.read_text())
            assert report['sample_rate'] == 96000 and report['buffer_size'] == block and report['warmup_cycles'] == 0
            assert len(report['normalized_parameters']) == len(case['parameters'])
            for name, value in case['parameters'].items():
                assert abs(report['normalized_parameters'][name] - value) < 1e-14
            assert report['automation_events'] == case.get('events', [])
            assert len(report['files']) == 2
            assert all(f['frames'] == 32785 and f['latency_samples'] == 0 for f in report['files'])
            manifests[str(path.relative_to(OUT))] = sha(path)
    assert len(audio) == 140 and len(manifests) == 70
    raw_checks = []
    for row in results['rows']:
        for probe in ('weak_uncompressed', 'strong_right_key'):
            reference = audio['reference', row['block'], row['case'], probe]
            actual = audio['fatstack', row['block'], row['case'], probe]
            for region, a, b in (('complete_stereo', actual, reference),
                                 ('complete_left_witness', actual[:, 0], reference[:, 0])):
                difference = a.astype(np.float64) - b.astype(np.float64)
                recorded = row['raw_actual_FATSTACK_vs_reference'][probe][region]
                maximum = float(np.max(np.abs(difference)))
                rms = float(np.sqrt(np.mean(difference * difference)))
                exact = int(np.count_nonzero(a.view(np.uint32) == b.view(np.uint32)))
                assert maximum == recorded['max_abs_error_fs'] and rms == recorded['rmse_fs']
                assert exact == recorded['bitwise_equal_channel_samples']
                raw_checks.append({'block': row['block'], 'case': row['case'], 'probe': probe, 'region': region,
                                   'independent_max_fs': maximum, 'independent_rmse_fs': rms,
                                   'independent_literal_equal_samples': exact})
    equality_checks, equality_samples = 0, 0
    for row in results['block_invariance']:
        a = audio[row['role'], row['block_vs1'], row['case'], row['probe']]
        b = audio[row['role'], 1, row['case'], row['probe']]
        assert np.array_equal(a.view(np.uint32), b.view(np.uint32))
        assert row['max_abs_error_fs'] == 0 and row['bitwise_equal_channel_samples'] == a.size
        equality_checks += 1
        equality_samples += a.size
    assert equality_checks == 112
    for role in frozen['roles']:
        for block in frozen['blocks']:
            a = audio[role, block, 'F0', 'weak_uncompressed'][:, 0]
            b = audio[role, block, 'F0', 'strong_right_key'][:, 0]
            assert np.array_equal(a.view(np.uint32), b.view(np.uint32))
    arithmetic = json.loads((OUT / 'THRESHOLD-ARITHMETIC-BEFORE.json').read_text())
    for name, expected in arithmetic['files'].items():
        assert sha(name) == expected
    arithmetic_result = json.loads((OUT / 'THRESHOLD-ARITHMETIC-RESULTS.json').read_text())
    assert arithmetic_result['declaration_sha256'] == sha(OUT / 'THRESHOLD-ARITHMETIC-BEFORE.json')
    assert sha(ROOT / 'plugins/Fatstack/src/Fatstack.cpp') == frozen['source_sha256']
    assert sha(ROOT / 'mpc-skin/plugins/Fatstack/src/Fatstack.cpp') == '2b0f8ad394c50b3c72b957c40a8375106b11a89f0ca7b8eaf3539497e1b94666'
    for name, expected in frozen['files'].items():
        assert sha(name) == expected
    value = {
        'status': 'PASS', 'auditor_sha256': sha(__file__),
        'all_prerender_and_followup_declarations_unchanged': True,
        'prior_v7_audio_files_rechecked': len(existing['frozen_wav_file_sha256']),
        'new_actual_WAV_hashes_shapes_finite_checked': len(audio),
        'actual_host_manifests_plan_checked': manifests,
        'raw_actual_metric_groups_independently_reproduced': len(raw_checks),
        'raw_actual_metric_audit': raw_checks,
        'complete_literal_bit_block_invariance_comparisons': equality_checks,
        'complete_literal_bit_block_invariance_channel_sample_pairs': equality_samples,
        'F0_strong_vs_weak_left_bitwise_identical': True,
        'root207_and_skin214_sources_still_frozen': True,
        'results_sha256': sha(OUT / 'RESULTS.json'),
        'threshold_results_sha256': sha(OUT / 'THRESHOLD-ARITHMETIC-RESULTS.json'),
        'limits': 'Independent raw integrity/metric audit; conditional inverse physics assumptions and reference equivalence are not proven.',
    }
    destination.write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps({k: value[k] for k in ('status', 'prior_v7_audio_files_rechecked',
                                           'new_actual_WAV_hashes_shapes_finite_checked',
                                           'raw_actual_metric_groups_independently_reproduced',
                                           'complete_literal_bit_block_invariance_channel_sample_pairs')}, indent=2))


if __name__ == '__main__':
    main()
