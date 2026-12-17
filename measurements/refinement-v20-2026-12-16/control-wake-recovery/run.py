#!/usr/bin/env python3
"""Root-gated bookkeeping930 parity, H2 prefix lock, then ONE H2 full930 trial."""
from pathlib import Path
import argparse,sys
sys.dont_write_bytecode=True
import prepare as p
OUT=p.OUT

def check():
 source=p.check_source_freeze();f=p.read(OUT/'FROZEN-BEFORE.json')
 assert f['source_freeze_sha256']==p.sha(OUT/'SOURCE-FROZEN.json')
 assert f['data_pins_sha256']==p.sha(p.data('DATA-PINS.json')) and f['protocol_sha256']==p.sha(OUT/'PROTOCOL.json')
 assert f['records']==930 and f['raw_stereo_words']==p.TOTAL_WORDS
 for name in ('RECORDS.json','EXPECTED-INPUTS.json','COHORTS.json'):assert p.sha(p.data(name))==p.EXPECTED[name]
 rows=p.read(p.data('RECORDS.json'))['records'];assert len(rows)==930 and sum(r['frames']*2 for r in rows)==p.TOTAL_WORDS
 assert len({r['key'] for r in rows})==930 and len([r for r in rows if r['key']==p.PICTURED])==1
 assert {suite:sum(r['suite']==suite for r in rows) for suite in p.COUNTS}==p.COUNTS
 return f,rows

def go(stage):
 f,rows=check();a=p.read(OUT/('ROOT-GO-'+stage+'.json'))
 assert a['stage']==stage and a['authorized']is True
 assert a['source_freeze_sha256']==p.sha(OUT/'SOURCE-FROZEN.json')
 assert a['frozen_before_sha256']==p.sha(OUT/'FROZEN-BEFORE.json')
 if stage not in('verify','adopt-baseline'):
  assert a['baseline_adoption_sha256']==p.sha(OUT/'BASELINE-ADOPTION.json')
  adopted(rows);proof=p.read(OUT/'REFACTOR-PROOF-ADOPTION.json')
  assert proof['all930_old_refactor_words_exact']is True
  assert proof['old_refactor_proof_sha256']==p.references()['refactor_proof']['sha256']
  assert p.sha(p.references()['refactor_proof']['path'])==proof['old_refactor_proof_sha256']
  assert proof['source_freeze_sha256']==p.sha(OUT/'SOURCE-FROZEN.json')
 if stage in('bookkeeping-parity','prefix-predictions','candidate930','prefix-assess'):
  assert a['bookkeeping_compile_receipt_sha256']==p.sha(OUT/'COMPILE-bookkeeping.json')
 if stage in('prefix-predictions','candidate930','prefix-assess'):
  assert a['bookkeeping_parity_sha256']==p.sha(OUT/'BOOKKEEPING-PARITY.json')
  parity=p.read(OUT/'BOOKKEEPING-PARITY.json')
  assert parity['all930_full_words_exact_accepted_cache']is True and parity['records']==930
  assert parity['source_freeze_sha256']==p.sha(OUT/'SOURCE-FROZEN.json')and parity['raw_stereo_words']==p.TOTAL_WORDS
  assert len(parity['rows'])==930 and all(r['full_words_exact_accepted_cache']for r in parity['rows'])
  assert sum(r['words']for r in parity['rows'])==p.TOTAL_WORDS
  assert {r['key']for r in parity['rows']}=={r['key']for r in rows}
  assert parity['compiled_receipt_sha256']==p.sha(OUT/'COMPILE-bookkeeping.json')
  assert parity['baseline_adoption_sha256']==p.sha(OUT/'BASELINE-ADOPTION.json')
  assert parity['output_lock_sha256']==p.sha(OUT/'BOOKKEEPING-OUTPUTS.json')
  p.verify(p.read(OUT/'BOOKKEEPING-OUTPUTS.json')['files']);model_lock('bookkeeping')
  assert a['candidate_compile_receipt_sha256']==p.sha(OUT/'COMPILE-control-wake-recovery.json')
 if stage in('candidate930','prefix-assess'):
  assert a['prefix_predictions_frozen_sha256']==p.sha(OUT/'PREFIX-PREDICTIONS-FROZEN.json')
  lock=p.read(OUT/'PREFIX-PREDICTIONS-FROZEN.json');p.verify(lock['files'])
  assert lock['outputs']==32 and lock['all32_predicted_before_any_new_prefix_reference']is True
  assert lock['source_freeze_sha256']==p.sha(OUT/'SOURCE-FROZEN.json')
  assert lock['candidate_compile_receipt_sha256']==p.sha(OUT/'COMPILE-control-wake-recovery.json')
 return f,rows,a

