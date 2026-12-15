#!/usr/bin/env python3
"""Frozen conditional high-Color identification; full raw scores stay primary."""
import hashlib
import importlib.util
import json
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np

OUT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(OUT))
import fit_high_color as fitmath

RATES = (48000, 96000)
COLORS = (0., .5, .75, 1.)
WINDOWS = ((2, 4), (10, 12), (14, 22))
BOUNDARY = float.fromhex('0x1.4f8bp-17')


def dump(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def chunks(data, rate):
    data = np.abs(data[round(.25*rate):])
    data = data[:len(data)//64*64].reshape(-1, 64, 2)
    peaks = np.max(data, axis=1)
    stereo = np.max(peaks, axis=1)
    return {'minimum_left_peak': float(np.min(peaks[:, 0])),
            'minimum_right_peak': float(np.min(peaks[:, 1])),
            'minimum_stereo_peak': float(np.min(stereo)),
            'left_below_boundary': int(np.count_nonzero(peaks[:, 0] <= BOUNDARY)),
            'right_below_boundary': int(np.count_nonzero(peaks[:, 1] <= BOUNDARY)),
            'stereo_below_boundary': int(np.count_nonzero(stereo <= BOUNDARY)),
            'chunks': len(data)}


def main():
    spec = importlib.util.spec_from_file_location('high_color_driver', OUT/'driver.py')
    driver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(driver)
    frozen = driver.check()
    driver.verify_native()
    for role in ('reference', 'fatstack'):
        driver.verify_role(role)
    records = {role: driver.records(role) for role in ('reference', 'fatstack', 'native208')}
    assert {role: len(rows) for role, rows in records.items()} == {
        'reference': 28, 'fatstack': 16, 'native208': 28}

    @lru_cache(maxsize=10)
    def audio(role, suite, rate, color, level):
        if role == 'reference' and suite == 'cold' and color == 0:
            row = next(row for row in frozen['reused_cold_C0']
                       if row['rate'] == rate and row['level'] == level)
            assert driver.sha(Path(row['file'])) == row['sha256']
            return driver.load(Path(row['file']), rate, suite)
        row = next(row for row in records[role] if
                   (row['suite'], row['rate'], row['color'], row['level']) ==
                   (suite, rate, color, level))
        return driver.load(driver.path(role, row), rate, suite)

    primary, native_checks, native_cold, histories = [], [], [], []
    for rate in RATES:
        for color in COLORS:
            for level in ('full', 'half'):
                reference = audio('reference', 'silent', rate, color, level)
                actual = audio('fatstack', 'silent', rate, color, level)
                native = audio('native208', 'silent', rate, color, level)
                key = {'rate': rate, 'color': color, 'level': level}
                primary.append(key | {'complete_raw': driver.metric(actual, reference)})
                native_checks.append(key | {'bitwise_equal': actual.tobytes() == native.tobytes(),
                                             'complete_raw': driver.metric(actual, native)})
                cold = audio('reference', 'cold', rate, color, level)
                histories.append(key | {'product': 'reference',
                    'scope': 'Declared 8-second input-onset intervention; no fitted accuracy alignment.',
                    'complete_live_suffix_vs_immediate': driver.metric(reference[8*rate:], cold),
                    'bitwise_equal': reference[8*rate:].tobytes() == cold.tobytes()})
                if color > 0:
                    predicted = audio('native208', 'cold', rate, color, level)
                    native_cold.append(key | {'scope': 'Native-only raw208 cold prediction; no actual Fatstack cold render.',
                                               'complete_raw': driver.metric(predicted, cold)})

    guards = []
    contexts = (('reference', 'silent'), ('fatstack', 'silent'), ('reference', 'cold'))
    for role, suite in contexts:
        for rate in RATES:
            offset = 8 if suite == 'silent' else 0
            endtime = 30 if suite == 'silent' else 22
            for color in COLORS:
                full = audio(role, suite, rate, color, 'full')
                half = audio(role, suite, rate, color, 'half')
                windows = [('complete', 0, endtime*rate), ('live', offset*rate, endtime*rate),
                           ('first128', offset*rate, offset*rate+128),
                           ('first4096', offset*rate, offset*rate+4096)]
                windows += [(f'live{start}_{end}', (offset+start)*rate, (offset+end)*rate)
                            for start, end in WINDOWS]
                power2 = []
                for label, start, end in windows:
                    twice = half[start:end]*np.float32(2)
                    difference = full[start:end].astype(np.float64)-twice.astype(np.float64)
                    power2.append({'window': label, 'bitwise_equal': full[start:end].tobytes() == twice.tobytes(),
                                   'max_abs_error': float(np.max(np.abs(difference))),
                                   'complete_window': driver.metric(full[start:end], twice)})
                guards.append({'product': role, 'suite': suite, 'rate': rate, 'color': color,
                    'prefix_output_peak_full': float(np.max(np.abs(full[:offset*rate]))) if offset else None,
                    'prefix_output_peak_half': float(np.max(np.abs(half[:offset*rate]))) if offset else None,
                    'full_output_peak': float(np.max(np.abs(full))),
                    'half_output_peak': float(np.max(np.abs(half))),
                    'live_activity_full': chunks(full[offset*rate:], rate),
                    'live_activity_half': chunks(half[offset*rate:], rate), 'power2': power2})

    # Tone extraction retains all levels, channels and predeclared time windows.
    transfer_cache, transfers, fits = {}, [], []
    for role, suite in contexts:
        for rate in RATES:
            offset = 8 if suite == 'silent' else 0
            zero_tones = {}
            for level in ('full', 'half'):
                zero = audio(role, suite, rate, 0., level)
                for start, end in WINDOWS:
                    zero_tones[level, start, end] = fitmath.tones(zero, rate, offset+start, offset+end)
            for color in COLORS[1:]:
                measured = []
                for level in ('full', 'half'):
                    data = audio(role, suite, rate, color, level)
                    for start, end in WINDOWS:
                        target = fitmath.tones(data, rate, offset+start, offset+end)/zero_tones[level, start, end]
                        assert np.isfinite(target).all() and np.all(target != 0)
                        for channel in (0, 1):
                            key = role, suite, rate, color, level, start, end, channel
                            transfer_cache[key] = target[:, channel]
                            measured.append({'level': level, 'start': start, 'end': end,
                                             'channel': channel, 'target': target[:, channel]})
                training = next(row for row in measured if
                                row['level'] == 'full' and row['start'] == 14 and row['channel'] == 0)
                theta, fit = fitmath.fit(color, training['target'], rate)
                estimates = []
                for row in measured:
                    prediction = fitmath.response(theta, rate)
                    ratio = prediction/row['target']
                    transfers.append({'product': role, 'suite': suite, 'rate': rate, 'color': color,
                        'level': row['level'], 'live_start': row['start'], 'live_end': row['end'],
                        'channel': row['channel'], 'relative_C0_transfer': fitmath.complex_rows(row['target']),
                        'primary_fit_complex_rms': float(np.sqrt(np.mean(np.abs(prediction-row['target'])**2))),
                        'primary_fit_max_amplitude_db': float(np.max(np.abs(20*np.log10(np.abs(ratio))))),
                        'primary_fit_max_phase_degrees': float(np.max(np.abs(np.angle(ratio, deg=True))))})
                    if row['level'] == 'full':
                        _, other = fitmath.fit(color, row['target'], rate)
                        estimates.append(other['coefficients'])
                estimates = np.asarray(estimates)
                assert estimates.shape == (6, 5)
                empirical = np.cov(estimates, rowvar=False)
                fit['observed_six_correlated_fit_covariance_5x5'] = empirical.tolist()
                fit['observed_six_fit_coefficients'] = estimates.tolist()
                c = np.asarray(fit['coefficients'])
                local = np.asarray(fit['linearized_covariance_5x5'])
                sums = []
                for name, constant, weights in [('D0', 1., [0, 0, 0, 1, 1]),
                                                 ('N0', 0., [1, 1, 1, 0, 0])]:
                    weights = np.asarray(weights, float)
                    value = (constant+weights@c)/2**-24
                    observed = (constant+estimates@weights)/2**-24
                    sums.append({'name': name, 'sum_divided_by_2_minus24': float(value),
                        'signed_nearest_integer_offset': float(value-np.rint(value)),
                        'local_sigma_lattice_units': float(np.sqrt(max(weights@local@weights, 0))/2**-24),
                        'empirical_sigma_lattice_units': float(np.sqrt(max(weights@empirical@weights, 0))/2**-24),
                        'observed_six_fit_range_lattice_units': [float(min(observed)), float(max(observed))]})
                fits.append({'product': role, 'suite': suite, 'rate': rate, 'color': color,
                             'free_fit': fit, 'cancellation_sums': sums})
    transfer_histories = []
    for rate in RATES:
        for color in COLORS[1:]:
            for level in ('full', 'half'):
                for start, end in WINDOWS:
                    for channel in (0, 1):
                        silent = transfer_cache['reference', 'silent', rate, color, level, start, end, channel]
                        cold = transfer_cache['reference', 'cold', rate, color, level, start, end, channel]
                        ratio = silent/cold
                        transfer_histories.append({'rate': rate, 'color': color, 'level': level,
                            'live_start': start, 'live_end': end, 'channel': channel,
                            'silent_first_vs_immediate_max_amplitude_db': float(np.max(np.abs(20*np.log10(np.abs(ratio))))),
                            'silent_first_vs_immediate_max_phase_degrees': float(np.max(np.abs(np.angle(ratio, deg=True)))),
                            'silent_first_vs_immediate_complex_rms': float(np.sqrt(np.mean(np.abs(silent-cold)**2)))})
    assert len(primary) == len(native_checks) == 16 and len(native_cold) == 12
    assert len(guards) == 24 and len(fits) == 18 and len(transfers) == 216
    gates = {
        'all16_native_silent_predictions_bitwise_equal_actual_fatstack': all(row['bitwise_equal'] for row in native_checks),
        'all_actual_and_reused_control_peaks_below_point5_FS': all(max(row['full_output_peak'], row['half_output_peak']) < .5 for row in guards),
        'all_live_full_half_residuals_within_1e_minus6_FS': all(next(item for item in row['power2'] if item['window'] == 'live')['max_abs_error'] <= 1e-6 for row in guards),
        'all_live_activity_64frame_chunks_exceed_boundary_per_channel': all(
            row[key]['left_below_boundary'] == row[key]['right_below_boundary'] == row[key]['stereo_below_boundary'] == 0
            for row in guards for key in ('live_activity_full', 'live_activity_half')),
        'all_primary_fits_converged_without_active_bounds_full_rank_stable': all(
            row['free_fit']['success'] and not any(row['free_fit']['active_bounds'])
            and row['free_fit']['jacobian_full_column_rank'] and row['free_fit']['max_pole_radius'] < 1 for row in fits),
    }
    driver.check()
    result = {'scope': 'Conditional high-Color/history identification, not validation or intended-target recovery.',
        'actual_outputs': 44, 'reused_cold_C0_outputs': 4, 'native_outputs': 28,
        'primary_comparison': 'Complete30-second raw silent-first actual Fatstack/reference stereo, no alignment/scaling/gainfit/trim.',
        'primary_raw': primary, 'native_actual_checks': native_checks,
        'native_only_cold_scores': native_cold, 'reference_history_intervention': histories,
        'guards': guards, 'fits': fits, 'transfer_records': transfers,
        'reference_transfer_history_contrasts': transfer_histories,
        'observational_guard_gates': gates, 'all_observational_guards_pass': all(gates.values()),
        'unique_coefficient_words_or_target_law_identified': False,
        'limitations': 'Reused inputs and known coefficient hypotheses are identification data. Paired C0 de-embedding, finite precision and correlated windows limit inference. Cold native predictions are not actual VST3 cold renders. No LUT, target/runtime model, correction or production candidate was selected.'}
    dump(OUT/'RESULTS.json', result)
    summary = {'actual_outputs': 44, 'raw_comparisons': 16, 'native_only_cold': 12,
        'gates': gates, 'fits': [{'product': row['product'], 'suite': row['suite'],
            'rate': row['rate'], 'color': row['color'],
            **{name: row['free_fit'][name] for name in ['pole_natural_frequency_hz', 'Q',
                'extrapolated_DC_gain_db', 'training_complex_rms', 'jacobian_numeric_rank',
                'jacobian_condition_number_2']}} for row in fits],
        'results_sha256': driver.sha(OUT/'RESULTS.json')}
    dump(OUT/'SUMMARY.json', summary)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    main()
