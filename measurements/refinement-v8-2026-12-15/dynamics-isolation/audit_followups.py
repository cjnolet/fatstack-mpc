#!/usr/bin/env python3
"""Final read-back of temporal cancellation and both rejected instruments."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def ordered(x):
    bits = x.view(np.uint32).astype(np.uint64)
    return np.where(bits & 0x80000000, 0xffffffff - bits, bits + 0x80000000).astype(np.int64)


def main():
    initial = json.loads((OUT / 'MANIFEST.json').read_text())
    for name, record in initial['files'].items():
        assert sha(ROOT / name) == record['sha256'], name
    temporal = OUT / 'temporal-separation'
    assert json.loads((temporal / 'FINAL-AUDIT.json').read_text())['status'] == 'PASS'
    for name in ('FROZEN-BEFORE.json', 'RELATIVE-COORDINATES-BEFORE.json'):
        lock = json.loads((temporal / name).read_text())
        for path, expected in lock['files'].items():
            assert sha(path) == expected, path
    for run in json.loads((temporal / 'RENDER-PROVENANCE.json').read_text())['runs']:
        for name, expected in run['wav_sha256'].items():
            assert sha(temporal / name) == expected
    inverse = OUT / 'inverse-hp-instrument'
    before = json.loads((inverse / 'PREPARATION-BEFORE.json').read_text())
    result = json.loads((inverse / 'PREPARATION-RESULTS.json').read_text())
    assert sha(inverse / 'generate.cpp') == before['generator_source_sha256']
    assert sha(inverse / 'PREPARATION-BEFORE.json') == result['before_sha256']
    assert sha(inverse / 'generate.dylib') == result['generator_binary_sha256']
    assert not result['gates_pass'] and not (inverse / 'renders').exists() and not list(inverse.glob('plan-*.json'))
    inverse_rows, inverse_arrays = [], {}
    for name, amplitude, profile in (('keyA', 2. ** -4, True), ('witness', 2. ** -12, False)):
        x, y = np.load(inverse / (name + '-input.npy')), np.load(inverse / (name + '-model-output.npy'))
        n = np.arange(len(x));target = np.where(n % 2 == 0, amplitude, -amplitude).astype(np.float32)
        if profile:
            target[96000:120000] *= np.float32(2)
            target[120000:] *= np.float32(.5)
        errors = abs(ordered(y) - ordered(target))
        record = next(r['stats'] for r in result['results'] if r['name'] == name)
        assert float(np.max(abs(x))) == record['input_peak']
        assert int(np.max(errors[8192:])) == record['maximum_target_ULP']
        assert int(np.count_nonzero(errors[8192:] == 0)) == record['exact_target_frames']
        first_error = np.flatnonzero(errors[8192:] > 1)
        peak_failure = np.flatnonzero(abs(x.astype(float)) * (2 if profile else 1) > .35)
        inverse_rows.append({'name': name, 'maximum_target_ULP': int(np.max(errors[8192:])),
                             'first_frame_over1ULP': int(first_error[0] + 8192) if len(first_error) else None,
                             'first_frame_over_declared_peak_bound': int(peak_failure[0]) if len(peak_failure) else None})
        for suffix in ('input', 'model-output'):
            path = inverse / (name + '-' + suffix + '.npy')
            inverse_arrays[path.name] = sha(path)
    dump(inverse / 'FINAL-AUDIT.json', {'audit_status': 'PASS', 'preparation_gate_status': 'FAIL_RETAINED',
                                       'source_and_preparation_pins_unchanged': True,
                                       'array_statistics_independently_reproduced': inverse_rows,
                                       'modeled_array_sha256': inverse_arrays,
                                       'no_plugin_plan_or_reference_output_created': True,
                                       'bounds_not_relaxed': True})
    natural = OUT / 'natural-carrier-check'
    lock = json.loads((natural / 'FROZEN-BEFORE.json').read_text())
    result = json.loads((natural / 'RESULTS.json').read_text())
    assert all(sha(name) == expected for name, expected in lock['files'].items())
    assert sha(natural / 'natural.dylib') == result['binary_sha256']
    arrays, row_checks = {}, 0
    for row in result['rows']:
        path = natural / f'period{row["period"]}-{row["stage"]}.npy'
        audio = np.load(path)
        lo, hi = [round(t * 96000) for t in row['window_seconds']]
        mag = abs(audio[lo:hi]);words = mag.view(np.uint32)
        assert float(np.min(mag)) == row['minimum_magnitude_fs']
        assert float(np.max(mag)) == row['maximum_magnitude_fs']
        assert int(np.max(words)) - int(np.min(words)) == row['float_word_span']
        assert row['passes4ULP'] == (row['float_word_span'] <= 4)
        arrays[path.name] = sha(path);row_checks += 1
    assert all(not r['passes4ULP'] for r in result['rows'] if r['stage'] == 'HPpair')
    _, actual = wavfile.read(Path(lock['existing_owned_actual_F0_comparison']))
    pair = np.load(natural / 'period2-HPpair.npy')[:240000]
    K = 1.1219635009765625 * (1.011566162109375 * .9885520935058594)
    prediction = np.asarray(pair.astype(float) * K, dtype=np.float32)
    assert np.array_equal(prediction.view(np.uint32), actual[:240000, 1].view(np.uint32))
    dump(natural / 'FINAL-AUDIT.json', {'audit_status': 'PASS', 'flat_magnitude_gate_status': 'FAIL_RETAINED',
                                       'all_source_dependency_pins_unchanged': True,
                                       'magnitude_stat_rows_independently_recomputed': row_checks,
                                       'modeled_array_sha256': arrays,
                                       'existing_owned_actual_F0_literal_exact_samples': 240000,
                                       'no_reference_audio_or_inverse_used': True})
    assert sha(ROOT / 'plugins/Fatstack/src/Fatstack.cpp') == 'ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
    assert sha(ROOT / 'mpc-skin/plugins/Fatstack/src/Fatstack.cpp') == '2b0f8ad394c50b3c72b957c40a8375106b11a89f0ca7b8eaf3539497e1b94666'
    dump(OUT / 'FOLLOWUPS-FINAL-AUDIT.json', {
        'status': 'PASS', 'auditor_sha256': sha(__file__), 'initial_manifest_unchanged': sha(OUT / 'MANIFEST.json'),
        'temporal_complete_recording_hashes_rechecked': 18,
        'temporal_raw_phase_metric_readback': 'FINAL-AUDIT.json independently reproduces102groups andliteralhistory/scalingchecks.',
        'inverse_preparation_failure_retained_no_audio': True, 'natural_carrier_failure_retained_no_reference': True,
        'root207_skin214_unchanged': True, 'no_fit_no_candidate_no_Git_device_writes': True,
        'subexperiment_audit_sha256': {name: sha(OUT / name / 'FINAL-AUDIT.json') for name in
                                     ('temporal-separation', 'inverse-hp-instrument', 'natural-carrier-check')}})
    print(json.dumps({'status': 'PASS', 'inverse_failure_rows': inverse_rows,
                      'natural_stat_rows': row_checks, 'owned_F0_exact_samples': 240000}, indent=2))


if __name__ == '__main__':
    main()