def model_lock(key):
 assert key in p.MODEL_KEYS
 r=p.read(OUT/('COMPILE-'+key+'.json'));f=p.read(OUT/'SOURCE-FROZEN.json')
 model=OUT/key/'model.cpp';bridge=OUT/key/'bridge.cpp';library=OUT/key/'render.dylib'
 assert r['source_freeze_sha256']==p.sha(OUT/'SOURCE-FROZEN.json') and r['model_key']==key
 assert r['source_file']==str(model) and r['source_sha256']==p.sha(model)==f['files'][str(model)]
 assert r['bridge_file']==str(bridge) and r['bridge_sha256']==p.sha(bridge)==p.BRIDGE_SHA
 assert r['library_file']==str(library) and r['library_sha256']==p.sha(library)
 assert r['command']==p.read(OUT/'BUILD-COMMANDS.json')['commands'][key]
 assert r['build_commands_sha256']==p.sha(OUT/'BUILD-COMMANDS.json')
 assert r['returncode']==0 and r['compiled_before_any_load_or_render'] is True
 assert p.sha(r['log_file'])==r['log_sha256']
 assert r['all_source_runtime_toolchain_pins_unchanged'] is True
 return r

def adopt_baseline():
 f,rows,a=go('adopt-baseline')
 p.verify(p.read(p.data('DATA-PINS.json'))['files'])
 assert p.sha(p.V15/'BASELINE-PARITY.json')==p.EXPECTED['BASELINE-PARITY.json']
 old=p.read(p.V15/'BASELINE-PARITY.json')
 assert old['accepted_native_sha256']==p.NATIVE_SHA and old['all930_byte_exact_by_reused_prior_proof']
 assert old['all_baseline_reference_full_raw_metrics_freshly_recomputed']
 assert old['all1860_original_file_records_report_zero_latency_and_disable_compensation']
 assert old['raw_stereo_words']==p.TOTAL_WORDS and len(old['records'])==930
 expected=p.read(p.data('EXPECTED-INPUTS.json'))['files'];before={r['key']:r for r in old['records']}
 assert set(before)=={r['key'] for r in rows}
 import metadata_resolver as resolver
 for row in rows:
  value=before[row['key']]
  assert value['original_row_parameters_events_rate_block_file_identity_exact']
  assert value['before_reference']['all']['words']==row['frames']*2
  assert value['latency_metadata']==row['latency']==resolver.latency_metadata(row,expected)
 p.dump(OUT/'BASELINE-ADOPTION.json',dict(source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json'),
  frozen_before_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),original_file=str(p.V15/'BASELINE-PARITY.json'),
  original_sha256=p.EXPECTED['BASELINE-PARITY.json'],records=930,raw_stereo_words=p.TOTAL_WORDS,
  accepted_native_sha256=p.NATIVE_SHA,canonical_raw_sha256=p.RAW_SHA,all_source_data_manifest_hashes_verified=True,
  all930_known_baseline_metrics_and_actual_cache_proofs_adopted_unchanged=True,no_DSP_load_or_render=True,
  no_new_reference_or_reserved_data=True,known_data_not_blind_validation=True))
 refs=p.references();proof=p.read(refs['refactor_proof']['path'])
 assert p.sha(refs['refactor_proof']['path'])==refs['refactor_proof']['sha256']
 assert p.sha(refs['refactor_source']['path'])==refs['refactor_source']['sha256']==p.sha(OUT/'refactor/model.cpp')
 assert proof['all930_full_words_exact_accepted_cache']is True and proof['records']==930 and proof['raw_stereo_words']==p.TOTAL_WORDS
 assert len(proof['rows'])==930 and all(r['full_words_exact_accepted_cache']for r in proof['rows'])
 assert {r['key']for r in proof['rows']}=={r['key']for r in rows}
 p.dump(OUT/'REFACTOR-PROOF-ADOPTION.json',dict(source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json'),
  old_refactor_proof_sha256=refs['refactor_proof']['sha256'],old_refactor_source_sha256=refs['refactor_source']['sha256'],
  all930_old_refactor_words_exact=True,no_duplicate_pure_refactor_render=True,no_DSP_load_or_audio=True))
 print('Adopted immutable930 baseline metrics/cache proof. No DSP load/render.',flush=True)

