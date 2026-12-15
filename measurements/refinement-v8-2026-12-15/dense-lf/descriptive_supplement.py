#!/usr/bin/env python3
"""Read-only fixed-window guards and unchanged-model transfer diagnostics.

This supplements missing per-window guard serialization in the frozen scorer.
It changes no lock, source, input, output, score, fit bounds, or fitted model.
"""
import json

import numpy as np

import analysis as fixed
import run as study


def main():
    fixed.verify_renders()
    transfer = json.loads((study.OUT / 'TRANSFER-ID.json').read_text())
    native = json.loads((study.OUT / 'NATIVE-RESULTS.json').read_text())
    for row in native['rows']:
        for model in row['models'].values():
            assert study.sha(study.OUT / model['file']) == model['sha256']
    power2 = []
    models = []
    time_drift = []
    for rate in study.RATES:
        for product in ['reference', 'fatstack']:
            for kind in ['dense', 'impulse']:
                for color in study.COLORS[kind]:
                    full, half = [fixed.load(product, kind, rate, color, level) for level in ['full', 'half']]
                    windows = [(2, 4), (10, 12), (14, 22)] if kind == 'dense' else [(0, 8), (8, 16)]
                    windows = [(0, len(full)/rate), (.25, len(full)/rate)] + windows
                    power2.append({'product': product, 'kind': kind, 'rate': rate, 'color': color,
                                   'windows': [{'start_seconds': start, 'end_seconds': end,
                                                'full_vs_twice_half': fixed.metric(full[round(start*rate):round(end*rate)], half[round(start*rate):round(end*rate)]*np.float32(2)),
                                                'full_peak': float(np.max(np.abs(full[round(start*rate):round(end*rate)])))} for start, end in windows]})
            for color in [.04, .11, .23]:
                rows = [row for row in transfer['records'] if row['product'] == product and row['rate'] == rate and row['color'] == color and row['level'] == 'full']
                training = next(row for row in rows if row['start_seconds'] == 14 and row['channel'] == 0)
                value = lambda row: np.array([complex(z['real'], z['imag']) for z in row['relative_C0_transfer']])
                target = value(training)
                time_drift.append({'product': product, 'rate': rate, 'color': color,
                                   'relative_to_left_full14_22': [{'start_seconds': row['start_seconds'], 'channel': row['channel'],
                                                                 'max_amplitude_delta_db': float(np.max(np.abs(20*np.log10(np.abs(value(row)/target))))),
                                                                 'max_phase_delta_degrees': float(np.max(np.abs(np.angle(value(row)/target, deg=True))))} for row in rows]})
        for name in ['H0', 'H1', 'OLD-RAMP']:
            def data(color):
                path = study.OUT / 'native-audio' / f'{name}-dense-{rate}-{study.case_name(color)}-full.f32'
                return np.fromfile(path, dtype=np.float32).reshape(22*rate, 2)
            neutral = fixed.tones(data(0.), rate, 14, 22)[:, 0]
            for color in [.04, .11, .23]:
                response = fixed.tones(data(color), rate, 14, 22)[:, 0]/neutral
                _, fit = fixed.fit(color, response, rate)
                row = next(row for row in transfer['records'] if row['product'] == 'reference' and row['rate'] == rate and row['color'] == color and row['level'] == 'full' and row['start_seconds'] == 14 and row['channel'] == 0)
                reference = np.array([complex(z['real'], z['imag']) for z in row['relative_C0_transfer']])
                ratio = response/reference
                models.append({'model': name, 'rate': rate, 'color': color, 'descriptive_fit': fit,
                               'unfitted_complex_transfer_vs_reference': {
                                   'complex_rms': float(np.sqrt(np.mean(np.abs(response-reference)**2))),
                                   'max_amplitude_error_db': float(np.max(np.abs(20*np.log10(np.abs(ratio))))),
                                   'max_phase_error_degrees': float(np.max(np.abs(np.angle(ratio, deg=True))))}})
    study.check()
    study.dump(study.OUT / 'DESCRIPTIVE-SUPPLEMENT.json', {
        'scope': 'Supplemental descriptive serialization of predeclared windows and unchanged mechanism models. Does not relax a guard or revise original results. Every full-record failure remains. Complete raw reference scoring is primary; held-window transfer agreement does not validate a production law.',
        'script_sha256': study.sha(__file__), 'frozen_before_sha256': study.sha(study.OUT / 'FROZEN-BEFORE.json'),
        'reference_results_sha256': study.sha(study.OUT / 'RESULTS.json'),
        'transfer_id_sha256': study.sha(study.OUT / 'TRANSFER-ID.json'),
        'native_results_sha256': study.sha(study.OUT / 'NATIVE-RESULTS.json'),
        'power2_windows': power2, 'observed_time_channel_transfer_drift': time_drift,
        'unchanged_native_model_transfers': models, 'new_actual_or_native_outputs': 0, 'reserved_outputs': 0})
    print(json.dumps({'guard_conditions': len(power2), 'native_transfer_diagnostics': len(models), 'reserved_outputs': 0}))


if __name__ == '__main__':
    main()
