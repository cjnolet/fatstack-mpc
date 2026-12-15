#!/usr/bin/env python3
"""Fixed raw scoring and descriptive effective-transfer identification."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.optimize import least_squares

import run as study

OUT, ROOT = study.OUT, study.ROOT
FREQ = np.asarray(study.FREQUENCIES, float)


def metric(a, b):
    error = a.astype(np.float64) - b.astype(np.float64)
    rms = float(np.sqrt(np.mean(error*error)))
    reference_rms = float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    return {'max_abs_error': float(np.max(np.abs(error))), 'rmse': rms,
            'relative_rms_db': float(20*np.log10(max(rms, 1e-300)/max(reference_rms, 1e-300))),
            'exact_words': a.tobytes() == b.tobytes(),
            'different_words': int(np.count_nonzero(a.view(np.uint32) != b.view(np.uint32))),
            'samples': int(a.size), 'samples_over_1e_minus6': int(np.count_nonzero(np.abs(error) > 1e-6)),
            'passes_1e_minus6': bool(np.max(np.abs(error)) <= 1e-6)}


def load(product, kind, rate, color, level):
    path = OUT / 'renders' / product / f'{kind}-{rate}' / study.case_name(color) / (level + '.wav')
    sr, data = wavfile.read(path)
    assert sr == rate and data.dtype == np.float32
    assert data.shape == ((22 if kind == 'dense' else 16)*rate, 2)
    assert np.isfinite(data).all(), path
    return data


def chunks(data, rate):
    data = np.abs(data[round(.25*rate):])
    data = data[:len(data)//64*64].reshape(-1, 64, 2)
    peaks = np.max(data, axis=1)
    stereo = np.max(peaks, axis=1)
    return {'minimum_left_peak': float(np.min(peaks[:, 0])), 'minimum_right_peak': float(np.min(peaks[:, 1])),
            'minimum_stereo_peak': float(np.min(stereo)),
            'left_below_boundary': int(np.count_nonzero(peaks[:, 0] <= study.BOUNDARY)),
            'right_below_boundary': int(np.count_nonzero(peaks[:, 1] <= study.BOUNDARY)),
            'stereo_below_boundary': int(np.count_nonzero(stereo <= study.BOUNDARY)), 'chunks': len(data)}


def tones(data, rate, start, end):
    # One-second literal periods, averaged in the complex domain.
    segment = data[start*rate:end*rate].astype(np.float64).reshape(end-start, rate, 2)
    return np.mean(np.fft.rfft(segment, axis=1)[:, FREQ.astype(int), :], axis=0) * (2/rate)


def complex_rows(value):
    return [{'real': float(item.real), 'imag': float(item.imag),
             'amplitude_db': float(20*np.log10(max(abs(item), 1e-300))),
             'phase_degrees': float(np.angle(item, deg=True))} for item in value]


def coefficients(theta, rate, restricted=False):
    frequency, zeta = np.exp(theta[:2])
    rho = np.tan(np.pi*frequency/rate)
    n0, n1 = theta[2:4]
    n2 = 1 + rho*rho*(n0-1) if restricted else theta[4]
    divisor = 1/rho**2 + 2*zeta/rho + 1
    b = np.array([n2/rho**2+n1/rho+n0, -2*n2/rho**2+2*n0, n2/rho**2-n1/rho+n0])/divisor
    a = np.array([1., (-2/rho**2+2)/divisor, (1/rho**2-2*zeta/rho+1)/divisor])
    return np.r_[b, a[1:]]


def response(theta, rate, restricted=False, frequencies=FREQ):
    frequency, zeta = np.exp(theta[:2])
    rho = np.tan(np.pi*frequency/rate)
    u = 1j*np.tan(np.pi*np.asarray(frequencies)/rate)/rho
    n0, n1 = theta[2:4]
    n2 = 1 + rho*rho*(n0-1) if restricted else theta[4]
    return (n2*u*u+n1*u+n0)/(u*u+2*zeta*u+1)


def fit(color, target, rate, restricted=False):
    frequency = 40 + 6680*color**3.219
    gain = 10**((8*color)/40)
    w = 2*np.pi*frequency/rate
    zeta = np.sinh(np.log(2)/2*1.893*w/np.sin(w))/gain
    initial = np.array([np.log(frequency), np.log(zeta), 1., 2*zeta*gain*gain] + ([] if restricted else [1.]))

    def residual(theta):
        error = response(theta, rate, restricted) - target
        return np.r_[error.real, error.imag]

    lower = [np.log(5), np.log(.05), -2., -20.] + ([] if restricted else [.5])
    upper = [np.log(300), np.log(5), 4., 20.] + ([] if restricted else [1.5])
    result = least_squares(residual, initial, bounds=(lower, upper), x_scale='jac', max_nfev=2000,
                           ftol=1e-13, xtol=1e-13, gtol=1e-13)
    c = coefficients(result.x, rate, restricted)
    values = response(result.x, rate, restricted)
    ratio = values/target
    row = {'success': bool(result.success), 'evaluations': result.nfev, 'active_bounds': result.active_mask.tolist(),
           'b1_equals_a1_imposed': restricted, 'theta': result.x.tolist(),
           'coefficient_order': ['b0', 'b1', 'b2', 'a1', 'a2'], 'coefficients': c.tolist(),
           'pole_natural_frequency_hz': float(np.exp(result.x[0])), 'Q': float(1/(2*np.exp(result.x[1]))),
           'DC_denominator': float(1+c[3]+c[4]), 'DC_numerator': float(sum(c[:3])),
           'extrapolated_DC_gain': float(result.x[2]),
           'extrapolated_DC_gain_db': float(20*np.log10(abs(result.x[2]))) if result.x[2] else None,
           'training_complex_rms': float(np.sqrt(np.mean(np.abs(values-target)**2))),
           'max_amplitude_error_db': float(np.max(np.abs(20*np.log10(np.abs(ratio))))),
           'max_phase_error_degrees': float(np.max(np.abs(np.angle(ratio, deg=True)))),
           'max_pole_radius': float(np.max(np.abs(np.roots(np.r_[1., c[3:]]))))}
    if not restricted:
        jacobian = result.jac
        variance = float(np.sum(result.fun**2)/(len(result.fun)-5))
        covariance_theta = variance*np.linalg.pinv(jacobian.T@jacobian)
        derivative = np.empty((5, 5))
        for column in range(5):
            shifted = result.x.astype(complex)
            shifted[column] += 1e-20j
            derivative[:, column] = np.imag(coefficients(shifted, rate))/1e-20
        covariance = derivative@covariance_theta@derivative.T
        standard = np.sqrt(np.maximum(np.diag(covariance), 0))
        ulps = np.abs(np.spacing(c.astype(np.float32)).astype(float))
        row.update({'linearized_covariance_5x5': covariance.tolist(),
                    'linearized_correlation_5x5': (covariance/np.maximum(standard[:, None]*standard[None, :], 1e-300)).tolist(),
                    'linearized_sigma_float_ULPs': (standard/ulps).tolist(),
                    'nearest_float_words': c.astype(np.float32).view(np.uint32).tolist(),
                    'fit_minus_nearest_float_ULPs': ((c-c.astype(np.float32).astype(float))/ulps).tolist(),
                    'unique_float_words_identified': False})
    return result.x, row


def verify_renders():
    study.check()
    count = 0
    for product in ['reference', 'fatstack']:
        for kind in ['dense', 'impulse']:
            for rate in study.RATES:
                provenance = json.loads((OUT / f'RENDER-{product}-{kind}-{rate}.json').read_text())
                assert provenance['returncode'] == 0
                for filename, expected in provenance['files'].items():
                    assert study.sha(OUT / filename) == expected, filename
                for case in study.plan(product, kind)['cases']:
                    path = OUT / 'renders' / product / f'{kind}-{rate}' / case['name'] / 'manifest.json'
                    manifest = json.loads(path.read_text())
                    assert manifest['sample_rate'] == rate and manifest['buffer_size'] == 128 and manifest['warmup_cycles'] == 0
                    assert not manifest.get('automation_events')
                    for key, value in case['parameters'].items():
                        assert np.float32(manifest['normalized_parameters'][key]).view(np.uint32) == np.float32(value).view(np.uint32), (path, key)
                    count += 2
    assert count == 84
    assert not list((OUT / 'renders').rglob('*reserved*'))
    return count


def native():
    verify_renders()
    spec = importlib.util.spec_from_file_location('frozen_native_api', ROOT / 'tools/validate_idle_gate_regression_v5.py')
    api = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(api)
    destination = OUT / 'native-audio'
    destination.mkdir()
    models = {name: api.NativeRenderer(study.PRIOR / 'native-build' / name / 'render.dylib') for name in ['H0', 'H1', 'OLD-RAMP']}
    rows = []
    for rate in study.RATES:
        for kind in ['dense', 'impulse']:
            for color in study.COLORS[kind]:
                for level in ['full', 'half']:
                    _, data = wavfile.read(OUT / 'inputs' / kind / str(rate) / (level + '.wav'))
                    baseline, reference = load('fatstack', kind, rate, color, level), load('reference', kind, rate, color, level)
                    row = {'rate': rate, 'kind': kind, 'color': color, 'level': level, 'models': {}}
                    for name, renderer in models.items():
                        output = api.render_audio(renderer, data, rate, 128, {'Output': .8, 'Fatness': 0., 'Color': color, 'Gain': .5}, [])
                        assert np.isfinite(output).all()
                        path = destination / f'{name}-{kind}-{rate}-{study.case_name(color)}-{level}.f32'
                        output.tofile(path)
                        row['models'][name] = {'raw_vs_reference': metric(output, reference), 'raw_vs_actual_baseline': metric(output, baseline),
                                               'file': str(path.relative_to(OUT)), 'sha256': study.sha(path)}
                        if name == 'H0':
                            assert output.tobytes() == baseline.tobytes(), (kind, rate, color, level)
                    rows.append(row)
            print(f'Native mechanism diagnostics {kind} {rate}.', flush=True)
    study.check()
    study.dump(OUT / 'NATIVE-RESULTS.json', {'scope': 'Already rejected H1/OLD-RAMP remain mechanism diagnostics, not candidates. No source/constant change or new compilation.',
               'rows': rows, 'all42_H0_actual_baselines_exact': True, 'all_outputs_finite': True, 'reserved_outputs': 0})


def analyze():
    count = verify_renders()
    raw, guards, transfers, fits = [], [], [], []
    for rate in study.RATES:
        for kind in ['dense', 'impulse']:
            for color in study.COLORS[kind]:
                outputs = {product: {level: load(product, kind, rate, color, level) for level in ['full', 'half']} for product in ['reference', 'fatstack']}
                for level in ['full', 'half']:
                    raw.append({'rate': rate, 'kind': kind, 'color': color, 'level': level,
                                'complete_raw': metric(outputs['fatstack'][level], outputs['reference'][level])})
                for product, pair in outputs.items():
                    guard = {'product': product, 'rate': rate, 'kind': kind, 'color': color,
                             'complete_power2': metric(pair['full'], pair['half']*np.float32(2)), 'levels': {}}
                    for level, data in pair.items():
                        item = {'peak': float(np.max(np.abs(data))), 'activity': chunks(data, rate)}
                        if kind == 'impulse':
                            before = data[:8*rate, 0]
                            item.update({'preimpulse_left_all_numeric_zero': bool(np.all(before == 0)),
                                         'preimpulse_left_all_positive_zero': bool(np.all(before.view(np.uint32) == 0)),
                                         'preimpulse_left_max': float(np.max(np.abs(before)))})
                            cycles = {second: data[second*rate:(second+1)*rate, 1:2] for second in [5, 6, 7, 8, 9]}
                            differences = {f'{first}_to_{first+1}': metric(cycles[first+1], cycles[first]) for first in [5, 6, 7, 8]}
                            pre = max(differences[key]['max_abs_error'] for key in ['5_to_6', '6_to_7'])
                            post = max(differences[key]['max_abs_error'] for key in ['7_to_8', '8_to_9'])
                            item['right_period_differences'] = differences
                            item['no_observable_right_linked_effect_under_frozen_test'] = bool(post <= pre+1e-7 and post <= 1e-6)
                        guard['levels'][level] = item
                    guards.append(guard)

        for product in ['reference', 'fatstack']:
            neutral = {level: load(product, 'dense', rate, 0., level) for level in ['full', 'half']}
            for color in [.04, .11, .23]:
                measurements = []
                for level in ['full', 'half']:
                    data = load(product, 'dense', rate, color, level)
                    for start, end in [(2, 4), (10, 12), (14, 22)]:
                        actual = tones(data, rate, start, end)/tones(neutral[level], rate, start, end)
                        for channel in [0, 1]:
                            measurements.append({'level': level, 'start': start, 'end': end, 'channel': channel, 'target': actual[:, channel]})
                            transfers.append({'product': product, 'kind': 'dense', 'rate': rate, 'color': color,
                                              'level': level, 'start_seconds': start, 'end_seconds': end, 'channel': channel,
                                              'relative_C0_transfer': complex_rows(actual[:, channel])})
                training = next(item for item in measurements if item['level'] == 'full' and item['start'] == 14 and item['channel'] == 0)
                theta, fitted = fit(color, training['target'], rate)
                _, constrained = fit(color, training['target'], rate, True)
                predicted = response(theta, rate)
                diagnostics, estimates = [], []
                for item in measurements:
                    ratio = predicted/item['target']
                    diagnostic = {key: value for key, value in item.items() if key != 'target'}
                    diagnostic.update({'complex_rms': float(np.sqrt(np.mean(np.abs(predicted-item['target'])**2))),
                                       'max_amplitude_error_db': float(np.max(np.abs(20*np.log10(np.abs(ratio))))),
                                       'max_phase_error_degrees': float(np.max(np.abs(np.angle(ratio, deg=True))))})
                    diagnostics.append(diagnostic)
                    if item['level'] == 'full':
                        _, independent = fit(color, item['target'], rate)
                        estimates.append(independent['coefficients'])
                estimates = np.asarray(estimates)
                fitted['observed_six_correlated_fit_covariance_5x5'] = np.cov(estimates, rowvar=False).tolist()
                fitted['observed_six_correlated_fit_min'] = np.min(estimates, axis=0).tolist()
                fitted['observed_six_correlated_fit_max'] = np.max(estimates, axis=0).tolist()
                row = {'product': product, 'rate': rate, 'color': color, 'training': 'dense left/full14-22 seconds only',
                       'free_fit': fitted, 'optional_b1_equals_a1_fit': constrained, 'other_condition_diagnostics': diagnostics}
                if color in [.04, .11]:
                    impulse_checks = []
                    for level in ['full', 'half']:
                        data = load(product, 'impulse', rate, color, level)[8*rate:, 0].astype(np.float64)
                        zero = load(product, 'impulse', rate, 0., level)[8*rate:, 0].astype(np.float64)
                        actual = np.fft.rfft(data)[(FREQ*8).astype(int)]/np.fft.rfft(zero)[(FREQ*8).astype(int)]
                        _, impulse_fit = fit(color, actual, rate)
                        ratio = predicted/actual
                        impulse_checks.append({'level': level, 'relative_C0_transfer': complex_rows(actual), 'free_fit': impulse_fit,
                                               'dense_prediction_complex_rms': float(np.sqrt(np.mean(np.abs(predicted-actual)**2))),
                                               'dense_prediction_max_amplitude_error_db': float(np.max(np.abs(20*np.log10(np.abs(ratio))))),
                                               'dense_prediction_max_phase_error_degrees': float(np.max(np.abs(np.angle(ratio, deg=True))))})
                    row['zero_left_state_impulse_checks'] = impulse_checks
                fits.append(row)
    study.check()
    study.dump(OUT / 'RESULTS.json', {'scope': 'Complete raw original-level audio scores. Effective transfer fits are separate descriptive diagnostics, not target recovery or sample-equality proof. No quantization, LUT, fitted audio gain, alignment or latency shift.',
               'actual_recordings': count, 'reserved_outputs': 0, 'primary_raw_comparisons': raw, 'guards': guards,
               'all_peaks_below_point2': all(item['peak'] < .2 for row in guards for item in row['levels'].values()),
               'all_complete_power2_exact': all(row['complete_power2']['exact_words'] for row in guards),
               'all_preimpulse_left_numeric_zero': all(item['preimpulse_left_all_numeric_zero'] for row in guards if row['kind'] == 'impulse' for item in row['levels'].values()),
               'all_right_linked_guards_pass': all(item['no_observable_right_linked_effect_under_frozen_test'] for row in guards if row['kind'] == 'impulse' for item in row['levels'].values())})
    study.dump(OUT / 'TRANSFER-ID.json', {'scope': 'Complex Color/C0 relative transfer; fixed known HP de-embedding is conditional and DC remains extrapolated. Local covariance assumes residual noise; observed six-fit time/channel covariance is correlated evidence, not independent statistical trials. Nearest float words are diagnostic and not uniquely identified.',
               'frequencies_hz': study.FREQUENCIES, 'records': transfers, 'fits': fits, 'reserved_outputs': 0})
    print(json.dumps({'raw_comparisons': len(raw), 'identification_fits': len(fits), 'worst_raw_max': max(row['complete_raw']['max_abs_error'] for row in raw),
                      'all_power2_exact': all(row['complete_power2']['exact_words'] for row in guards)}), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['native', 'analyze'])
    arguments = parser.parse_args()
    globals()[arguments.stage]()
