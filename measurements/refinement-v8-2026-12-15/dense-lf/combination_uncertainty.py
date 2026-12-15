#!/usr/bin/env python3
"""Describe constrained coefficient combinations without selecting float words."""
import json

import numpy as np

import run as study


COMBINATIONS = {
    'DC_denominator_1_plus_a1_plus_a2': (1., [0, 0, 0, 1, 1]),
    'DC_numerator_b0_plus_b1_plus_b2': (0., [1, 1, 1, 0, 0]),
    'Nyquist_denominator_1_minus_a1_plus_a2': (1., [0, 0, 0, -1, 1]),
    'Nyquist_numerator_b0_minus_b1_plus_b2': (0., [1, -1, 1, 0, 0]),
    'damping_1_minus_a2': (1., [0, 0, 0, 0, -1]),
    'middle_numerator_minus_denominator_b1_minus_a1': (0., [0, 1, 0, -1, 0])}


def summary(fitted, empirical=None):
    c = np.asarray(fitted['coefficients'])
    ulps = np.abs(np.spacing(c.astype(np.float32)).astype(float))
    local = np.asarray(fitted['linearized_covariance_5x5'])
    combinations = []
    for name, (constant, values) in COMBINATIONS.items():
        weights = np.asarray(values, float)
        unit = float(np.min(ulps[weights != 0]))
        value = float(constant + weights@c)
        row = {'name': name, 'value': value, 'float_coefficient_lattice_unit': unit,
               'unit_definition': 'Smallest participating coefficient float ULP; all participating steps are powers of two, so their signed-sum lattice has this spacing. Not the ULP of the small canceled sum.',
               'offset_from_nearest_sum_lattice_in_units': float(value/unit - np.rint(value/unit)),
               'local_linearized_sigma_in_units': float(np.sqrt(max(weights@local@weights, 0))/unit)}
        if empirical is not None:
            row['observed_correlated_six_fit_sigma_in_units'] = float(np.sqrt(max(weights@empirical@weights, 0))/unit)
        combinations.append(row)
    row = {'coefficient_order': fitted['coefficient_order'], 'coefficients': c.tolist(),
           'nearest_float_words': fitted['nearest_float_words'],
           'fit_minus_nearest_float_ULPs': fitted['fit_minus_nearest_float_ULPs'],
           'local_linearized_sigma_float_ULPs': fitted['linearized_sigma_float_ULPs'],
           'fit_active_bounds': fitted['active_bounds'], 'training_complex_rms': fitted['training_complex_rms'],
           'combinations': combinations, 'unique_original_float_words_identified': False}
    if empirical is not None:
        row['observed_correlated_six_fit_sigma_float_ULPs'] = (np.sqrt(np.maximum(np.diag(empirical), 0))/ulps).tolist()
    return row


def main():
    study.check()
    source = study.OUT / 'TRANSFER-ID.json'
    data = json.loads(source.read_text())
    rows = []
    for row in data['fits']:
        if row['product'] != 'reference':
            continue
        fitted = row['free_fit']
        rows.append({'rate': row['rate'], 'color': row['color'], 'probe': 'dense_left_full14_22',
                     'guard_status': 'Held full/half windows exact; full-record44.1k startup clips. Effective transfer only; not coefficient-target recovery.',
                     **summary(fitted, np.asarray(fitted['observed_six_correlated_fit_covariance_5x5']))})
        for impulse in row.get('zero_left_state_impulse_checks', []):
            rows.append({'rate': row['rate'], 'color': row['color'], 'probe': 'guarded_impulse_' + impulse['level'],
                         'guard_status': 'FAILED exact pre-impulse zero and strict right-stationarity guards;44.1k also clips startup. These formal fit combinations are descriptive and do not identify a literal zero-state reference filter.',
                         **summary(impulse['free_fit'])})
    study.dump(study.OUT / 'COMBINATION-UNCERTAINTY.json', {
        'scope': 'Post-measurement synthesis of existing frozen five-parameter fits. Reports cancellation-aware combinations in coefficient float-lattice units, not rounded target words. No new fitting, quantization, candidate, audio, or changed guard. Local residual covariance is conditional; correlated channel/time variability is not an independent-trial confidence interval. Fractional lattice offsets can reflect effective-LTI/model/state error and must not be forced onto float words.',
        'script_sha256': study.sha(__file__), 'transfer_id_sha256': study.sha(source),
        'rows': rows, 'reserved_outputs': 0})
    for row in rows:
        if row['probe'] != 'dense_left_full14_22':
            continue
        print({'rate': row['rate'], 'color': row['color'],
               'combination_local_observed_sigma_lattice_units': {
                   item['name']: [item['local_linearized_sigma_in_units'], item['observed_correlated_six_fit_sigma_in_units']]
                   for item in row['combinations']}})


if __name__ == '__main__':
    main()
