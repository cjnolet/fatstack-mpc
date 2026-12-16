#!/usr/bin/env python3
"""Post-hoc report of the already frozen trial; no WAV, fit or DSP execution."""
import hashlib
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent


def read(name): return json.loads((OUT / name).read_text())
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def number(value): return format(value, '.12g')


def write(name, value):
    with (OUT / name).open('x') as stream:
        if isinstance(value, str): stream.write(value)
        else: json.dump(value, stream, indent=2, allow_nan=False); stream.write('\n')


def main():
    raw = read('RAW-RESULTS.json'); outputs = read('OUTPUTS-FROZEN.json')
    response = read('TARGET-RESPONSE.json'); baseline = read('BASELINE-PARITY.json')
    assert raw['output_lock_sha256'] == sha(OUT / 'OUTPUTS-FROZEN.json')
    assert raw['target_response_sha256'] == sha(OUT / 'TARGET-RESPONSE.json')
    assert outputs['outputs'] == len(outputs['files']) == len(raw['rows']) == 930
    assert outputs['raw_stereo_words'] == 1310264056
    assert baseline['all930_byte_exact_by_reused_prior_proof']
    assert not raw['all_known_data_gates_pass']
    suites = []
    for suite in ['benchmark822', 'color24', 'color_eq84']:
        selected = [r for r in raw['rows'] if r['suite'] == suite]
        suites.append(dict(suite=suite, records=len(selected),
            before_peak_passes=sum(r['before']['all']['peak_pass'] for r in selected),
            after_peak_passes=sum(r['after']['all']['peak_pass'] for r in selected),
            lost_peak_passes=sum(r['old_peak_pass_lost'] for r in selected),
            new_peak_passes=sum(not r['before']['all']['peak_pass'] and r['after']['all']['peak_pass'] for r in selected),
            mean_RMS=raw['means'][suite]))
    lost = [r for r in raw['rows'] if r['old_peak_pass_lost']]
    gained = [r for r in raw['rows'] if not r['before']['all']['peak_pass'] and r['after']['all']['peak_pass']]
    counts = dict(records=930, raw_stereo_words=1310264056,
        gate_passes=sum(raw['gates'].values()), gates=len(raw['gates']),
        per_record_guard_failures=sum(not r['passes_per_record_guard'] for r in raw['rows']),
        full_cohort_RMS_failures=sum(not r['nonincrease'] for r in raw['cohorts']), full_cohorts=len(raw['cohorts']),
        individual_field_RMS_failures=sum(not r['nonincrease'] for r in raw['individual_field_groups']),
        individual_field_groups=len(raw['individual_field_groups']),
        strict_complete_RMS_regressions=len(raw['strict_RMS_regressions']),
        strict_complete_peak_regressions=len(raw['strict_max_regressions']),
        before_peak_passes=sum(r['before']['all']['peak_pass'] for r in raw['rows']),
        after_peak_passes=sum(r['after']['all']['peak_pass'] for r in raw['rows']),
        lost_peak_passes=len(lost), new_peak_passes=len(gained),
        before_whole_record_byte_exact=sum(r['before']['all']['bitwise_exact'] for r in raw['rows']),
        after_whole_record_byte_exact=sum(r['after']['all']['bitwise_exact'] for r in raw['rows']))
    value = dict(status='REJECTED_KNOWN_DATA_NO_PRODUCTION_CHANGE', counts=counts,
        gates=raw['gates'], suites=suites, means=raw['means'],
        target_complete_RMS=raw['target_complete_RMS'], target_response=response['summary'],
        lost_passes=lost, new_passes=gained,
        all_raw_outputs_retained=True, no_model_or_gate_retry=True,
        original_positions_no_alignment_padding_shift_latency_compensation=True,
        inherited_1860_reported_zero_latency_records_not_causal_onset_measurements=True,
        measured_causal_onset_and_fresh_actual_validation_not_supplied_by_this_trial=True,
        original_lookup_failure_and_explicit_source_amendment_preserved=True,
        no_private_precision_or_full_sonic_identity_conclusion=True,
        source_receipts={name: sha(OUT / name) for name in ['RAW-RESULTS.json', 'OUTPUTS-FROZEN.json',
            'TARGET-RESPONSE.json', 'BASELINE-PARITY.json', 'CANDIDATE-LOCK.json',
            'COMPILED-BEFORE-OUTPUT.json', 'FROZEN-BEFORE.json', 'SOURCE-PROVENANCE-AMENDMENT.json',
            'BASELINE-PREFLIGHT-FAILURE.json', 'ROOT-GO.json']},
        report_source_sha256=sha(__file__), post_hoc_metadata_summary_only=True)
    write('SUMMARY.json', value)
    lines = [
        '# Current209 Float Color fallback: rejected', '',
        'The one-line Float Color candidate failed 8 of 9 declared known-data gates. '
        'Its tiny phase-error improvement did not compensate for worse Color 12.5%, '
        'higher complete-record RMS error and a lost existing accuracy pass. '
        'No production source, version, plugin installation or device state changed.', '',
        'All 930 complete recordings (1,310,264,056 raw stereo words) were compared at '
        'their original sample positions, without alignment, latency compensation, fitted '
        'shift, padding, trimming, normalization or fitted gain. All 930 full candidate '
        'outputs and all failures are retained.', '',
        '## Declared gates', '', '| Gate | Result |', '| --- | --- |']
    lines += [f"| `{name}` | {'PASS' if passed else 'FAIL'} |" for name, passed in raw['gates'].items()]
    lines += ['', '203 records failed a per-record guard; 18/38 full cohorts and 16/26 '
        'individual field groups increased mean complete RMS. There were 374 strict '
        'complete-RMS regressions and 379 strict peak-error regressions. A record can '
        'regress by less than its 1e-6 FS allowance and still be listed as a strict regression.', '',
        '## Full recording accuracy', '',
        '| Suite | Records | Old ≤1e-6 peak passes | Candidate passes | Lost | New | Mean RMS before FS | Mean RMS after FS |',
        '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for s in suites:
        m = s['mean_RMS']; lines.append(f"| {s['suite']} | {s['records']} | {s['before_peak_passes']} | {s['after_peak_passes']} | {s['lost_peak_passes']} | {s['new_peak_passes']} | {number(m['before_mean_RMS_FS'])} | {number(m['after_mean_RMS_FS'])} |")
    overall = raw['means']['all930']
    lines += ['', f"Overall mean complete RMS: {number(overall['before_mean_RMS_FS'])} → {number(overall['after_mean_RMS_FS'])} FS. "
        'The net 131/930 pass count conceals one lost pass and one new near-threshold pass. '
        'No complete recording was byte-exact to the reference before or after.', '',
        'Lost pass: `color-eq/r48000-silent-first-low/C0125/full.wav`: '
        'peak error 6.93602487445e-7 → 1.31723936647e-6 FS; '
        'complete RMS 1.39769985087e-7 → 2.89263529996e-7 FS.', '',
        'New near-threshold pass: `main-r96000-delayed/grid_F0_C3_G1/probe.wav`: '
        'peak error 1.00582838058e-6 → 9.98377799988e-7 FS.', '',
        '## Four low-Color targets', '',
        '96 kHz, immediate startup, complete raw recordings:', '',
        '| Color / input | Before RMS FS | Candidate RMS FS | Strict improvement |',
        '| --- | ---: | ---: | --- |']
    for r in raw['target_complete_RMS']['each_record']:
        key = r['key'].split('/')[-2:]
        lines.append(f"| {' / '.join(key)} | {number(r['before_RMS_FS'])} | {number(r['after_RMS_FS'])} | {'PASS' if r['strictly_improves'] else 'FAIL'} |")
    target = raw['target_complete_RMS']
    lines += ['', f"Target mean complete RMS: {number(target['before_mean_RMS_FS'])} → {number(target['after_mean_RMS_FS'])} FS.", '',
        'The secondary Color/C0 comparison retained all 1,536 original bin/period/channel '
        'rows. Maximum absolute magnitude error worsened '
        f"{number(response['summary']['magnitude']['before_max_abs'])} → {number(response['summary']['magnitude']['after_max_abs'])} dB. "
        'Maximum absolute circular phase error slightly improved '
        f"{number(response['summary']['phase']['before_max_abs'])} → {number(response['summary']['phase']['after_max_abs'])} degrees.", '',
        '## Scope and provenance', '',
        'This rejects the fallback-only Float DFI change inside the current209 graph. '
        'It does not determine the reference plugin\'s private precision, coefficient/state '
        'realization or explain the startup discrepancy. The V12 stationary DFI family '
        'rejection, V13 floor rejection and V14 failed headroom/stationarity checks remain '
        'unchanged; no failed experiment has been reclassified.', '',
        'The baseline reused the explicitly pinned prior 846+84 exact native/actual-H2 '
        'proofs and freshly recomputed all full baseline/reference metrics. The initial '
        'bridge provenance lookup KeyError is preserved, with an independently pinned '
        'resolver-only executor amendment; DSP, data, metrics and gates were unchanged.', '',
        'All 1,860 inherited actual-file manifests disable latency compensation and '
        'report zero latency samples. Those values are not measured causal onset. '
        'Separate measured causal-onset/latency and fresh actual-plugin validation are '
        'not supplied by this native known-data trial; no lag is explained as intentional.', '',
        'The source delta, toolchain, licenses, original source freeze, compiled candidate, '
        'baseline proof, all full outputs, scores, target responses and Root authorizations '
        'are hashed in `SUMMARY.json` and their source receipts. No model or gate retry occurred.', '']
    write('REPORT.md', '\n'.join(lines))
    write('REPORT-RECEIPT.json', dict(files={str(OUT / name): sha(OUT / name)
        for name in ['summarize.py', 'SUMMARY.json', 'REPORT.md']}, source_receipts=value['source_receipts'],
        post_hoc_summary_only_no_new_audio_or_gates=True, no_promotion=True))
    print('Report complete: rejected; every original gate and raw output retained.')


if __name__ == '__main__': main()
