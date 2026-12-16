#!/usr/bin/env python3
"""Report and inventory the closed cohort; no DSP, fitting or new audio."""
from collections import Counter
from pathlib import Path
import driver

OUT = Path(__file__).resolve().parent


def main():
    frozen = driver.check()
    native = driver.verify_native()
    roles = {role: driver.verify_role(role) for role in driver.ROLES}
    assert all(receipt['native_parity']['all16_bitwise_exact'] for role, receipt in roles.items()
               if role != 'reference')
    results = driver.read(OUT / 'RESULTS.json')
    promotion = driver.read(OUT / 'PROMOTION-RESULTS.json')
    criteria = driver.read(OUT / 'PROMOTION-CRITERIA-BEFORE.json')
    recovery = driver.read(OUT / 'SERIALIZATION-RECOVERY-FROZEN.json')
    driver.verify_files(criteria['files'])
    driver.verify_files(recovery['files'])
    assert promotion['results_sha256'] == driver.sha(OUT / 'RESULTS.json')
    assert promotion['criteria_lock_sha256'] == driver.sha(OUT / 'PROMOTION-CRITERIA-BEFORE.json')
    rows = results['records']
    old = results['raw_summary']['all16']['fatstack_vs_reference']
    new = results['raw_summary']['all16']['candidate_arm64_vs_reference']
    gate_failures = [name for name, value in promotion['gates'].items() if not value]
    guard_counts = dict(Counter(name for row in results['fixed_mapping_diagnostics']
                                for name, value in row['guards'].items() if not value))
    mapping = [r for r in results['fixed_mapping_diagnostics']
               if r['role'] in ['reference', 'candidate-arm64', 'candidate-x86_64']]
    fixed72_max = max(abs(error) for row in mapping
                      for error in row['observed_minus_fixed_hypothesis_db']['72'].values())
    lines = ['# Closed equal-position Gain audit', '',
        '**Frozen promotion result: FAIL (6/7 gates pass).** The sole failed gate',
        'requires every declared static mapping guard, including the center anchor.',
        'No thresholds, scores, sources or plans were changed after outputs.', '',
        'All64 actual outputs and32 native predictions completed. The32 native',
        'predictions were frozen before actual audio. Each of raw208 ARM, raw209 ARM',
        'and raw209 Intel equals its native predictor in all16 recordings:',
        '14,976,000 float32 channel words per role. Center Gain is unchanged.', '',
        '| Complete raw comparison | Raw208 | Range-only raw209 |',
        '|---|---:|---:|',
        f'| Mean recording RMS error | {old["mean_recording_rmse"]:.12g} | {new["mean_recording_rmse"]:.12g} |',
        f'| Worst absolute error FS | {old["worst_raw_maximum"]:.12g} | {new["worst_raw_maximum"]:.12g} |',
        f'| Bitwise exact recordings | {old["bitwise_equal_recordings"]}/16 | {new["bitwise_equal_recordings"]}/16 |',
        f'| Recordings within1e−6FS | {old["passes_1e_minus6"]}/16 | {new["passes_1e_minus6"]}/16 |', '',
        'All10 static Gain anchor recordings are bitwise exact to reference.',
        'Both quiet off-grid automation recordings pass1e−6FS but differ in sample',
        'words. The four hot automation recordings still exceed1e−6FS. All eight',
        'non-center static RMS scores improve; every rate/family mean RMS improves.',
        f'Per-metric regressions retained: {results["candidate_regressions_any_metric_count"]}.', '',
        'The declared waveform periodicity and full/half-linearity guards fail in',
        'the reference and candidate identically at center Gain. At48kHz center',
        'the fixed-half waveform difference reaches1.97464e−6FS; at96kHz it reaches',
        '5.72810e−6FS. At+36dB these grow to0.000124604 and0.000361428FS.',
        'Reference/candidate static recordings remain bitwise identical, including',
        'these observations. Center-anchor guard propagation marks all relative',
        'mapping rows invalid under the frozen rules. This is not evidence of a',
        'candidate/reference difference, but the failed predeclared gate stands.',
        'Headroom, activity and RMS full/half level guards pass.',
        f'Fixed72span diagnostic error is at most {fixed72_max:.12g}dB, below.005dB;',
        'that diagnostic does not override its failed waveform guards.', '',
        '| Promotion gate | Pass |', '|---|---|']
    lines.extend(f'| {name} | {value} |' for name, value in promotion['gates'].items())
    lines += ['', 'The first frozen analysis attempt failed only during JSON serialization of',
        'NumPy boolean guard values, leaving an empty results file. Root approved',
        'an additive, separately frozen adapter that converts only `np.generic`',
        'scalars with `.item()`. It serialized240 booleans, kept `allow_nan=False`,',
        'preserved the empty attempt and failure receipt, and reran the unchanged',
        'analysis. No audio was rerendered. The original source/scorer hashes remain',
        'unchanged. The earlier unfrozen input-period preflight failure and original',
        'input hashes are also retained.', '',
        'This is a closed finite cohort, not whole-plugin sample identity. No new',
        'candidate, fit, mapping correction, source edit or output overwrite followed',
        'the observed results. Remaining Gain arithmetic and nonlinear interactions',
        'require a separately declared study.', '']
    with (OUT / 'REPORT.md').open('x') as stream:
        stream.write('\n'.join(lines))
    text_extensions = {'.py', '.json', '.md', '.csv', '.log', '.txt'}
    text_files = [p for p in sorted(OUT.rglob('*')) if p.is_file()
                  and p.suffix.lower() in text_extensions
                  and p.name != 'CHECKPOINT-MANIFEST.json']
    audio_files = [p for p in sorted(OUT.rglob('*.wav')) if p.is_file()]
    assert len(audio_files) == 102  # Six inputs,32 native predictions,64actuals.
    manifest = {
        'status': 'CLOSED_FROZEN_COHORT_RANGE_ONLY_PROMOTION_FAILED_6_OF_7',
        'original_freeze_sha256': driver.sha(OUT / 'FROZEN-BEFORE.json'),
        'native_predictions_lock_sha256': driver.sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'),
        'results_sha256': driver.sha(OUT / 'RESULTS.json'),
        'promotion_criteria_sha256': driver.sha(OUT / 'PROMOTION-CRITERIA-BEFORE.json'),
        'promotion_results_sha256': driver.sha(OUT / 'PROMOTION-RESULTS.json'),
        'serialization_recovery_lock_sha256': driver.sha(OUT / 'SERIALIZATION-RECOVERY-FROZEN.json'),
        'role_receipt_sha256': {role: driver.sha(OUT / f'RENDER-{role}.json') for role in roles},
        'all_original_frozen_dependencies_unchanged': True,
        'original_frozen_dependency_files_verified': len(frozen['files']),
        'native_files_hash_verified': len(native['files']),
        'actual_files_and_logs_hash_verified': sum(len(r['files']) for r in roles.values()),
        'actual_outputs': 64, 'native_outputs': 32, 'new_inputs': 6,
        'all_three_own_roles_exact_native_each_14976000_words': True,
        'all_promotion_gates_pass': promotion['all_promotion_gates_pass'],
        'promotion_failed_gates': gate_failures,
        'individual_static_guard_failure_counts': guard_counts,
        'relative_mapping_rows_with_failed_own_or_center_guard': len(results['mapping_guard_failures']),
        'candidate_regressions_any_metric': results['candidate_regressions_any_metric_count'],
        'text_source_files_count': len(text_files),
        'text_source_bytes': sum(p.stat().st_size for p in text_files),
        'text_source_files': {str(p.relative_to(OUT)): {'sha256': driver.sha(p), 'bytes': p.stat().st_size}
                              for p in text_files},
        'retained_audio_files_count': len(audio_files),
        'retained_audio_files': {str(p.relative_to(OUT)): {'sha256': driver.sha(p), 'bytes': p.stat().st_size}
                                 for p in audio_files},
        'no_source_plan_threshold_or_audio_overwrite': True,
        'no_product_install_git_ui_or_device_change_by_this_agent': True}
    driver.dump_new(OUT / 'CHECKPOINT-MANIFEST.json', manifest)
    print('Closeout manifest:', driver.sha(OUT / 'CHECKPOINT-MANIFEST.json'))
    print('Text/source files:', len(text_files), 'bytes:', manifest['text_source_bytes'])
    print('Retained audio files:', len(audio_files), 'failed promotion gates:', gate_failures)


if __name__ == '__main__':
    main()
