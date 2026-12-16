#!/usr/bin/env python3
"""Post-hoc descriptive audit of retained outputs; never render/extract/model DSP."""
import hashlib
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
STUDY = OUT.parent / 'color-silent-first'
OLD = OUT.parents[1] / 'refinement-v6-2026-12-15/color-isolation/impulse-study'
RATE, FRAMES, PREFIX, SUFFIX, ONSET, N = 96000, 1024421, 768000, 256421, 1008000, 16384
SCALARS = {'quarter': .25, 'eighth': .125}
PROBES = ('zero', 'positive_full', 'negative_full', 'positive_half', 'negative_half')
LIMIT = 2e-17


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def create(name, value):
    with (OUT / name).open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def metric(a, b):
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    e = a - b
    return {'max_abs_error': float(np.max(np.abs(e))), 'rms_error': float(np.sqrt(np.mean(e * e))),
            'max_location': list(map(int, np.unravel_index(int(np.argmax(np.abs(e))), e.shape))),
            'samples': int(e.size)}


def words_metric(a, b):
    m = metric(a, b)
    equal = a.view(np.uint32) == b.view(np.uint32)
    m.update({'bitwise_equal': bool(equal.all()), 'equal_words': int(equal.sum()),
              'different_words': int(equal.size - equal.sum()),
              'samples_abs_error_gt_1e_minus6': int(np.count_nonzero(np.abs(a.astype(float) - b.astype(float)) > 1e-6))})
    return m


def load(path, frames):
    rate, x = wavfile.read(path)
    assert rate == RATE and x.shape == (frames, 2) and x.dtype == np.float32 and np.isfinite(x).all()
    return x


def prefix_pattern(x):
    y = x[:PREFIX]
    channels = []
    for channel in range(2):
        values, counts = np.unique(y[:, channel].view(np.uint32), return_counts=True)
        channels.append({'channel': channel, 'words_hex': [hex(int(v)) for v in values],
                         'values': values.view(np.float32).tolist(), 'counts': counts.tolist()})
    blocks = {}
    for length in (64, 128):
        rows = y[:, 0].reshape(-1, length)
        blocks[str(length)] = {'blocks': len(rows),
            'constant_blocks': int(np.count_nonzero(np.all(rows == rows[:, :1], axis=1))),
            'first16_block_values': rows[:16, 0].tolist(),
            'all_adjacent_block_first_values_opposite': bool(np.all(rows[1:, 0] == -rows[:-1, 0]))}
    return {'channels': channels, 'stereo_words_equal': bool(np.array_equal(y[:, 0].view(np.uint32), y[:, 1].view(np.uint32))),
            'blocks': blocks}


