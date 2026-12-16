#!/usr/bin/env python3
"""Full raw scoring plus fixed-law Gain mapping diagnostics. No fitted scalars."""
import csv
import numpy as np
from driver import (OUT, FROZEN_SHA, ROLES, NATIVE_ROLES, check, dump_new, load, metric, path,
                    raw_sha, read, records, sha, verify_native, verify_role)


def rms(audio):
    return float(np.sqrt(np.mean(audio.astype(np.float64) ** 2)))


def level_ratio_db(a, b):
    return float(20 * np.log10(max(rms(a), 1e-30) / max(rms(b), 1e-30)))


def summary(metrics):
    return {'recordings': len(metrics), 'worst_raw_maximum': max(m['max_abs_error'] for m in metrics),
            'mean_recording_rmse': float(np.mean([m['rmse'] for m in metrics])),
            'bitwise_equal_recordings': sum(m['audio_bytes_equal'] for m in metrics),
            'passes_1e_minus6': sum(m['passes_1e_minus6'] for m in metrics),
            'channel_words': sum(m['samples'] for m in metrics),
            'different_words': sum(m['different_samples'] for m in metrics),
            'words_over_1e_minus6': sum(m['samples_over_1e_minus6'] for m in metrics)}


def static_observation(full, half, rate, limits, idle):
    linear_error = float(np.max(np.abs(full.astype(float) - 2 * half.astype(float))))
    repeat_error = max(float(np.max(np.abs(window[:rate // 2].astype(float)
                       - window[rate // 2:].astype(float)))) for window in [full, half])
    peak = max(float(np.max(np.abs(full))), float(np.max(np.abs(half))))
    minimum_peak = min(float(np.max(np.abs(window[start:start + 64])))
                       for window in [full, half] for start in range(0, len(window) - 63, 64))
    level_delta = level_ratio_db(full, half) - 20 * np.log10(2.)
    guards = {
        'held_headroom': peak < limits['headroom_peak_below_fs'],
        'held_fixed_half_linearity': linear_error <= limits['half_linearity_max_abs_fs'],
        'held_periodic_steadiness': repeat_error <= limits['held_half_repeat_max_abs_fs'],
        'held_full_half_level_relation': abs(level_delta) <= limits['held_full_vs_twice_half_level_delta_abs_db'],
        'held_activity': minimum_peak > limits['held_minimum64frame_peak_above_idle_multiple'] * idle}
    return {'guards': guards, 'all_mapping_guards_pass': all(guards.values()),
            'held_full_peak': float(np.max(np.abs(full))), 'held_half_peak': float(np.max(np.abs(half))),
            'held_fixed_half_linearity_max_abs': linear_error, 'held_half_period_repeat_max_abs': repeat_error,
            'held_full_half_level_relation_error_db': float(level_delta),
            'held_minimum64frame_peak': minimum_peak, 'idle_threshold': idle}


def main():
    check()
    verify_native()
    for role in ROLES:
        verify_role(role)
    assert not (OUT / 'RESULTS.json').exists()
    all_records = records()
    arrays = {role: {r['key']: load(path(role, r), r) for r in all_records}
              for role in ROLES + NATIVE_ROLES}
    rows = []
    for record in all_records:
        key = record['key']
        ref = arrays['reference'][key]
        rows.append(record | {
            'raw_audio_sha256': {role: raw_sha(arrays[role][key]) for role in arrays},
            'fatstack_vs_reference': metric(arrays['fatstack'][key], ref),
            'native208_vs_reference': metric(arrays['native208'][key], ref),
            'fatstack_vs_native208': metric(arrays['fatstack'][key], arrays['native208'][key]),
            'candidate_arm64_vs_reference': metric(arrays['candidate-arm64'][key], ref),
            'candidate_x86_64_vs_reference': metric(arrays['candidate-x86_64'][key], ref),
            'native209_vs_reference': metric(arrays['native209'][key], ref),
            'candidate_arm64_vs_native209': metric(arrays['candidate-arm64'][key], arrays['native209'][key]),
            'candidate_x86_64_vs_arm64': metric(arrays['candidate-x86_64'][key], arrays['candidate-arm64'][key]),
            'candidate_arm64_vs_raw208': metric(arrays['candidate-arm64'][key], arrays['fatstack'][key])})
        old, new = rows[-1]['fatstack_vs_reference'], rows[-1]['candidate_arm64_vs_reference']
        rows[-1]['candidate_minus_raw208_reference_regression'] = {
            'rmse_delta': new['rmse'] - old['rmse'], 'max_abs_error_delta': new['max_abs_error'] - old['max_abs_error'],
            'equal_samples_delta': new['equal_samples'] - old['equal_samples'],
            'samples_over_tolerance_delta': new['samples_over_1e_minus6'] - old['samples_over_1e_minus6'],
            'worse_rmse': new['rmse'] > old['rmse'], 'worse_maximum': new['max_abs_error'] > old['max_abs_error'],
            'fewer_equal_samples': new['equal_samples'] < old['equal_samples'],
            'lost_tolerance_pass': old['passes_1e_minus6'] and not new['passes_1e_minus6']}
    mapping_rows, offgrid_rows, event_rows = [], [], []
    guard_limits = read(OUT / 'DECLARATION.json')['guards']
    idle = float.fromhex(guard_limits['idle_threshold_fs_hex'])
    control = read(OUT / 'CONTROL-WORDS.json')['events']
    for rate in [48000, 96000]:
        for role in arrays:
            anchor = arrays[role][f'static-{rate}/G2/probe.wav']
            anchor_full = anchor[round(1.5 * rate):round(2.5 * rate)]
            anchor_half = anchor[round(4.5 * rate):round(5.5 * rate)]
            anchor_observation = static_observation(anchor_full, anchor_half, rate, guard_limits, idle)
            for i, normalized in enumerate([0., .25, .5, .75, 1.]):
                audio = arrays[role][f'static-{rate}/G{i}/probe.wav']
                full = audio[round(1.5 * rate):round(2.5 * rate)]
                half = audio[round(4.5 * rate):round(5.5 * rate)]
                observation = static_observation(full, half, rate, guard_limits, idle)
                observed = {'full': level_ratio_db(full, anchor_full), 'half': level_ratio_db(half, anchor_half)}
                fixed = {str(span): span * (normalized - .5) for span in [48, 72]}
                mapping_rows.append(observation | {'rate': rate, 'role': role, 'normalized': normalized,
                    'own_static_mapping_guards_pass': observation['all_mapping_guards_pass'],
                    'center_anchor_mapping_guard_observation': anchor_observation,
                    'all_mapping_guards_pass': observation['all_mapping_guards_pass'] and anchor_observation['all_mapping_guards_pass'],
                    'observed_level_relative_same_role_Gain_center_db': observed,
                    'fixed_linear_hypotheses_db': fixed,
                    'observed_minus_fixed_hypothesis_db': {
                        str(span): {level: observed[level] - fixed[str(span)] for level in observed}
                        for span in [48, 72]},
                    'no_scalar_fitted_or_applied_to_primary': True})
            events = next(item['quiet_events'] for item in control if item['rate'] == rate)
            audio = arrays[role][f'quiet-events-{rate}/offgrid/probe.wav']
            for i, event in enumerate(events):
                start, end = event['frame'] + round(.4 * rate), event['frame'] + round(.55 * rate)
                assert end < (events[i + 1]['frame'] if i + 1 < len(events) else len(audio))
                held = audio[start:end]
                offgrid_rows.append({'rate': rate, 'role': role, 'event_index': i,
                    'requested_gain_normalized': event['value'], 'requested_gain_bits': event['bits'],
                    'event_frame': event['frame'], 'held_frame_interval': [start, end],
                    'held_rms': rms(held), 'held_peak': float(np.max(np.abs(held))),
                    'scope': 'Unscaled diagnostic only. Phase/window differs from static center, so no inferred targetdB from this RMS.'})
        for family, cases, event_name in [('quiet-events', ['offgrid'], 'quiet_events'),
                                           ('hot-events', ['F0', 'F71'], 'hot_events')]:
            events = next(item[event_name] for item in control if item['rate'] == rate)
            for case in cases:
                key = f'{family}-{rate}/{case}/probe.wav'
                for i, event in enumerate(events):
                    start = max(0, event['frame'] - round(.01 * rate))
                    end = min(len(arrays['reference'][key]), event['frame'] + round(.2 * rate))
                    event_rows.append({'rate': rate, 'family': family, 'case': case, 'event_index': i,
                        'requested_gain_bits': event['bits'], 'frame_interval': [start, end],
                        'fatstack_vs_reference': metric(arrays['fatstack'][key][start:end], arrays['reference'][key][start:end]),
                        'candidate_arm64_vs_reference': metric(arrays['candidate-arm64'][key][start:end], arrays['reference'][key][start:end]),
                        'scope': 'Declared local diagnostic; full original recording remains primary.'})
    comparisons = ['fatstack_vs_reference', 'candidate_arm64_vs_reference', 'candidate_x86_64_vs_reference']
    summaries = {'all16': {name: summary([r[name] for r in rows]) for name in comparisons}}
    for rate in [48000, 96000]:
        for family in ['static', 'quiet-events', 'hot-events']:
            summaries[f'{family}-{rate}'] = {name: summary([r[name] for r in rows
                if r['rate'] == rate and r['family'] == family]) for name in comparisons}
    guard_failures = [r for r in mapping_rows if not r['all_mapping_guards_pass']]
    regressions = [r for r in rows if any(r['candidate_minus_raw208_reference_regression'][name]
        for name in ['worse_rmse', 'worse_maximum', 'fewer_equal_samples', 'lost_tolerance_pass'])]
    gates = {
        'raw208_ARM_all16_exact_native208': all(r['fatstack_vs_native208']['audio_bytes_equal'] for r in rows),
        'raw209_ARM_all16_exact_native209': all(r['candidate_arm64_vs_native209']['audio_bytes_equal'] for r in rows),
        'raw209_Intel_all16_within_1e_minus6_ARM': all(r['candidate_x86_64_vs_arm64']['passes_1e_minus6'] for r in rows),
        'center_Gain_bothrates_bitwise_unchanged': all(r['candidate_arm64_vs_raw208']['audio_bytes_equal'] for r in rows if r['family'] == 'static' and r['case'] == 'G2')}
    result = {'original_freeze_sha256': FROZEN_SHA,
        'native_predictions_lock_sha256': sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'),
        'role_receipt_sha256': {role: sha(OUT / f'RENDER-{role}.json') for role in ROLES},
        'actual_outputs': 64, 'native_outputs': 32,
        'primary': 'All originalposition rawfloat32 stereo samples at equalrequestednormalized controls; startup, fullhalftransition, events and release retained. No scalar, alignment, trim or output fitting.',
        'architecture_and_center_gates': gates, 'all_architecture_and_center_gates_pass': all(gates.values()),
        'raw_summary': summaries, 'records': rows,
        'fixed_mapping_diagnostics': mapping_rows, 'mapping_guard_failures': guard_failures,
        'offgrid_held_observations': offgrid_rows, 'event_window_diagnostics': event_rows,
        'candidate_regressions_any_metric_count': len(regressions), 'candidate_regressions_any_metric': regressions,
        'all_failures_retained': True, 'candidate': 'Rootpreselectedrange-only209beforeanyfreshoutputs; noaudiofittingorconditionexpansion.',
        'offgrid_arithmetic_limitation': 'Controltable contains independent mathworddiscriminators;209evaluates range-only unchangedadapter. It does not choose among alternative publicmapping arithmetic graphs.',
        'limitation': 'Bounded audit only; engineering1e-6 threshold is separately reported from exactsampleword equality. Mapping guard failure limits that diagnostic and does not remove its primary result.'}
    dump_new(OUT / 'RESULTS.json', result)
    flat = [{key: row[key] for key in ['key', 'family', 'rate', 'case']} | {'comparison': name} | row[name]
            for row in rows for name in comparisons]
    with (OUT / 'RAW-SCORES.csv').open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(flat[0]))
        writer.writeheader()
        writer.writerows(flat)
    print('Results:', sha(OUT / 'RESULTS.json'))
    print('Raw summary:', summaries['all16'])
    print('Mapping guard failures:', len(guard_failures))


if __name__ == '__main__':
    main()
