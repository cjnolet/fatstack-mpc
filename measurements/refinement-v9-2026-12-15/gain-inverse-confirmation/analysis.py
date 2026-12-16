#!/usr/bin/env python3
"""Full original-position raw scoring and matched-instance power2 diagnostics."""
import csv
import numpy as np
import driver as d

OUT = d.OUT


def rms(audio):
    return float(np.sqrt(np.mean(audio.astype(np.float64) ** 2)))


def ratio_db(a, b):
    return float(20 * np.log10(max(rms(a), 1e-30) / max(rms(b), 1e-30)))


def summarize(metrics):
    return {'recordings': len(metrics), 'worst_raw_maximum': max(m['max_abs_error'] for m in metrics),
        'mean_recording_rmse': float(np.mean([m['rmse'] for m in metrics])),
        'bitwise_equal_recordings': sum(m['audio_bytes_equal'] for m in metrics),
        'passes_1e_minus6': sum(m['passes_1e_minus6'] for m in metrics),
        'channel_words': sum(m['samples'] for m in metrics),
        'different_words': sum(m['different_samples'] for m in metrics),
        'words_over_1e_minus6': sum(m['samples_over_1e_minus6'] for m in metrics)}


def intervals(record):
    p, live, rate = record['prefix_frames'], record['live_frames'], record['rate']
    return {'prefix': [0, p], 'first128': [p, p + 128], 'first4096': [p, p + 4096],
        'live': [p, p + live], 'held': [p + round(1.25 * rate), p + round(2.25 * rate)],
        'tail': [p + live, record['frames']]}


def pair_observation(full, half, record, limits):
    windows = intervals(record)
    start, end = windows['held']
    a, b = full[start:end], half[start:end]
    half_scaled = half * np.float32(2.)
    held_linear = d.metric(a, half_scaled[start:end])
    peak = max(float(np.max(np.abs(a))), float(np.max(np.abs(b))))
    minimum = min(float(np.max(np.abs(audio[offset:offset + 64])))
        for audio in [a, b] for offset in range(0, len(audio) - 63, 64))
    idle = float.fromhex(limits['idle_threshold_fs_hex'])
    level_error = float(ratio_db(a, b) - 20 * np.log10(2.))
    guards = {'matched_instance_half_waveform': held_linear['max_abs_error'] <= limits['matched_full_half_waveform_max_abs_fs'],
        'held_headroom': peak < limits['held_peak_below_fs'],
        'held_activity': minimum > idle * limits['held_minimum64frame_peak_above_idle_multiple'],
        'held_fixed_full_half_level': abs(level_error) <= limits['fixed_full_half_level_error_abs_db']}
    midpoint = len(a) // 2
    periodicity = {level: d.metric(audio[:midpoint], audio[midpoint:]) for level, audio in [('full', a), ('half', b)]}
    return {'guards': guards, 'all_pair_guards_pass': all(guards.values()),
        'held_peak': peak, 'held_minimum64frame_peak': minimum, 'idle_threshold': idle,
        'held_full_vs_half_level_error_db': level_error,
        'fixed2x_pair_complete_metric': d.metric(full, half_scaled),
        'fixed2x_pair_window_metrics': {name: d.metric(full[s:e], half_scaled[s:e]) for name, (s, e) in windows.items()},
        'within_record_periodicity_observation_only': periodicity,
        'old_periodicity_2e_minus7_pass_observation_only': all(m['max_abs_error'] <= 2e-7 for m in periodicity.values()),
        'no_self_static_acceptance_gate': True}