def main():
    result_path = OUT / 'RESULTS.json'
    original = read(result_path)
    assert original['eligible_for_extraction'] is False
    assert [k for k, v in original['eligibility_gates'].items() if not v] == ['reference_sign_and_half']
    before = {str(result_path): sha(result_path), str(OUT / 'audit.py'): sha(OUT / 'audit.py'),
              str(OUT / 'FROZEN-BEFORE-OUTPUT.json'): sha(OUT / 'FROZEN-BEFORE-OUTPUT.json'),
              str(OUT / 'ACTIVITY-TRACES.json'): sha(OUT / 'ACTIVITY-TRACES.json'),
              str(Path(__file__)): sha(Path(__file__))}
    before.update(original['output_files_sha256'])
    before.update(read(OUT / 'FROZEN-BEFORE-OUTPUT.json')['files'])
    for path, digest in before.items():
        assert sha(path) == digest, path
    create('POSTHOC-REVIEW-DECLARATION.json', {
        'status': 'Descriptive follow-up after original failed gate/result already observed; not a new acceptance test.',
        'files': before, 'original_eligible_for_extraction': False,
        'scope': 'Reread immutable audio; recompute failed sign/half/scalar contrasts and full raw metrics; inspect observed floor and label old/new intervention rows.',
        'prohibited': ['No extraction or fixed-kernel prediction', 'No coefficient/target calculation',
                       'No gate/threshold/source/result edits', 'No audio/model/native/reference render or correction',
                       'No substitution of zero-subtracted/odd traces for raw accuracy'],
    })
    arrays = {(role, scalar, probe): load(STUDY / 'renders' / role / scalar / (probe + '.wav'), FRAMES)
              for role in ('native-h2', 'h2-arm64', 'reference') for scalar in SCALARS for probe in PROBES}
    raw = []
    for scalar in SCALARS:
        for probe in PROBES:
            own, ref, native = [arrays[role, scalar, probe] for role in ('h2-arm64', 'reference', 'native-h2')]
            m = words_metric(own, ref)
            primary = next(row['complete_raw_stereo'] for row in original['full_raw_accuracy_independent_from_eligibility']
                           if row['scalar'] == scalar and row['probe'] == probe)
            assert m['max_abs_error'] == primary['max_abs_error'] and m['rms_error'] == primary['rms_error']
            assert m['equal_words'] == primary['equal_words']
            raw.append({'scalar': scalar, 'probe_name': probe, 'complete_raw_stereo': m,
                'native_parity': words_metric(own, native),
                'per_channel': [words_metric(own[:, ch], ref[:, ch]) for ch in range(2)]})
    signs, halves, scalars, floors, patterns = [], [], [], [], []
    w = slice(ONSET, ONSET + N)
    for scalar, gain in SCALARS.items():
        z = arrays['reference', scalar, 'zero'][w, 0].astype(float)
        for probe in PROBES:
            patterns.append({'scalar': scalar, 'probe_name': probe,
                             'prefix': prefix_pattern(arrays['reference', scalar, probe])})
        zp = arrays['reference', scalar, 'zero'][w, 0]
        floors.append({'scalar': scalar, 'left_probe_first16_values': zp[:16].tolist(),
            'windows': [{'frames': k, 'minimum': float(np.min(zp[:k])), 'maximum': float(np.max(zp[:k])),
                         'rms': float(np.sqrt(np.mean(zp[:k].astype(float) ** 2)))}
                        for k in (16, 32, 64, 128, 256, N)],
            'lag_comparisons': [{'lag': k, 'same_bits': bool(np.array_equal(zp[k:].view(np.uint32), zp[:-k].view(np.uint32))),
                                 'opposite_values': bool(np.array_equal(zp[k:], -zp[:-k])),
                                 'metric': metric(zp[k:], zp[:-k])} for k in (32, 64, 128, 256)]})
        response = {probe: (arrays['reference', scalar, probe][w, 0].astype(float) - z) / gain for probe in PROBES}
        for size in ('full', 'half'):
            p = arrays['reference', scalar, 'positive_' + size][w, 0].astype(float)
            n = arrays['reference', scalar, 'negative_' + size][w, 0].astype(float)
            residual = response['positive_' + size] + response['negative_' + size]
            bad = np.flatnonzero(np.abs(residual) > LIMIT)
            details = []
            for i in bad:
                ulp = abs(float(np.spacing(np.float32(p[i]))))
                details.append({'probe_offset': int(i), 'absolute_frame': ONSET + int(i),
                    'positive_raw': float(p[i]), 'negative_raw': float(n[i]), 'zero_raw': float(z[i]),
                    'raw_positive_plus_negative': float(p[i] + n[i]), 'residual': float(residual[i]),
                    'minus_twice_zero_over_gain': float(-2 * z[i] / gain),
                    'same_value_as_minus_twice_zero_over_gain': bool(residual[i] == -2 * z[i] / gain),
                    'positive_signal_float_ULP': ulp, 'zero_magnitude_in_signal_ULP': float(abs(z[i]) / ulp),
                    'raw_even_component': float((p[i] + n[i]) / 2)})
            row = {'scalar': scalar, 'size': size, 'metric': metric(residual, np.zeros(N)),
                'limit': LIMIT, 'passes_original_gate': bool(not len(bad)),
                'failure_count': int(len(bad)), 'failed_offsets': bad.tolist(), 'failed_samples': details,
                'raw_positive_plus_negative_metric': metric(p + n, np.zeros(N))}
            saved = next(row for row in original['newly_evaluated_diagnostics_and_gates']['reference']['records']
                         if row.get('scalar') == scalar and row.get('diagnostic') == 'sign_' + size)
            assert row['metric']['max_abs_error'] == saved['metric']['max_abs_error']
            signs.append(row)
        for sign in ('positive', 'negative'):
            residual = response[sign + '_full'] - 2 * response[sign + '_half']
            halves.append({'scalar': scalar, 'sign': sign, 'metric': metric(residual, np.zeros(N)),
                           'passes_original_gate': bool(np.max(np.abs(residual)) <= LIMIT)})
    for probe in PROBES:
        q, e = [arrays['reference', scalar, probe][w, 0].astype(float) for scalar in SCALARS]
        qz, ez = [arrays['reference', scalar, 'zero'][w, 0].astype(float) for scalar in SCALARS]
        scalars.append({'probe_name': probe, 'metric': metric(4 * (q - qz), 8 * (e - ez))})
    intervention = []
    old_pins = {}
    old_values = {}
    for index, (scalar, probe) in enumerate((s, p) for s in SCALARS for p in PROBES):
        old_path = OLD / 'reference' / scalar / (probe + '.wav')
        old = load(old_path, 424421)
        old_values[scalar, probe] = old
        old_pins[str(old_path)] = sha(old_path)
        new = arrays['reference', scalar, probe]
        suffix, window = words_metric(new[PREFIX:], old[:SUFFIX]), words_metric(new[w], old[240000:240000 + N])
        inherited = original['old_reference_suffix_intervention'][index]
        assert suffix['max_abs_error'] == inherited['complete_common_suffix']['max_abs_error']
        assert suffix['rms_error'] == inherited['complete_common_suffix']['rms_error']
        assert window['max_abs_error'] == inherited['probe']['max_abs_error']
        assert window['rms_error'] == inherited['probe']['rms_error']
        intervention.append({'scalar': scalar, 'probe_name': probe, 'original_row_index': index,
            'complete_common_suffix': suffix, 'probe_window_metric': window,
            'probe_window_per_channel': [words_metric(new[w, ch], old[240000:240000 + N, ch]) for ch in range(2)],
            'saved_original_metrics_confirmed_exact': True})
    for path, digest in before.items():
        assert sha(path) == digest, path
    create('INTERVENTION-LABEL-SUPPLEMENT.json', {
        'status': 'Separate supplemental labels; original frozen auditor/results remain unchanged.',
        'reporting_bug': 'Original intervention dict repeated key probe; its second value overwrote the probe-name string with the metric dict. This supplement explicitly uses probe_name and probe_window_metric.',
        'affects_original_extraction_eligibility': False,
        'original_results_sha256': before[str(result_path)], 'old_reference_files_sha256': old_pins,
        'rows': intervention})
    create('POSTHOC-FAILURE-DETAILS.json', {
        'original_eligible_for_extraction': False, 'failure_is_preserved': True,
        'original_results_sha256': before[str(result_path)], 'complete_raw_recomputed': raw,
        'sign_contrasts': signs, 'half_contrasts': halves, 'known_scalar_contrasts': scalars,
        'all10_reference_positive_zero_prefix_patterns': patterns,
        'probe_zero_left_patterns': floors,
        'old_intervention_label_supplement_sha256': sha(OUT / 'INTERVENTION-LABEL-SUPPLEMENT.json'),
        'no_new_render_model_coefficient_target_extraction_correction_or_gate_change': True,
        'all_frozen_dependencies_and_outputs_unchanged': True})
    print(json.dumps({'original_eligible_for_extraction': False,
        'sign_failures': [{'scalar': r['scalar'], 'size': r['size'], 'max': r['metric']['max_abs_error'],
                           'samples': r['failure_count']} for r in signs],
        'all_half_contrasts_pass': all(row['passes_original_gate'] for row in halves),
        'all_known_scalar_differences_zero': all(row['metric']['max_abs_error'] == 0 for row in scalars)}))


if __name__ == '__main__':
    main()
