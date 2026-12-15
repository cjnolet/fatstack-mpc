#!/usr/bin/env python3
"""Explicit cancellation-sum lattice diagnostics, without coefficient selection."""
import json

import numpy as np

import analysis as fixed
import run as study


def main():
    study.check()
    transfer = json.loads((study.OUT / 'TRANSFER-ID.json').read_text())
    uncertainty = json.loads((study.OUT / 'COMBINATION-UNCERTAINTY.json').read_text())
    unit = 2.**-24
    rows = []
    for row in uncertainty['rows']:
        if row['probe'] != 'dense_left_full14_22':
            continue
        estimates = []
        for measured in transfer['records']:
            if measured['product'] != 'reference' or measured['level'] != 'full' or measured['rate'] != row['rate'] or measured['color'] != row['color']:
                continue
            value = np.array([complex(z['real'], z['imag']) for z in measured['relative_C0_transfer']])
            _, fit = fixed.fit(row['color'], value, row['rate'])
            c = np.array(fit['coefficients'])
            estimates.append([(1+c[3]+c[4])/unit, sum(c[:3])/unit])
        estimates = np.asarray(estimates)
        assert estimates.shape == (6, 2)
        sums = []
        for index, combination in enumerate(row['combinations'][:2]):
            assert combination['float_coefficient_lattice_unit'] == unit
            value = combination['value']/unit
            sums.append({'combination': combination['name'], 'sum_divided_by_2_minus24': value,
                         'nearest_integer_diagnostic_only': int(np.rint(value)),
                         'signed_distance_to_nearest_integer': float(value-np.rint(value)),
                         'distance_to_next_nearest_integer': float(1-abs(value-np.rint(value))),
                         'local_linearized_sigma_units': combination['local_linearized_sigma_in_units'],
                         'observed_six_fit_sigma_units': combination['observed_correlated_six_fit_sigma_in_units'],
                         'observed_six_fit_range_units': [float(np.min(estimates[:, index])), float(np.max(estimates[:, index]))],
                         'nearest_integers_across_six_correlated_fits': sorted(set(int(np.rint(x)) for x in estimates[:, index]))})
        rows.append({'rate': row['rate'], 'color': row['color'], 'sums': sums})

    trace_path = study.PRIOR / 'RESULTS.json'
    traces = json.loads(trace_path.read_text())['traces']
    literal = []
    for trace in traces:
        if trace['color'] == 0:
            continue
        state = trace['states'][-1]
        for kind in ['held_coefficients', 'current_target_coefficients']:
            c = np.array(state[kind])
            literal.append({'model': trace['model'], 'rate': 96000, 'color': trace['color'], 'kind': kind,
                            'coefficients': c.tolist(), 'all_values_exactly_float32': bool(np.array_equal(c, c.astype(np.float32).astype(float))),
                            'DC_denominator_divided_by_2_minus24': float((1+c[3]+c[4])/unit),
                            'DC_numerator_divided_by_2_minus24': float(sum(c[:3])/unit)})
    study.dump(study.OUT / 'LATTICE-DIAGNOSTIC.json', {
        'scope': 'A fixed float coefficient vector near these values has integer DC numerator/denominator sums in units2^-24. An effective float-state LTI fit need not. Nearest integers are diagnostics, not selected original words, hard confidence bounds, a production quantization rule, or a LUT. Tiny formal covariance cannot remove structural/state uncertainty. Guarded impulse fits failed their exact-state/stationarity guards and are not used to assert lattice membership.',
        'unit': unit, 'reference_dense_sums': rows, 'frozen_literal_96k_owned_model_sums': literal,
        'script_sha256': study.sha(__file__), 'transfer_id_sha256': study.sha(study.OUT / 'TRANSFER-ID.json'),
        'combination_uncertainty_sha256': study.sha(study.OUT / 'COMBINATION-UNCERTAINTY.json'),
        'literal_trace_results_sha256': study.sha(trace_path), 'new_actual_or_native_outputs': 0, 'reserved_outputs': 0})
    print('Reported nine dense sum pairs and twelve literal owned-model held/target vectors; no word selection.')


if __name__ == '__main__':
    main()
