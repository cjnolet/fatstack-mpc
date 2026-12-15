#!/usr/bin/env python3
"""Separate read-back audit of temporal-separation audio, plans and raw metrics."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    target = OUT / 'FINAL-AUDIT.json'
    assert not target.exists()
    frozen = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    render = json.loads((OUT / 'RENDER-PROVENANCE.json').read_text())
    result = json.loads((OUT / 'RESULTS.json').read_text())
    relative = json.loads((OUT / 'RELATIVE-COORDINATES-BEFORE.json').read_text())
    for declaration in (frozen, relative):
        for name, expected in declaration['files'].items():
            assert sha(name) == expected, name
    assert render['frozen_before_sha256'] == sha(OUT / 'FROZEN-BEFORE.json')
    audio, manifests = {}, {}
    for run in render['runs']:
        assert run['returncode'] == 0
        role = run['role']
        for name, expected in run['wav_sha256'].items():
            path = OUT / name
            assert sha(path) == expected
            rate, data = wavfile.read(path)
            assert rate == 96000 and data.dtype == np.float32 and data.shape == (288017, 2) and np.isfinite(data).all()
            audio[role, path.parent.name, path.stem] = data
        plan = json.loads((OUT / ('plan-' + role + '.json')).read_text())
        for case in plan['cases']:
            path = OUT / 'renders' / role / case['name'] / 'manifest.json'
            host = json.loads(path.read_text())
            assert host['sample_rate'] == 96000 and host['buffer_size'] == 64 and host['warmup_cycles'] == 0
            assert host['automation_events'] == case.get('events', [])
            for name, value in case['parameters'].items():
                assert abs(host['normalized_parameters'][name] - value) < 1e-14
            assert len(host['files']) == 3 and all(f['frames'] == 288017 and f['latency_samples'] == 0 for f in host['files'])
            manifests[str(path.relative_to(OUT))] = sha(path)
    assert len(audio) == 18 and len(manifests) == 6
    count = 0
    def checked(a, b, recorded):
        nonlocal count
        delta = a.astype(np.float64) - b.astype(np.float64)
        assert float(np.max(abs(delta))) == recorded['max_abs_error_fs']
        assert float(np.sqrt(np.mean(delta * delta))) == recorded['rmse_fs']
        assert int(np.count_nonzero(a.view(np.uint32) == b.view(np.uint32))) == recorded['literal_equal_samples']
        assert a.size == recorded['channel_samples']
        count += 1
    for row in result['raw_actual_recording_metrics']:
        a, b = audio['fatstack', row['case'], row['probe']], audio['reference', row['case'], row['probe']]
        checked(a, b, row['complete_stereo'])
        checked(a[:, 0], b[:, 0], row['complete_left_witness'])
        for phase in row['phases']:
            lo, hi = phase['first_frame'], phase['last_frame_exclusive']
            checked(a[lo:hi], b[lo:hi], phase['stereo'])
            checked(a[lo:hi, 0], b[lo:hi, 0], phase['left_witness'])
    for row in result['same_final_controls_history_comparisons']:
        lo, hi = row['frames']
        a, b = audio[row['role'], 'F0_to100', row['probe']][lo:hi], audio[row['role'], 'F100', row['probe']][lo:hi]
        checked(a, b, row)
        assert np.array_equal(a.view(np.uint32), b.view(np.uint32))
    for role in ('reference', 'fatstack'):
        a, b = audio[role, 'F0', 'keyA'], audio[role, 'F0', 'keyB']
        assert np.array_equal(np.asarray(a[:, 1] * np.float32(2)).view(np.uint32), b[:, 1].view(np.uint32))
        for probe in ('keyA', 'keyB'):
            assert np.array_equal(audio[role, 'F0', probe][:, 0].view(np.uint32), audio[role, 'F0', 'weak'][:, 0].view(np.uint32))
    for declaration in (frozen, relative):
        for name, expected in declaration['files'].items():
            assert sha(name) == expected
    value = {'status': 'PASS', 'auditor_sha256': sha(__file__), 'all_frozen_dependencies_unchanged': True,
             'actual_WAV_hashes_shapes_finite_checked': 18, 'actual_host_plan_manifests_checked': manifests,
             'raw_and_phase_metric_groups_reproduced': count, 'all12_settled_history_windows_literal_exact': True,
             'F0key2x_and_all_left_identity_literal_verified': True,
             'results_sha256': sha(OUT / 'RESULTS.json'),
             'relative_results_sha256': sha(OUT / 'RELATIVE-COORDINATES-RESULTS.json'),
             'limits': 'Integrity/raw-metric audit only; feed-forward/quantization/coordinate assumptions remain explicit.'}
    target.write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps({'status': 'PASS', 'metric_groups': count, 'WAVs': 18, 'host_manifests': 6}, indent=2))


if __name__ == '__main__':
    main()
