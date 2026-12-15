#!/usr/bin/env python3
"""Conditional five-coefficient transfer identification; no file or DSP I/O.

The owned dense-lf fitter supplies the arithmetic, initialization, residual,
optimizer settings, covariance and float-word diagnostics. This module removes
the restricted b1=a1 alternative, widens only the approved pole-frequency bound,
and adds Jacobian SVD diagnostics. Fits describe the declared measured history;
they do not identify unique proprietary words or an intended target generator.
"""

import numpy as np
from scipy.optimize import least_squares


FREQ = np.asarray([
    6, 9, 13, 17, 21, 25, 29, 33, 37, 41, 45, 49, 55, 63,
    75, 91, 115, 149, 199, 271, 383, 607, 997, 1999,
    4093, 8191, 12289, 17519,
], float)

LINEAGE = {
    'source': '../dense-lf/analysis.py',
    'source_sha256': 'd8b272c1541897ef66371f1e57d9c33ac9020b70041d37f36133fc04fe549337',
    'source_function_sha256': {
        'tones': 'db29d2f75779f140790fb6b82629201edc519b7acf3e65ec88c2fb246a7dc8c6',
        'complex_rows': '5f46cf2f4405282143a99a52566dae0f7e44d76e4c43ea7623278756b041577b',
        'coefficients': 'ae48d30bbe7b3b41a01e8e404df1ecad18f5ca47aa54299a56a4e841c9f9261d',
        'response': '84607920d17a1b919fedc7ff23f8d1955ab8a49418b2725c9bba51917c510b87',
        'fit': '1cad9d5d3dc095e1e073bcb5054f2ac9d0989bc7f55d5966ab0a06bedc08a994',
    },
    'frequency_source': '../dense-lf/run.py',
    'frequency_source_sha256': '2f1fa8188ff7fa66906af8522694440ee85289b2fc710654bac42a069aa606d6',
}


def tones(data, rate, start, end):
    # One-second literal periods, averaged in the complex domain.
    segment = data[start*rate:end*rate].astype(np.float64).reshape(end-start, rate, 2)
    return np.mean(np.fft.rfft(segment, axis=1)[:, FREQ.astype(int), :], axis=0) * (2/rate)


def complex_rows(value):
    return [{'real': float(item.real), 'imag': float(item.imag),
             'amplitude_db': float(20*np.log10(max(abs(item), 1e-300))),
             'phase_degrees': float(np.angle(item, deg=True))} for item in value]


def coefficients(theta, rate):
    frequency, zeta = np.exp(theta[:2])
    rho = np.tan(np.pi*frequency/rate)
    n0, n1 = theta[2:4]
    n2 = theta[4]
    divisor = 1/rho**2 + 2*zeta/rho + 1
    b = np.array([n2/rho**2+n1/rho+n0, -2*n2/rho**2+2*n0, n2/rho**2-n1/rho+n0])/divisor
    a = np.array([1., (-2/rho**2+2)/divisor, (1/rho**2-2*zeta/rho+1)/divisor])
    return np.r_[b, a[1:]]


def response(theta, rate, frequencies=FREQ):
    frequency, zeta = np.exp(theta[:2])
    rho = np.tan(np.pi*frequency/rate)
    u = 1j*np.tan(np.pi*np.asarray(frequencies)/rate)/rho
    n0, n1 = theta[2:4]
    n2 = theta[4]
    return (n2*u*u+n1*u+n0)/(u*u+2*zeta*u+1)


def fit(color, target, rate):
    """Return theta and diagnostics for one positive-Color 28-tone transfer.

    The caller must provide its separately frozen, correctly paired Color/C0
    transfer. This module neither fits C0 nor selects histories or audio windows.
    Failed convergence, active bounds and poor conditioning remain diagnostics;
    they do not trigger another initialization, waveform or bound selection.
    """
    if rate not in (48000, 96000):
        raise ValueError('This frozen experiment identifies only 48000 and 96000 Hz.')
    if not (0 < color <= 1):
        raise ValueError('Fit only positive Color; C0 is the paired transfer control.')
    target = np.asarray(target, np.complex128)
    if target.shape != FREQ.shape or not np.isfinite(target).all() or np.any(target == 0):
        raise ValueError('Target must contain 28 finite nonzero complex tone ratios.')

    frequency = 40 + 6680*color**3.219
    gain = 10**((8*color)/40)
    w = 2*np.pi*frequency/rate
    zeta = np.sinh(np.log(2)/2*1.893*w/np.sin(w))/gain
    initial = np.array([np.log(frequency), np.log(zeta), 1., 2*zeta*gain*gain, 1.])

    def residual(theta):
        error = response(theta, rate) - target
        return np.r_[error.real, error.imag]

    lower = [np.log(5), np.log(.05), -2., -20., .5]
    upper = [np.log(min(18000., .45*rate)), np.log(5), 4., 20., 1.5]
    result = least_squares(residual, initial, bounds=(lower, upper), x_scale='jac', max_nfev=2000,
                           ftol=1e-13, xtol=1e-13, gtol=1e-13)
    c = coefficients(result.x, rate)
    values = response(result.x, rate)
    ratio = values/target
    row = {'success': bool(result.success), 'evaluations': result.nfev, 'active_bounds': result.active_mask.tolist(),
           'b1_equals_a1_imposed': False, 'theta': result.x.tolist(),
           'coefficient_order': ['b0', 'b1', 'b2', 'a1', 'a2'], 'coefficients': c.tolist(),
           'pole_natural_frequency_hz': float(np.exp(result.x[0])), 'Q': float(1/(2*np.exp(result.x[1]))),
           'DC_denominator': float(1+c[3]+c[4]), 'DC_numerator': float(sum(c[:3])),
           'extrapolated_DC_gain': float(result.x[2]),
           'extrapolated_DC_gain_db': float(20*np.log10(abs(result.x[2]))) if result.x[2] else None,
           'training_complex_rms': float(np.sqrt(np.mean(np.abs(values-target)**2))),
           'max_amplitude_error_db': float(np.max(np.abs(20*np.log10(np.abs(ratio))))),
           'max_phase_error_degrees': float(np.max(np.abs(np.angle(ratio, deg=True)))),
           'max_pole_radius': float(np.max(np.abs(np.roots(np.r_[1., c[3:]]))))}

    # Preserve the owned fitter's local residual-scaled covariance calculation.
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

    # Numerical rank uses NumPy's default matrix-rank scale, declared in advance.
    singular_values = np.linalg.svd(jacobian, compute_uv=False)
    rank_tolerance = float(singular_values[0]*max(jacobian.shape)*np.finfo(jacobian.dtype).eps)
    rank = int(np.count_nonzero(singular_values > rank_tolerance))
    condition = float(singular_values[0]/singular_values[-1]) if singular_values[-1] > 0 else None
    if condition is not None and not np.isfinite(condition):
        condition = None
    row.update({'jacobian_shape': list(jacobian.shape),
                'jacobian_singular_values': singular_values.tolist(),
                'jacobian_numeric_rank': rank,
                'jacobian_rank_tolerance': rank_tolerance,
                'jacobian_full_column_rank': rank == 5,
                'jacobian_condition_number_2': condition,
                'jacobian_condition_number_2_unbounded_or_nonfinite': condition is None,
                'uncertainty_scope': 'Local residual-scaled pseudoinverse diagnostics, not independent-trial confidence bounds or unique coefficient-word identification.'})
    return result.x, row
