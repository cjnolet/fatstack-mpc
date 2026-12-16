#!/usr/bin/env python3
"""Root-gated known-data one-candidate test; no compiler or baseline rerender."""
from pathlib import Path
import argparse,sys
sys.dont_write_bytecode=True
import numpy as np
import prepare as p
import metadata_resolver as resolver
import shared_metrics as m
OUT=p.OUT

def check():
    f=p.read(OUT/'FROZEN-BEFORE.json');p.verify(f['files'])
    assert f['records']==930 and f['raw_stereo_words']==p.TOTAL_WORDS
    assert p.sha(OUT/'RECORDS.json')==p.EXPECTED['RECORDS.json']
    assert p.sha(OUT/'EXPECTED-INPUTS.json')==p.EXPECTED['EXPECTED-INPUTS.json']
    assert p.sha(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==p.RAW_SHA
    return f,p.read(OUT/'RECORDS.json')['records']
def go(stage):
    frozen,rows=check();a=p.read(OUT/'ROOT-GO.json')
    assert a['frozen_before_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and stage in a['stages']
    if stage=='candidate':
        assert a['baseline_adoption_sha256']==p.sha(OUT/'BASELINE-ADOPTION.json')
        assert a['candidate_lock_sha256']==p.sha(OUT/'CANDIDATE-LOCK.json')
    return frozen,rows,a
def failure(stage,error):
    path=OUT/(stage+'-FAILURE.json')
    if not path.exists():p.dump(path,dict(error=repr(error),all_partial_files_retained=True,no_retry_retune_or_variant=True))

def baseline_adoption():
    frozen,rows,a=go('adopt-baseline')
    p.verify(p.read(OUT/'DATA-PINS.json')['files'])
    old=p.read(p.V15/'BASELINE-PARITY.json')
    assert p.sha(p.V15/'BASELINE-PARITY.json')==p.EXPECTED['BASELINE-PARITY.json']
    assert old['accepted_native_sha256']==p.NATIVE_SHA and old['all930_byte_exact_by_reused_prior_proof']
    assert old['all_baseline_reference_full_raw_metrics_freshly_recomputed']
    assert old['all1860_original_file_records_report_zero_latency_and_disable_compensation']
    assert old['raw_stereo_words']==p.TOTAL_WORDS and len(old['records'])==930
    before={r['key']:r for r in old['records']};assert set(before)=={r['key'] for r in rows}
    expected=p.read(OUT/'EXPECTED-INPUTS.json')['files']
    for row in rows:
        value=before[row['key']]
        assert value['original_row_parameters_events_rate_block_file_identity_exact']
        assert value['before_reference']['all']['words']==row['frames']*2
        assert value['latency_metadata']==row['latency']==resolver.latency_metadata(row,expected)
    p.dump(OUT/'BASELINE-ADOPTION.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
        original_BASELINE_PARITY_file=str(p.V15/'BASELINE-PARITY.json'),original_BASELINE_PARITY_sha256=p.EXPECTED['BASELINE-PARITY.json'],
        records=930,raw_stereo_words=p.TOTAL_WORDS,all_relevant_original_file_hashes_verified=True,
        accepted_native_sha256=p.NATIVE_SHA,canonical_raw_sha256=p.RAW_SHA,
        all930_known_baseline_metrics_and_exact_proof_adopted_unchanged=True,
        no_baseline_library_load_render_decode_or_metric_recalculation=True,
        known_data_not_blind_validation=True))
    print('Adopted exact930known baseline metrics/proof; no baseline audio decoding or replay.',flush=True)

def adopted(rows):
    r=p.read(OUT/'BASELINE-ADOPTION.json')
    assert r['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json')
    assert r['original_BASELINE_PARITY_sha256']==p.EXPECTED['BASELINE-PARITY.json']
    assert r['all930_known_baseline_metrics_and_exact_proof_adopted_unchanged']
    assert r['all_relevant_original_file_hashes_verified'] and r['records']==930
    assert r['raw_stereo_words']==p.TOTAL_WORDS and r['accepted_native_sha256']==p.NATIVE_SHA
    assert r['canonical_raw_sha256']==p.RAW_SHA
    assert p.sha(p.V15/'BASELINE-PARITY.json')==r['original_BASELINE_PARITY_sha256']
    old=p.read(p.V15/'BASELINE-PARITY.json');before={r['key']:r['before_reference'] for r in old['records']}
    assert len(before)==930 and set(before)=={r['key'] for r in rows};return before

def candidate_lock():
    binding=p.candidate_binding();candidate_sha=binding['source_sha256']
    lock=p.read(OUT/'CANDIDATE-LOCK.json')
    assert lock['canonical_base_sha256']==p.RAW_SHA and lock['candidate_count']==1
    assert lock['candidate_binding_sha256']==p.sha(OUT/'CANDIDATE-BINDING.json')
    assert lock['source_sha256']==binding['source_sha256'] and lock['source_freeze_sha256']==binding['source_freeze_sha256']
    assert lock['source_diff_sha256']==binding['source_diff_sha256']
    assert lock['rationale'] and lock['source_frozen_before_build']
    for kind in ('source','library','source_freeze','build_receipt','source_diff'):
        assert p.sha(lock[kind+'_file'])==lock[kind+'_sha256']
    assert lock['source_file']==str(p.TRIAL/'composition/model.cpp') and lock['source_sha256']==candidate_sha
    assert lock['library_file']==str(p.TRIAL/'composition/render.dylib')
    assert lock['source_freeze_file']==str(p.TRIAL/'SOURCE-FROZEN.json')
    assert lock['build_receipt_file']==str(p.TRIAL/'COMPILE-composition.json')
    source=p.read(lock['source_freeze_file']);p.verify(source['files'])
    assert source['files'][lock['source_file']]==candidate_sha
    commands_file=p.TRIAL/'BUILD-COMMANDS.json'
    assert source['files'][str(commands_file)]==p.sha(commands_file)
    build=p.read(lock['build_receipt_file'])
    assert build['source_freeze_sha256']==lock['source_freeze_sha256']
    assert build['source_file']==lock['source_file'] and build['library_file']==lock['library_file']
    assert build['source_sha256']==candidate_sha and build['bridge_sha256']==p.BRIDGE_SHA
    assert build['source_diff_sha256']==lock['source_diff_sha256']
    assert build['library_sha256']==lock['library_sha256'] and build['returncode']==0
    assert build['compiled_before_any_load_or_render'] is True
    command=build['command']
    assert command==p.read(commands_file)['commands']['composition']
    assert command[0]==str(p.COMPILER)
    assert command[-3:]==[str(p.TRIAL/'composition/bridge.cpp'),'-o',lock['library_file']]
    assert all(flag in command for flag in ('-fno-fast-math','-ffp-contract=off','-fno-associative-math','-nostdinc++','-isysroot'))
    assert str(p.SDK) in command and not any(flag in command for flag in ('-ffast-math','-Ofast'))
    return lock

def candidate():
    frozen,rows,a=go('candidate');before=adopted(rows);lock=candidate_lock()
    p.verify(p.read(OUT/'DATA-PINS.json')['files'])
    assert not (OUT/'renders').exists() and not (OUT/'RAW-RESULTS.json').exists()
    library,function=m.api(lock['library_file']);results=[];files={};outputs={}
    try:
      for number,row in enumerate(rows):
        x=m.load(row['input'],row);reference=m.load(row['reference'],row)
        y=m.render(function,row,x);path=OUT/'renders/candidate'/row['key'];m.save(path,row,y)
        files[str(path)]=p.sha(path);outputs[row['key']]=str(path)
        after=m.score(y,reference,row);old=before[row['key']]
        peak=after['all']['peak_FS']-old['all']['peak_FS'];rms=after['all']['rms_FS']-old['all']['rms_FS']
        item={key:row[key] for key in ('key','job','case','suite','kind','family','rate','history','block','scalar','prefix')}
        lost=old['all']['peak_pass'] and not after['all']['peak_pass']
        item.update(before=old,after=after,max_delta_FS=peak,RMS_delta_FS=rms,strict_max_regression=peak>0,
            strict_RMS_regression=rms>0,old_peak_pass_lost=lost,
            passes_per_record_guard=peak<=1e-6 and rms<=1e-6 and not lost,
            output=str(path),sha256=files[str(path)],raw_audio_sha256=m.rawsha(y),
            initial=row['initial'],events=row['events'],latency_metadata=row['latency'],
            original_positions_no_shift_padding_alignment_latencycompensation=True)
        for key in ('probe','color','level'):
            if key in row:item[key]=row[key]
        results.append(item)
        if (number+1)%25==0:print('candidate',number+1,'/930',flush=True)
      p.dump(OUT/'OUTPUTS-FROZEN.json',dict(files=files,outputs=930,raw_stereo_words=p.TOTAL_WORDS,
          source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),candidate_lock_sha256=p.sha(OUT/'CANDIDATE-LOCK.json'),
          baseline_adoption_sha256=p.sha(OUT/'BASELINE-ADOPTION.json'),full_raw_unmodified_plans_no_new_reference=True))
      spectra=m.response(rows,outputs);p.dump(OUT/'TARGET-RESPONSE.json',spectra)
      means,cohorts,individual=m.aggregates(results)
      for group in [*means.values(),*cohorts,*individual]:
        group['strict_mean_RMS_regression']=group['after_mean_RMS_FS']>group['before_mean_RMS_FS']
        group['mean_RMS_delta_FS']=group['after_mean_RMS_FS']-group['before_mean_RMS_FS']
        group['within_fixed_1e_minus9_FS_allowance']=group['after_mean_RMS_FS']<=group['before_mean_RMS_FS']+p.MEAN_ALLOWANCE
      target=[r for r in results if r['key'] in resolver.target_keys(rows)];assert len(target)==4
      gates=dict(all930_per_record_peak_RMS_increases_at_most_1e_minus6=all(r['passes_per_record_guard'] for r in results),
          no_old_peak_pass_loss=not any(r['old_peak_pass_lost'] for r in results),
          overall_mean_RMS_strictly_improves=means['all930']['after_mean_RMS_FS']<means['all930']['before_mean_RMS_FS'],
          every_suite_mean_within_fixed_1e_minus9_FS_allowance=all(means[s]['within_fixed_1e_minus9_FS_allowance'] for s in p.COUNTS),
          every_full_cohort_mean_within_fixed_1e_minus9_FS_allowance=all(r['within_fixed_1e_minus9_FS_allowance'] for r in cohorts),
          every_individual_field_mean_within_fixed_1e_minus9_FS_allowance=all(r['within_fixed_1e_minus9_FS_allowance'] for r in individual),
          each_four_target_complete_RMS_strictly_improves=all(r['after']['all']['rms_FS']<r['before']['all']['rms_FS'] for r in target),
          target_max_abs_gain_error_strictly_improves=spectra['summary']['magnitude']['strictly_improves'],
          target_max_abs_circular_phase_error_strictly_improves=spectra['summary']['phase']['strictly_improves'])
      check();adopted(rows);candidate_lock()
      p.dump(OUT/'RAW-RESULTS.json',dict(gates=gates,prospective_known_data_partial_acceptance=all(gates.values()),
          fixed_absolute_group_mean_RMS_allowance_FS=p.MEAN_ALLOWANCE,means=means,cohorts=cohorts,individual_field_groups=individual,
          rows=results,target_keys=resolver.target_keys(rows),all1536_response_rows_retained=True,
          strict_max_regressions=[r['key'] for r in results if r['strict_max_regression']],
          strict_RMS_regressions=[r['key'] for r in results if r['strict_RMS_regression']],
          source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),output_lock_sha256=p.sha(OUT/'OUTPUTS-FROZEN.json'),
          target_response_sha256=p.sha(OUT/'TARGET-RESPONSE.json'),old_V15_failed_gates_and_results_unchanged=True,
          candidate_count=1,new_reference_recordings=0,known_data_not_fresh_validation=True,
          unchanged_known_V16_local8_companion_still_required_before_promotion=True,
          fresh_actual_artifact_heldout_reference_and_latency_still_required=True,
          promotion_authorized=False,sonic_identity_established=False))
      print('Prospective known-data partial acceptance:',all(gates.values()),gates,flush=True)
    except Exception as error:
        path=OUT/'CANDIDATE-FAILURE.json'
        if not path.exists():
            p.dump(path,dict(error=repr(error),completed_record_scores=results,completed_output_files=files,
                current_record=row['key'] if 'row' in locals() else None,
                all_partial_outputs_scores_and_strict_regressions_retained=True,no_retry_retune_or_variant=True))
        raise

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('verify','adopt-baseline','candidate'));args=parser.parse_args()
    if args.stage=='verify':
        f,rows,a=go('verify');p.verify(p.read(OUT/'DATA-PINS.json')['files']);print('Exact source/data pins verified; no WAV decode or DSP load.')
    elif args.stage=='adopt-baseline':baseline_adoption()
    else:candidate()
