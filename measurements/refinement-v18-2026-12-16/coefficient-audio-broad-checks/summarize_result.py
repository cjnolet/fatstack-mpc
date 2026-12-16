#!/usr/bin/env python3
"""Root-gated metadata-only summary; no numerical package, WAV or DSP load."""
from pathlib import Path
import hashlib,json
OUT=Path(__file__).resolve().parent

def read(name):return json.loads((OUT/name).read_text())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(name,value):
    with (OUT/name).open('x')as stream:
        if isinstance(value,str):stream.write(value)
        else:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def fmt(value):return format(value,'.12g')

def main():
    go=read('ROOT-GO.json');assert 'summarize'in go['stages']
    frozen=sha(OUT/'FROZEN-BEFORE.json');assert go['frozen_before_sha256']==frozen
    raw=read('RAW-RESULTS.json');response=read('TARGET-RESPONSE.json');outputs=read('OUTPUTS-FROZEN.json')
    assert raw['source_freeze_sha256']==outputs['source_freeze_sha256']==frozen
    assert raw['output_lock_sha256']==sha(OUT/'OUTPUTS-FROZEN.json')
    assert raw['target_response_sha256']==sha(OUT/'TARGET-RESPONSE.json')
    assert outputs['candidate_lock_sha256']==sha(OUT/'CANDIDATE-LOCK.json')
    assert outputs['baseline_adoption_sha256']==sha(OUT/'BASELINE-ADOPTION.json')
    assert len(raw['rows'])==outputs['outputs']==len(outputs['files'])==930
    assert outputs['raw_stereo_words']==1310264056 and len(response['rows'])==1536
    assert len(raw['gates'])==9
    assert raw['prospective_known_data_partial_acceptance']==all(raw['gates'].values())
    targets=[r for r in raw['rows']if r['key']in raw['target_keys']];assert len(targets)==4
    suites=[]
    for name,count in [('benchmark822',822),('color24',24),('color_eq84',84)]:
        rows=[r for r in raw['rows']if r['suite']==name];assert len(rows)==count
        suites.append(dict(suite=name,records=count,mean_RMS=raw['means'][name],before_peak_passes=sum(r['before']['all']['peak_pass']for r in rows),after_peak_passes=sum(r['after']['all']['peak_pass']for r in rows),lost_peak_passes=sum(r['old_peak_pass_lost']for r in rows),new_peak_passes=sum(not r['before']['all']['peak_pass']and r['after']['all']['peak_pass']for r in rows)))
    signed={name:max(response['rows'],key=lambda r:abs(r[name]))for name in ['before_gain_error_db','after_gain_error_db','before_phase_error_degrees','after_phase_error_degrees']}
    passed=raw['prospective_known_data_partial_acceptance']
    summary=dict(status='KNOWN_DATA_PARTIAL_ACCEPTANCE'if passed else'REJECTED_CORE_GATES',gates=raw['gates'],means=raw['means'],suites=suites,counts=dict(records=930,raw_stereo_words=1310264056,failed_gates=sum(not x for x in raw['gates'].values()),per_record_guard_failures=sum(not r['passes_per_record_guard']for r in raw['rows']),strict_peak_regressions=len(raw['strict_max_regressions']),strict_RMS_regressions=len(raw['strict_RMS_regressions']),old_peak_passes_lost=sum(r['old_peak_pass_lost']for r in raw['rows']),full_cohort_allowance_failures=sum(not r['within_fixed_1e_minus9_FS_allowance']for r in raw['cohorts']),full_cohorts=len(raw['cohorts']),individual_field_allowance_failures=sum(not r['within_fixed_1e_minus9_FS_allowance']for r in raw['individual_field_groups']),individual_field_groups=len(raw['individual_field_groups'])),target_complete_metrics=[dict(key=r['key'],before=r['before']['all'],after=r['after']['all'])for r in targets],target_response_summary=response['summary'],signed_maximum_error_rows=signed,lost_peak_passes=[dict(key=r['key'],before=r['before']['all'],after=r['after']['all'])for r in raw['rows']if r['old_peak_pass_lost']],strict_peak_regression_keys=raw['strict_max_regressions'],strict_RMS_regression_keys=raw['strict_RMS_regressions'],all930_raw_outputs_all1536_response_rows_and_all_failures_retained=True,all_V15_V16_and_earlier_failed_results_unchanged=True,fresh72_offgrid32_C067_unread_external=True,promotion_authorized=False,sonic_identity_established=False,no_source_gate_data_or_variant_rescue=True,post_hoc_metadata_only_no_new_audio_or_fit=True,source_files={n:sha(OUT/n)for n in ['RAW-RESULTS.json','OUTPUTS-FROZEN.json','TARGET-RESPONSE.json','BASELINE-ADOPTION.json','CANDIDATE-LOCK.json','FROZEN-BEFORE.json','ROOT-GO.json']},summary_source_sha256=sha(__file__))
    write('SUMMARY.json',summary)
    lines=['# Coefficient/audio composition: '+('known-data partial acceptance'if passed else'rejected'),'', 'All 930 complete stereo records retain original levels, positions, startup, events, idle and tails. No alignment, fitted gain/delay, trim, normalization or waveform correction was used. All strict regressions and failed guards remain reported.','', '| Gate | Result |','| --- | --- |']
    lines += [f"| `{name}` | {'PASS'if result else'FAIL'} |"for name,result in raw['gates'].items()]
    lines += ['', '| Suite | Records | Before mean RMS FS | After mean RMS FS | Lost peak passes |','| --- | ---: | ---: | ---: | ---: |']
    lines += [f"| {r['suite']} | {r['records']} | {fmt(r['mean_RMS']['before_mean_RMS_FS'])} | {fmt(r['mean_RMS']['after_mean_RMS_FS'])} | {r['lost_peak_passes']} |"for r in suites]
    lines += ['', '| Mandatory low-Color target | Before complete RMS FS | After complete RMS FS |','| --- | ---: | ---: |']
    lines += [f"| `{r['key']}` | {fmt(r['before']['all']['rms_FS'])} | {fmt(r['after']['all']['rms_FS'])} |"for r in targets]
    lines += ['', 'Signed magnitude and circular phase extrema retain their full original row coordinates in SUMMARY.json. All 1536 response rows remain in TARGET-RESPONSE.json; no failed bin is omitted.','']
    lines += [f"- `{name}`: {fmt(row[name])} at {fmt(row['frequency_hz'])} Hz; `{row['key']}`, period {row['period']}, channel {row['channel']}."for name,row in signed.items()]
    lines += ['', 'These are known-data results only. Earlier V15/V16 failures remain unchanged. Separate local8, fresh actual artifact, heldout reference, causal-onset validation and Root review remain required before promotion. No sonic identity, installation or promotion is established. Fresh72/offgrid32/C.067 were not accessed by this harness.','']
    write('REPORT.md','\n'.join(lines))
    write('REPORT-RECEIPT.json',dict(status='METADATA_SUMMARY_COMPLETE_NO_NEW_AUDIO_OR_FIT',files={str(OUT/n):sha(OUT/n)for n in ['summarize_result.py','SUMMARY.json','REPORT.md']},source_files=summary['source_files'],all_outputs_and_failures_retained=True,no_promotion_or_sonic_identity_claim=True))
if __name__=='__main__':main()
