#!/usr/bin/env python3
"""Close reused actual automation evidence with all unresolved errors retained."""
import driver as d


def main():
    out = d.OUT
    frozen = d.check()
    receipts = {role: d.verify_role(role) for role in d.ROLES}
    rows = [{'role': role} | row for role, receipt in receipts.items() for row in receipt['comparisons']['records']]
    gates = {role: receipt['comparisons']['gates'] for role, receipt in receipts.items()}
    assert len(rows) == 12 and all(all(g.values()) for g in gates.values())
    hot = [r for r in rows if r['family'] == 'hot-events']
    quiet = [r for r in rows if r['family'] == 'quiet-events']
    unresolved = [r for r in rows if not r['actual_vs_old_reference']['passes_1e_minus6']]
    assert len(hot) == 8 and len(quiet) == 4 and len(unresolved) == 8
    result = {'freeze_sha256': d.sha(out / 'FROZEN-BEFORE.json'), 'actual_outputs': 12,
        'new_reference_outputs': 0, 'new_inputs_or_conditions': 0,
        'scope': 'Reusedactualregressiononly;oldinputs/plans/referenceandknownH2nativegoldensunchanged.',
        'gates_per_role': gates, 'all_gates_pass': True,
        'actual_channel_words_per_role': {role: receipt['comparisons']['channel_words'] for role, receipt in receipts.items()},
        'records': rows, 'whole_raw_reference_1e_minus6_passes': len(quiet),
        'whole_raw_reference_conditions': 12, 'unresolved_hot_reference_failures': unresolved,
        'hot_reference_residuals_unchanged_from_H1': True,
        'metadata_caveat': frozen['metadata_caveat'], 'not_whole_plugin_identity': True}
    d.dump(out / 'RESULTS.json', result)
    lines = ['# Reused actual Gain automation regression', '',
        'All frozen regression gates pass for ARM and Intel. All12 actual H2 outputs',
        'equal their known H2 native goldens byte for byte. The two quiet Gain',
        'automation recordings per architecture equal the historical reference',
        'exactly. The four hot recordings per architecture equal the prior H1 actual',
        'outputs exactly, preserving their unresolved reference errors.', '',
        '**Reference accuracy remains4/12 within1e−6FS: all eight hot outputs exceed',
        'that threshold.** These are four distinct hot conditions repeated across two',
        'architectures; no new reference, input or condition was created.', '',
        '| Architecture | Actual/native words exact | Quiet/reference | Hot/H1 |',
        '|---|---:|---:|---:|']
    lines.extend(f'|{role}|{receipt["comparisons"]["channel_words"]}|2/2exact|4/4exact|' for role, receipt in receipts.items())
    lines += ['', '| Hot condition | Reference maximum FS | Reference RMS FS |', '|---|---:|---:|']
    lines.extend(f'|{r["key"]}|{r["actual_vs_old_reference"]["max_abs_error"]:.12g}|{r["actual_vs_old_reference"]["rmse"]:.12g}|'
                 for r in hot if r['role'] == 'h2-arm64')
    lines += ['', 'Complete raw startup, automation and release samples were scored. Initial',
        'public host-cache parameter words and requested event words match exactly.',
        'Event metadata reports requested values; the frozen host checks event',
        'readback with1e−5tolerance and exact event readback is not claimed.', '',
        'This is reused actual regression evidence, not fresh validation or complete',
        'plugin identity. No source/build/plan/threshold changes, reference rerenders,',
        'output overwrites, Git actions, product promotion or device changes occurred.', '']
    with (out / 'REPORT.md').open('x') as stream:
        stream.write('\n'.join(lines))
    pins = dict(frozen['files'])
    for receipt in receipts.values():
        pins |= receipt['files']
    d.old.verify_files(pins)
    text_files = [p for p in sorted(out.rglob('*')) if p.is_file() and p.suffix.lower() in ['.py', '.json', '.md', '.log', '.csv', '.txt']]
    audio_files = list(sorted((out / 'renders').rglob('*.wav')))
    assert len(audio_files) == 12
    d.dump(out / 'CHECKPOINT-MANIFEST.json', {'status': 'CLOSED_REUSED_ACTUAL_AUTOMATION_ALL_GATES_PASS_HOT_ERRORS_UNCHANGED',
        'freeze_sha256': d.sha(out / 'FROZEN-BEFORE.json'), 'results_sha256': d.sha(out / 'RESULTS.json'),
        'frozen_dependency_files_verified': len(frozen['files']),
        'actual_files_logs_verified': sum(len(r['files']) for r in receipts.values()),
        'unique_posthash_paths_verified': len(pins), 'all_pins_unchanged': True,
        'actual_outputs': 12, 'new_reference_inputs_or_conditions': 0,
        'all12_actual_exact_known_H2_native': True, 'quiet4_arch_outputs_exact_reference': True,
        'hot8_arch_outputs_exact_H1_actual': True, 'unresolved_hot_reference_failures': 8,
        'selective_source_text_files_count': len(text_files),
        'selective_source_text_bytes': sum(p.stat().st_size for p in text_files),
        'selective_source_text_files': {str(p.relative_to(out)): {'sha256': d.sha(p), 'bytes': p.stat().st_size} for p in text_files},
        'retained_audio_files': {str(p.relative_to(out)): {'sha256': d.sha(p), 'bytes': p.stat().st_size} for p in audio_files},
        'not_fresh_validation_not_whole_identity': True})
    print('Automationcloseout:', d.sha(out / 'CHECKPOINT-MANIFEST.json'))
    print('Source/text:', len(text_files), 'files;', sum(p.stat().st_size for p in text_files), 'bytes')
    print('All12exactnative;quiet4exactreference;hot8unchangedandstillfailreference1e-6.')


if __name__ == '__main__':
    main()