def main():
    d.check()
    d.verify_native()
    for role in d.ROLES:
        d.verify_role(role)
    assert not (OUT / 'RESULTS.json').exists()
    rows = []
    roles = d.ROLES + d.NATIVE_ROLES
    for record in d.records():
        audio = {role: d.load(d.path(role, record), record) for role in roles}
        reference = audio['reference']
        accuracy = {role: d.metric(audio[role], reference) for role in roles if role != 'reference'}
        architecture = {'h1_ARM_vs_native': d.metric(audio['h1-arm64'], audio['native-h1']),
            'h2_ARM_vs_native': d.metric(audio['h2-arm64'], audio['native-h2']),
            'h2_Intel_vs_ARM': d.metric(audio['h2-x86_64'], audio['h2-arm64']),
            'h2_ARM_vs_h1_ARM': d.metric(audio['h2-arm64'], audio['h1-arm64'])}
        old, new = accuracy['h1-arm64'], accuracy['h2-arm64']
        regression = {'rmse_delta': new['rmse'] - old['rmse'],
            'max_abs_error_delta': new['max_abs_error'] - old['max_abs_error'],
            'equal_samples_delta': new['equal_samples'] - old['equal_samples'],
            'samples_over_tolerance_delta': new['samples_over_1e_minus6'] - old['samples_over_1e_minus6'],
            'worse_rmse': new['rmse'] > old['rmse'], 'worse_maximum': new['max_abs_error'] > old['max_abs_error'],
            'fewer_equal_samples': new['equal_samples'] < old['equal_samples'],
            'lost_tolerance_pass': old['passes_1e_minus6'] and not new['passes_1e_minus6']}
        rows.append(record | {'raw_audio_sha256': {role: d.raw_sha(value) for role, value in audio.items()},
            'reference_accuracy': accuracy, 'architecture': architecture, 'regression': regression,
            'window_reference_accuracy': {name: {role: d.metric(audio[role][s:e], reference[s:e])
                for role in ['h1-arm64', 'h2-arm64', 'h2-x86_64']} for name, (s, e) in intervals(record).items()},
            'complete_output_levels': {role: {'peak': float(np.max(np.abs(audio[role]))), 'rms': rms(audio[role])} for role in d.ROLES},
            'window_output_levels': {name: {role: {'peak': float(np.max(np.abs(audio[role][s:e]))),
                'rms': rms(audio[role][s:e]),
                'sample_words_abs_at_or_above_point4_FS': int(np.count_nonzero(np.abs(audio[role][s:e]) >= .4))}
                for role in d.ROLES} for name, (s, e) in intervals(record).items()}})
        del audio
    mapping, pairs = [], []
    positions = d.read(OUT / 'INPUTS.json')['positions']
    limits = d.read(OUT / 'DECLARATION.json')['mapping_guards']
    record_index = {(r['rate'], r['case'], r['probe']): r for r in d.records()}
    for rate in [44100, 48000, 96000]:
        for role in roles:
            center_record = record_index[(rate, 'G2', 'full.wav')]
            center_full = d.load(d.path(role, center_record), center_record)
            center_half_record = record_index[(rate, 'G2', 'half.wav')]
            center_half = d.load(d.path(role, center_half_record), center_half_record)
            center_observation = pair_observation(center_full, center_half, center_record, limits)
            start, end = intervals(center_record)['held']
            center_levels = {'full': center_full[start:end], 'half': center_half[start:end]}
            for position in positions:
                record = record_index[(rate, position['case'], 'full.wav')]
                half_record = record_index[(rate, position['case'], 'half.wav')]
                full = d.load(d.path(role, record), record)
                half = d.load(d.path(role, half_record), half_record)
                observation = pair_observation(full, half, record, limits)
                observed = {level: ratio_db(audio[start:end], center_levels[level])
                            for level, audio in [('full', full), ('half', half)]}
                expected = 72 * (position['normalized'] - .5)
                errors = {level: value - expected for level, value in observed.items()}
                mapping.append({'rate': rate, 'role': role, 'case': position['case'],
                    'kind': position['kind'], 'normalized': position['normalized'], 'normalized_bits': position['bits'],
                    'own_pair_guard_observation': observation,
                    'center_anchor_pair_guard_observation': center_observation,
                    'all_own_and_center_pair_guards_pass': observation['all_pair_guards_pass'] and center_observation['all_pair_guards_pass'],
                    'observed_relative_center_level_db': observed, 'fixed72_expected_db': expected,
                    'observed_minus_fixed72_db': errors,
                    'fixed72_within_point005_db': all(abs(error) <= limits['fixed72_level_error_abs_db'] for error in errors.values()),
                    'no_gain_scalar_fitted_or_applied': True})
                pairs.append({'rate': rate, 'role': role, 'case': position['case']} | observation)
    summaries = {'all42': {role: summarize([r['reference_accuracy'][role] for r in rows])
                          for role in ['h1-arm64', 'h2-arm64', 'h2-x86_64']}}
    for rate in [44100, 48000, 96000]:
        for kind in ['anchor', 'lower_math_discriminator', 'observable_inverse_discriminator']:
            selected = [r for r in rows if r['rate'] == rate and r['kind'] == kind]
            summaries[f'{rate}/{kind}'] = {role: summarize([r['reference_accuracy'][role] for r in selected])
                                         for role in ['h1-arm64', 'h2-arm64', 'h2-x86_64']}
    regressions = [r for r in rows if any(r['regression'][name] for name in
        ['worse_rmse', 'worse_maximum', 'fewer_equal_samples', 'lost_tolerance_pass'])]
    d.dump_new(OUT / 'RESULTS.json', {
        'original_freeze_sha256': d.sha(OUT / 'FROZEN-BEFORE.json'),
        'native_lock_sha256': d.sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'),
        'role_receipt_sha256': {role: d.sha(OUT / f'RENDER-{role}.json') for role in d.ROLES},
        'actual_outputs': 168, 'native_outputs': 84, 'conditions_per_role': 42,
        'primary': 'Alloriginalrawfloat32stereosamples,includingprefix/wake/live/tail.Noalignment/trim/fittedscalaroroutputcorrection.',
        'records': rows, 'raw_summary': summaries, 'matched_pair_diagnostics': pairs,
        'fixed72_mapping_diagnostics': mapping,
        'mapping_pair_guard_failures': [r for r in mapping if not r['all_own_and_center_pair_guards_pass']],
        'regressions_any_metric_count': len(regressions), 'regressions_any_metric': regressions,
        'H2_complete_1e_minus6_passes': sum(r['reference_accuracy']['h2-arm64']['passes_1e_minus6'] for r in rows),
        'H2_complete_1e_minus6_failures': [r for r in rows if not r['reference_accuracy']['h2-arm64']['passes_1e_minus6']],
        'old_periodicity_is_observation_not_gate': True,
        'all_failures_retained': True, 'no_promotion_by_analysis': True,
        'limitation': 'Finitefreshcohortonly;allprefix/F0/44.1kerrorsretained. Fixed72diagnosticsdonotassertthereferenceinternalmathgraph. Closedpriorfailedgatesremainimmutable.'})
    flat = [{k: row[k] for k in ['key', 'rate', 'case', 'probe', 'kind']} |
            {'model': role} | row['reference_accuracy'][role] for row in rows for role in ['h1-arm64', 'h2-arm64', 'h2-x86_64']]
    with (OUT / 'RAW-SCORES.csv').open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(flat[0]))
        writer.writeheader()
        writer.writerows(flat)
    print('Results:', d.sha(OUT / 'RESULTS.json'))
    print('Rawsummary:', summaries['all42'])
    print('Regressions:', len(regressions))


if __name__ == '__main__':
    main()
