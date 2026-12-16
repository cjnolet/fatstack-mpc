#!/usr/bin/env python3
"""Selective source/text closeout and posthash audit; no DSP or new scoring."""
from pathlib import Path
import driver as d


def main():
    out = d.OUT
    frozen = d.check()
    native = d.verify_native()
    receipts = {role: d.verify_role(role) for role in d.ROLES}
    result = d.read(out / 'RESULTS.json')
    promotion = d.read(out / 'PROMOTION-RESULTS.json')
    assert result['original_freeze_sha256'] == d.sha(out / 'FROZEN-BEFORE.json')
    assert promotion['results_sha256'] == d.sha(out / 'RESULTS.json')
    assert result['native_lock_sha256'] == d.sha(out / 'NATIVE-PREDICTIONS-FROZEN.json')
    assert all(receipts[role]['native_parity']['all42_bitwise_exact'] for role in d.ROLES if role != 'reference')
    assert promotion['all_gates_pass'] and all(promotion['gates'].values())
    rows = result['records']
    failed = [r for r in rows if not r['reference_accuracy']['h2-arm64']['passes_1e_minus6']]
    assert len(rows) == 42 and len(failed) == 1 and result['regressions_any_metric_count'] == 0
    summaries = result['raw_summary']['all42']
    old, new = summaries['h1-arm64'], summaries['h2-arm64']
    exact_windows = {window: sum(r['window_reference_accuracy'][window]['h2-arm64']['audio_bytes_equal'] for r in rows)
                     for window in ['prefix', 'first128', 'first4096', 'live', 'held', 'tail']}
    fail = failed[0]
    per_rate = {str(rate): {'conditions': 14, 'H1_passes': sum(r['reference_accuracy']['h1-arm64']['passes_1e_minus6'] for r in rows if r['rate'] == rate),
                           'H2_passes': sum(r['reference_accuracy']['h2-arm64']['passes_1e_minus6'] for r in rows if r['rate'] == rate)}
                for rate in [44100, 48000, 96000]}
    lines = ['# Fresh Gain inverse confirmation — closed', '',
        '**All9 frozen parameter-encoding gates pass. Complete raw accuracy is41/42',
        'within1e−6FS; whole-plugin sample identity is not established.**', '',
        'The remaining failure is44.1kHz, Gain+36dB, full input. Its complete RMS',
        f'error is {fail["reference_accuracy"]["h2-arm64"]["rmse"]:.15g}FS and maximum is',
        f'{fail["reference_accuracy"]["h2-arm64"]["max_abs_error"]:.15g}FS. H1 and H2 are byte-identical',
        'on this anchor. The discrepancy lies in the first4096live frames; the held',
        'window is exact. The first4096 output peak is0.9885520935058594FS in both',
        'reference and candidate. All prefix/wake/live/tail samples remain in primary',
        'scores. No failed case or startup was removed.', '',
        '| Complete raw comparison | H1 | H2 ARM/Intel |', '|---|---:|---:|',
        f'| Conditions |42|42|',
        f'| Mean recording RMS error FS |{old["mean_recording_rmse"]:.12g}|{new["mean_recording_rmse"]:.12g}|',
        f'| Worst maximum error FS |{old["worst_raw_maximum"]:.12g}|{new["worst_raw_maximum"]:.12g}|',
        f'| Within1e−6FS |{old["passes_1e_minus6"]}/42|{new["passes_1e_minus6"]}/42|',
        f'| Complete recordings bitwise exact |{old["bitwise_equal_recordings"]}/42|{new["bitwise_equal_recordings"]}/42|', '',
        '| Rate | H1 within1e−6 | H2 within1e−6 |', '|---|---:|---:|']
    lines.extend(f'|{rate}|{value["H1_passes"]}/14|{value["H2_passes"]}/14|' for rate, value in per_rate.items())
    lines += ['', 'All42 held windows match reference bit for bit;39/42 complete live',
        'suffixes are exact. Every complete recording retains the known reference',
        'silence floor and small tail differences. These prevent whole-record',
        'bitwise equality and remain included in the scores.', '',
        'All six observable upper-probe recordings improve both complete and held',
        'RMS error; all six held errors become zero. All36 anchor/lower controls are',
        'byte-identical H1. No per-metric regression was found. All63 required',
        'matched-instance/center guards and fixed72span diagnostics pass.', '',
        'All84 native predictions were frozen before any actual audio. Each of',
        'H1 ARM, H2 ARM and H2 Intel equals its native predictor over42outputs and',
        '56,624,372float32 channel words. Actual metadata and output hashes verify.', '',
        '| Frozen criterion | Pass |', '|---|---|']
    lines.extend(f'|{name}|{value}|' for name, value in promotion['gates'].items())
    lines += ['', 'History and criteria were fixed before fresh outputs. Full and half',
        'inputs ran in separate fresh instances, with positive-zero prefixes and',
        'identical controls and phase. The2e−7FS pair guard applies only to the',
        'declared linear held window. The old within-record periodicity diagnostic',
        'is retained as an observation. The original closed64 mapping failure and',
        'all prior failures are unchanged; this separate intervention does not',
        'retroactively change them.', '',
        'The proposed universal whole-record1e−6 gate was explicitly revised by',
        'root before this cohort, because known44.1kHz HP-wake/F0 behavior is outside',
        'this parameter-encoding correction. All42 threshold counts and every failed',
        'case remain prominent above and in RESULTS.json/PROMOTION-RESULTS.json.', '',
        'The candidate changes Gain inverse/desktop syncing only. Raw DSP source',
        'is unchanged. No fitting, alignment, rescaling of primary outputs, audio',
        'rerender, threshold adjustment, source retune or product promotion occurred.',
        'This finite Gain study does not establish all-input/settings/plugin identity.', '']
    with (out / 'REPORT.md').open('x') as stream:
        stream.write('\n'.join(lines))
    text_extensions = {'.py', '.json', '.md', '.csv', '.log', '.txt', '.h', '.cpp'}
    text_files = [p for p in sorted(out.rglob('*')) if p.is_file() and p.suffix.lower() in text_extensions
                  and p.name not in ['CHECKPOINT-MANIFEST.json', 'POSTHASH-AUDIT.json']]
    audio_files = [p for p in sorted(out.rglob('*.wav')) if p.is_file()]
    assert len(audio_files) == 258  #6inputs+84native+168actual.
    pins = dict(frozen['files']) | native['files']
    for receipt in receipts.values():
        pins |= receipt['files']
    d.verify_files(pins)
    posthash = {'status': 'ALL_FROZEN_SOURCE_INPUT_ARTIFACT_AND_OUTPUT_HASHES_VERIFIED_AFTER_SCORING',
        'original_freeze_sha256': d.sha(out / 'FROZEN-BEFORE.json'),
        'original_frozen_files_verified': len(frozen['files']), 'native_files_verified': len(native['files']),
        'actual_files_and_logs_verified': sum(len(r['files']) for r in receipts.values()),
        'unique_dependency_output_paths_verified': len(pins),
        'actual_role_receipt_sha256': {role: d.sha(out / f'RENDER-{role}.json') for role in receipts},
        'results_sha256': d.sha(out / 'RESULTS.json'), 'promotion_results_sha256': d.sha(out / 'PROMOTION-RESULTS.json'),
        'no_frozen_dependency_or_output_mutation': True}
    d.dump_new(out / 'POSTHASH-AUDIT.json', posthash)
    text_files.append(out / 'POSTHASH-AUDIT.json')
    d.dump_new(out / 'CHECKPOINT-MANIFEST.json', {
        'status': 'CLOSED_FRESH_GAIN_ENCODING_CONFIRMATION_ALL9_GATES_PASS_RAW41_OF42',
        'original_freeze_sha256': d.sha(out / 'FROZEN-BEFORE.json'),
        'criteria_before_sha256': d.sha(out / 'CRITERIA-BEFORE.json'),
        'native_lock_sha256': d.sha(out / 'NATIVE-PREDICTIONS-FROZEN.json'),
        'results_sha256': d.sha(out / 'RESULTS.json'), 'promotion_results_sha256': d.sha(out / 'PROMOTION-RESULTS.json'),
        'posthash_audit_sha256': d.sha(out / 'POSTHASH-AUDIT.json'),
        'actual_outputs': 168, 'native_outputs': 84, 'new_inputs': 6,
        'whole_complete_H2_within_1e_minus6': 41, 'whole_complete_conditions': 42,
        'whole_complete_failure_keys': [r['key'] for r in failed], 'per_rate_complete_1e_minus6_counts': per_rate,
        'bitwise_exact_H2_window_counts_out_of42': exact_windows,
        'all9_encoding_gates_pass': True, 'candidate_regressions_any_metric': result['regressions_any_metric_count'],
        'all_three_own_roles_exact_native_each_56624372_channel_words': True,
        'no_original_frozen_dependency_or_output_change': True,
        'selective_source_text_files_count': len(text_files),
        'selective_source_text_bytes': sum(p.stat().st_size for p in text_files),
        'selective_source_text_files': {str(p.relative_to(out)): {'sha256': d.sha(p), 'bytes': p.stat().st_size} for p in text_files},
        'retained_audio_files_count': len(audio_files),
        'retained_audio_files': {str(p.relative_to(out)): {'sha256': d.sha(p), 'bytes': p.stat().st_size} for p in audio_files},
        'parameter_only_node_library_sha256': d.sha(out / 'selection/parameter_nodes.dylib'),
        'no_whole_plugin_identity_claim': True,
        'no_git_product_promotion_install_ui_or_device_action_by_this_agent': True})
    print('Freshcloseout:', d.sha(out / 'CHECKPOINT-MANIFEST.json'))
    print('Posthashaudit:', d.sha(out / 'POSTHASH-AUDIT.json'))
    print('Selective source/text:', len(text_files), 'files;', sum(p.stat().st_size for p in text_files), 'bytes')
    print('Retainedaudio:', len(audio_files), 'WAVs;completeH2accuracy41/42within1e-6FS')


if __name__ == '__main__':
    main()