def adopted(rows):
 r=p.read(OUT/'BASELINE-ADOPTION.json')
 assert r['source_freeze_sha256']==p.sha(OUT/'SOURCE-FROZEN.json')
 assert r['original_sha256']==p.sha(p.V15/'BASELINE-PARITY.json')==p.EXPECTED['BASELINE-PARITY.json']
 assert r['records']==930 and r['raw_stereo_words']==p.TOTAL_WORDS
 assert r['all930_known_baseline_metrics_and_actual_cache_proofs_adopted_unchanged']
 assert r['all_source_data_manifest_hashes_verified'] and r['accepted_native_sha256']==p.NATIVE_SHA
 old=p.read(p.V15/'BASELINE-PARITY.json');before={r['key']:r['before_reference'] for r in old['records']}
 assert set(before)=={r['key']for r in rows};return before

def preserve_failure(stage,error,results,files,row):
 path=OUT/(stage+'-FAILURE.json')
 if not path.exists():p.dump(path,dict(error=repr(error),current_record=row['key'] if row else None,
  completed_record_scores_or_parity=results,completed_output_files=files,all_partial_buffers_files_and_failures_retained=True,
  no_automatic_retry_retune_or_alternative_graph=True))

def bookkeeping_parity():
 f,rows,a=go('bookkeeping-parity');adopted(rows);lock=model_lock('bookkeeping')
 p.verify(p.read(p.data('DATA-PINS.json'))['files'])
 assert not (OUT/'renders/bookkeeping').exists() and not (OUT/'BOOKKEEPING-PARITY.json').exists()
 # Only the unconditional bookkeeping is loaded. H2 is never loaded by this stage.
 import shared_metrics as m
 library,function=m.api(lock['library_file']);results=[];files={};row=None
 try:
  for number,row in enumerate(rows):
   x=m.load(row['input'],row);cache=m.load(row['golden'],row)
   y=m.render(function,row,x,failure_dir=OUT/'renders/failed-bookkeeping',stage='bookkeeping-parity');path=OUT/'renders/bookkeeping'/row['key'];m.save(path,row,y)
   files[str(path)]=p.sha(path);exact=y.tobytes()==cache.tobytes()
   results.append(dict(key=row['key'],frames=row['frames'],words=int(y.size),input_sha256=p.sha(row['input']),
    accepted_cache_file=row['golden'],accepted_cache_sha256=p.sha(row['golden']),
    full_words_exact_accepted_cache=exact,bookkeeping_raw_audio_sha256=m.rawsha(y),accepted_cache_raw_audio_sha256=m.rawsha(cache),
    complete_bookkeeping_vs_cache=m.metric(y,cache),output=str(path),sha256=files[str(path)]))
   if (number+1)%25==0:print('bookkeeping parity',number+1,'/930',flush=True)
  check();model_lock('bookkeeping')
  p.dump(OUT/'BOOKKEEPING-OUTPUTS.json',dict(files=files,outputs=930,raw_stereo_words=p.TOTAL_WORDS,
   source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json'),all_full_bookkeeping_outputs_retained=True))
  passed=all(r['full_words_exact_accepted_cache']for r in results)
  p.dump(OUT/'BOOKKEEPING-PARITY.json',dict(source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json'),
   compiled_receipt_sha256=p.sha(OUT/'COMPILE-bookkeeping.json'),baseline_adoption_sha256=p.sha(OUT/'BASELINE-ADOPTION.json'),
   records=930,raw_stereo_words=p.TOTAL_WORDS,rows=results,all930_full_words_exact_accepted_cache=passed,
   output_lock_sha256=p.sha(OUT/'BOOKKEEPING-OUTPUTS.json'),H2_not_loaded_or_rendered=True,
   every_full_output_and_failed_record_retained=True))
  print('Refactor930 word parity:',passed,flush=True)
  assert passed,'Refactor failure. H2 remains blocked; no automatic correction/retune.'
 except Exception as error:
  preserve_failure('BOOKKEEPING',error,results,files,row);raise


def numeric_pass(metric):
 return metric['peak_pass'] and (metric['rms_FS']==0 or(metric['reference_rms_FS']>0 and
  metric['rms_FS']/metric['reference_rms_FS']<=1e-5))
def group_mean(rows):
 import numpy as np
 return dict(records=len(rows),before_mean_RMS_FS=float(np.mean([r['before']['all']['rms_FS']for r in rows])),
  after_mean_RMS_FS=float(np.mean([r['after']['all']['rms_FS']for r in rows])))
def candidate930():
 f,rows,a=go('candidate930');before=adopted(rows)
 # Revalidate exact refactor proof/build before even obtaining the H2 library handle.
 model_lock('bookkeeping');p.verify(p.read(OUT/'BOOKKEEPING-OUTPUTS.json')['files'])
 lock=model_lock('control-wake-recovery');p.verify(p.read(p.data('DATA-PINS.json'))['files'])
 assert not (OUT/'renders/candidate').exists() and not (OUT/'RAW-RESULTS.json').exists()
 import shared_metrics as m
 library,function=m.api(lock['library_file']);results=[];files={};row=None
 try:
  for number,row in enumerate(rows):
   x=m.load(row['input'],row);reference=m.load(row['reference'],row);cache=m.load(row['golden'],row)
   y=m.render(function,row,x,failure_dir=OUT/'renders/failed-candidate',stage='candidate930');path=OUT/'renders/candidate'/row['key'];m.save(path,row,y);files[str(path)]=p.sha(path)
   after=m.score(y,reference,row);old=before[row['key']]
   peak=after['all']['peak_FS']-old['all']['peak_FS'];rms=after['all']['rms_FS']-old['all']['rms_FS']
   item={k:row[k]for k in('key','job','case','suite','kind','family','rate','history','block','scalar','prefix')}
   item.update(before=old,after=after,max_delta_FS=peak,RMS_delta_FS=rms,strict_max_regression=peak>0,
    strict_RMS_regression=rms>0,old_peak_pass_lost=old['all']['peak_pass']and not after['all']['peak_pass'],
    old_numeric_pass=numeric_pass(old['all']),new_numeric_pass=numeric_pass(after['all']),
    old_exact_record_lost=old['all']['bitwise_exact']and not after['all']['bitwise_exact'],
    matches_accepted_cache_words=y.tobytes()==cache.tobytes(),output=str(path),sha256=files[str(path)],
    raw_audio_sha256=m.rawsha(y),initial=row['initial'],events=row['events'],latency_metadata=row['latency'],
    original_positions_levels_cuts_setter_order_full_stereo_retained=True)
   item['old_numeric_pass_lost']=item['old_numeric_pass']and not item['new_numeric_pass']
   for key in ('probe','color','level'):
    if key in row:item[key]=row[key]
   results.append(item)
   if (number+1)%25==0:print('candidate',number+1,'/930',flush=True)
  means,cohorts,individual=m.aggregates(results)
  auto=[r for r in results if r['suite']=='benchmark822'and r['family']=='automation'];assert len(auto)==72
  automation_mean=group_mean(auto);agroups=[]
  for field in ('rate','history','block','case'):
   for value in sorted({r[field]for r in auto},key=str):
    group=group_mean([r for r in auto if r[field]==value]);agroups.append(dict(field=field,value=value,**group))
  for key in sorted({(r['rate'],r['history'],r['block'],r['case'])for r in auto}):
   group=group_mean([r for r in auto if(r['rate'],r['history'],r['block'],r['case'])==key])
   agroups.append(dict(joint_group=dict(zip(('rate','history','block','case'),key)),**group))
  target=next(r for r in results if r['key']==p.PICTURED)
  silent_C0=[r for r in results if r['suite']=='color24'and 'negative-silent-first/'in r['key']];assert len(silent_C0)==2
  gates=dict(all930_no_strict_peak_or_RMS_regression=all(not r['strict_max_regression']and not r['strict_RMS_regression']for r in results),
   no_old_peak_pass_loss=not any(r['old_peak_pass_lost']for r in results),
   no_old_combined_numeric_pass_loss=not any(r['old_numeric_pass_lost']for r in results),
   no_old_exact_record_loss=not any(r['old_exact_record_lost']for r in results),
   every_suite_mean_RMS_nonincrease=all(v['nonincrease']for v in means.values()),
   every_full_cohort_mean_RMS_nonincrease=all(v['nonincrease']for v in cohorts),
   every_individual_field_mean_RMS_nonincrease=all(v['nonincrease']for v in individual),
   automation_mean_complete_RMS_strictly_improves=automation_mean['after_mean_RMS_FS']<automation_mean['before_mean_RMS_FS'],
   every_automation_group_mean_RMS_nonincrease=all(v['after_mean_RMS_FS']<=v['before_mean_RMS_FS']for v in agroups),
   pictured_complete_peak_at_least_one_percent_improved=target['after']['all']['peak_FS']<=.99*target['before']['all']['peak_FS'],
   pictured_complete_RMS_at_least_one_percent_improved=target['after']['all']['rms_FS']<=.99*target['before']['all']['rms_FS'],
   both_fixed_negative_Gain_silentfirst_C0_complete_words_preserved=all(r['matches_accepted_cache_words']for r in silent_C0))
  check();model_lock('control-wake-recovery');model_lock('bookkeeping')
  p.dump(OUT/'CANDIDATE-OUTPUTS.json',dict(files=files,outputs=930,raw_stereo_words=p.TOTAL_WORDS,
   source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json'),bookkeeping_parity_sha256=p.sha(OUT/'BOOKKEEPING-PARITY.json'),
   every_full_output_retained=True,one_physical_graph=True,no_new_reference_or_reserved_inputs=True))
  p.dump(OUT/'RAW-RESULTS.json',dict(source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json'),
   bookkeeping_parity_sha256=p.sha(OUT/'BOOKKEEPING-PARITY.json'),baseline_adoption_sha256=p.sha(OUT/'BASELINE-ADOPTION.json'),
   candidate_compile_receipt_sha256=p.sha(OUT/'COMPILE-control-wake-recovery.json'),
   output_lock_sha256=p.sha(OUT/'CANDIDATE-OUTPUTS.json'),records=930,raw_stereo_words=p.TOTAL_WORDS,
   gates=gates,all_initial930_gates_pass=all(gates.values()),means=means,cohorts=cohorts,individual_field_groups=individual,
   automation_mean=automation_mean,automation_group_means=agroups,pictured_key=p.PICTURED,
   fixed_negative_Gain_silentfirst_C0_keys=[r['key']for r in silent_C0],rows=results,
   strict_peak_regressions=[r['key']for r in results if r['strict_max_regression']],
   strict_RMS_regressions=[r['key']for r in results if r['strict_RMS_regression']],
   extra42_Gain_quietactive_and_stagefixtures_pending=True,
   extra_guard_plan_sha256=p.sha(p.references()['extra_guards']['path']),known_data_not_fresh_validation=True,
   promotion_authorized=False,sonic_identity_established=False))
  print('Initial930 gates:',gates,'ALLPASS',all(gates.values()),flush=True)
  print('No promotion. Extra guards/independent actual+fresh validation remain pending.',flush=True)
 except Exception as error:
  preserve_failure('CANDIDATE',error,results,files,row);raise

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('verify','adopt-baseline','bookkeeping-parity','prefix-predictions','candidate930','prefix-assess'));args=parser.parse_args()
 if args.stage=='verify':
  go('verify');p.verify(p.read(p.data('DATA-PINS.json'))['files']);print('Pins verified. No DSP/audio decode.')
 elif args.stage=='adopt-baseline':adopt_baseline()
 elif args.stage=='bookkeeping-parity':bookkeeping_parity()
 elif args.stage=='candidate930':candidate930()
 else:
  import prefix_predictions
  if args.stage=='prefix-predictions':prefix_predictions.predict()
  else:prefix_predictions.assess()
