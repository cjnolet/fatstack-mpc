#!/usr/bin/env python3
"""Post-hoc metadata summary only: no numerical package, WAV or DSP load."""
from pathlib import Path
import hashlib
import json
OUT = Path(__file__).resolve().parent


def read(name): return json.loads((OUT / name).read_text())
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def fmt(value): return format(value, '.12g')
def write(name, value):
    with (OUT / name).open('x') as stream:
        if isinstance(value, str): stream.write(value)
        else: json.dump(value, stream, indent=2, allow_nan=False); stream.write('\n')


def main():
    raw = read('RAW-RESULTS.json'); response = read('TARGET-RESPONSE.json'); outputs = read('OUTPUTS-FROZEN.json')
    assert sha(OUT / 'RAW-RESULTS.json') == 'b5501c1da1f685054832daddc8a62f6de04d4e8a72461058cc7e9a12a4a494bd'
    assert raw['output_lock_sha256'] == sha(OUT / 'OUTPUTS-FROZEN.json')
    assert raw['target_response_sha256'] == sha(OUT / 'TARGET-RESPONSE.json')
    assert len(raw['rows']) == outputs['outputs'] == len(outputs['files']) == 930
    assert outputs['raw_stereo_words'] == 1310264056
    assert not raw['prospective_known_data_partial_acceptance']
    suites = []
    for suite in ['benchmark822', 'color24', 'color_eq84']:
        rows = [r for r in raw['rows'] if r['suite'] == suite]
        suites.append(dict(suite=suite, records=len(rows), mean_RMS=raw['means'][suite],
            before_peak_passes=sum(r['before']['all']['peak_pass'] for r in rows),
            after_peak_passes=sum(r['after']['all']['peak_pass'] for r in rows),
            lost_peak_passes=sum(r['old_peak_pass_lost'] for r in rows),
            new_peak_passes=sum(not r['before']['all']['peak_pass'] and r['after']['all']['peak_pass'] for r in rows)))
    targets = [r for r in raw['rows'] if r['key'] in raw['target_keys']]; assert len(targets) == 4
    losses = [r for r in raw['rows'] if r['old_peak_pass_lost']]
    signed = {name: max(response['rows'], key=lambda r: abs(r[name])) for name in
              ['before_gain_error_db', 'after_gain_error_db', 'before_phase_error_degrees', 'after_phase_error_degrees']}
    summary = dict(status='REJECTED_ALL_NINE_CORE_GATES', gates=raw['gates'], means=raw['means'], suites=suites,
        counts=dict(records=930, raw_stereo_words=1310264056, failed_gates=sum(not v for v in raw['gates'].values()),
            per_record_guard_failures=sum(not r['passes_per_record_guard'] for r in raw['rows']),
            strict_peak_regressions=len(raw['strict_max_regressions']), strict_RMS_regressions=len(raw['strict_RMS_regressions']),
            old_peak_passes_lost=len(losses),
            full_cohort_allowance_failures=sum(not g['within_fixed_1e_minus9_FS_allowance'] for g in raw['cohorts']),
            full_cohorts=len(raw['cohorts']), individual_field_allowance_failures=sum(not g['within_fixed_1e_minus9_FS_allowance'] for g in raw['individual_field_groups']),
            individual_field_groups=len(raw['individual_field_groups'])),
        target_complete_metrics=[dict(key=r['key'], before=r['before']['all'], after=r['after']['all']) for r in targets],
        target_response_summary=response['summary'], signed_maximum_error_rows=signed,
        lost_peak_passes=[dict(key=r['key'], before=r['before']['all'], after=r['after']['all']) for r in losses],
        all930_raw_outputs_and_all_failures_retained=True,
        DC_ratio_motivation_did_not_establish_signed_finite_frequency_correction=True,
        observed_candidate_low_frequency_error_moved_wrong_direction=True,
        fresh72_holdouts_sealed_unrendered=not (OUT.parent / 'fresh-validation/renders').exists(),
        no_actual_candidate_VST_or_MPC_build_or_promotion=True, no_model_or_gate_rescue=True,
        source_files={name: sha(OUT / name) for name in ['RAW-RESULTS.json', 'OUTPUTS-FROZEN.json',
            'TARGET-RESPONSE.json', 'BASELINE-ADOPTION.json', 'CANDIDATE-LOCK.json', 'FROZEN-BEFORE.json', 'ROOT-GO.json']},
        summary_source_sha256=sha(__file__), post_hoc_metadata_only_no_new_audio_or_fit=True)
    write('SUMMARY.json', summary)
    lines = ['# Current-corrector whole-model trial: rejected', '',
        'The one fixed current209 current-correcting candidate failed all nine prospective core gates across '
        '930 complete recordings (1,310,264,056 raw stereo words). It increases the unweighted mean '
        'complete-record RMS error, loses four previous peak-accuracy passes and worsens all four '
        'declared low-Color targets. It is rejected without a source or gate rescue.', '',
        'All recordings retain their original stereo positions, levels, prefixes, transitions and tails. '
        'There is no alignment, latency compensation, shift, padding, trimming, fitted gain or waveform correction. '
        'All 930 native candidate outputs, raw/per-channel/window scores and failed gates remain retained.', '',
        '## Gate results', '', '| Gate | Result |', '| --- | --- |']
    lines += [f"| `{name}` | {'PASS' if passed else 'FAIL'} |" for name, passed in raw['gates'].items()]
    lines += ['', 'There are 313 per-record guard failures, 400 strict peak-error regressions and 461 strict '
        'complete-RMS regressions. Twenty of 38 full cohorts and 19 of 26 individual-field groups fail the '
        'fixed prospective 1e-9 FS mean allowance. Strict regressions remain failures/diagnostics even '
        'when smaller than an allowance; no old result was reclassified.', '',
        '## Complete-record accuracy', '',
        '| Suite | Records | Old peak passes | Candidate passes | Lost | New | Old mean RMS FS | Candidate mean RMS FS |',
        '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for s in suites:
        m = s['mean_RMS']; lines.append(f"| {s['suite']} | {s['records']} | {s['before_peak_passes']} | {s['after_peak_passes']} | {s['lost_peak_passes']} | {s['new_peak_passes']} | {fmt(m['before_mean_RMS_FS'])} | {fmt(m['after_mean_RMS_FS'])} |")
    overall = raw['means']['all930']
    lines += ['', f"Overall mean complete RMS: {fmt(overall['before_mean_RMS_FS'])} → {fmt(overall['after_mean_RMS_FS'])} FS. "
        'The EQ84 suite mean improves, but that aggregate does not override the four low-Color targets, '
        'the lost passes or the other failed guards.', '', 'Lost passes:', '']
    lines += [f"- `{r['key']}`: peak {fmt(r['before']['all']['peak_FS'])} → {fmt(r['after']['all']['peak_FS'])} FS." for r in losses]
    lines += ['', '## Four mandatory low-Color targets', '',
        '| 96 kHz immediate target | Old complete RMS FS | Candidate complete RMS FS |',
        '| --- | ---: | ---: |']
    lines += [f"| {' / '.join(r['key'].split('/')[-2:])} | {fmt(r['before']['all']['rms_FS'])} | {fmt(r['after']['all']['rms_FS'])} |" for r in targets]
    lines += ['', 'All four complete RMS values worsen. Across the original 1,536 bin/period/channel '
        'response rows, maximum absolute magnitude error grows 0.257982399255 → 0.540581405586 dB; '
        'maximum absolute circular phase error grows 1.51612025222 → 3.17994700787 degrees.', '',
        'The signed direction matters: at Color25%, 96 kHz immediate/full, second settled period, left '
        'channel, 20.5 Hz, the old Color/C0 response is already **+0.257982399255 dB above the reference**. '
        'The candidate moves farther above it, to **+0.540581405586 dB**. At 95.5 Hz, signed phase '
        'error moves from −1.51612025222 to −3.17994700787 degrees.', '',
        'The earlier motivation used an extrapolated coefficient DC ratio as evidence of possible '
        'startup-history behavior without establishing the signed finite-frequency correction needed. '
        'It did not justify a correct-direction claim: the actual candidate tilt is in the wrong '
        'direction. No opposite tilt, fitted endpoint or normalization change is selected from this failure.', '',
        '## Disposition', '',
        'The prior scalar replay passed exact legacy equivalence and its eleven-history coefficient '
        'safety checks. Those facts did not establish sonic improvement, and this full native audio '
        'trial now rejects the proposed whole-model composition. The original V12 exact C1 failures '
        'and all earlier V6/V8/V15/V16 failed studies remain unchanged.', '',
        'The 72 fresh holdouts remain sealed and unrendered. The candidate is only an owned native '
        'research library; no actual candidate VST3 or MPC plugin build, installation, restart or '
        'promotion follows. Existing production/device state remains unchanged. The next source-only '
        'work measures Color transition motion directly rather than fitting another held endpoint.', '']
    write('REPORT.md', '\n'.join(lines))
    write('REPORT-RECEIPT.json', dict(status='COMPLETE_REJECTED_CORE930_REPORT',
        files={str(OUT / name): sha(OUT / name) for name in ['summarize_result.py', 'SUMMARY.json', 'REPORT.md']},
        source_files=summary['source_files'], all_raw_outputs_and_failures_retained=True,
        fresh_holdouts_remain_sealed=True, no_promotion_or_new_graph=True))
    print('Rejected all nine core gates; signed wrong-direction error and all failures reported.')


if __name__ == '__main__': main()
