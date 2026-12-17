"""Root-gated H2 prefix predictions BEFORE known930 and any fresh reference."""
from pathlib import Path
import argparse,subprocess,sys
sys.dont_write_bytecode=True
import prepare as p
OUT=p.OUT
PREFIXES=(0,256,8192,32768,44032,44288,65536,353024)
ARMS=('original','fatness_color_held')
REPEATS=('A','B')


def packet():return Path(p.references()['prefix_packet']['path'])
def directory(prefix):
 assert prefix in PREFIXES
 return 'p'+str(prefix)
def output(prefix,repeat,arm):return OUT/'renders/prefix-predictions'/directory(prefix)/repeat/arm/'probe.wav'
def context(prefix,case):
 return dict(key=directory(prefix)+'/'+case['name']+'/probe.wav',rate=44100,block=128,frames=prefix+286650,
  suite='prefix',prefix=prefix,initial=case['initial'],events=[dict(frame=n,values=v)
   for n,v in zip(case['event_frames'],case['event_values'])])


def prefix_controls(auth,reference=False):
 q=packet();refs=p.references()
 assert p.sha(q/'SOURCE-PREPARATION.json')==refs['prefix_packet']['source_preparation_sha256']
 assert auth['prefix_source_freeze_sha256']==p.sha(q/'SOURCE-FROZEN.json')
 frozen=p.read(q/'SOURCE-FROZEN.json');p.verify(frozen['files'])
 stages=('inputs','native','actual','reference')if reference else('inputs','native','actual')
 for stage in stages:
  path=q/('RECEIPT-'+stage+'.json');assert auth['prefix_'+stage+'_receipt_sha256']==p.sha(path)
  r=p.read(path);assert r['all_pass']is True and r['source_freeze_sha256']==p.sha(q/'SOURCE-FROZEN.json')
  p.verify(r['files'])
  if stage!='inputs':
   assert r['outputs']==32
   actual={str(x.resolve()):p.sha(x)for x in sorted((q/'renders'/stage).rglob('*'))if x.is_file()}
   assert actual==r['output_inventory']
  else:
   actual={str(x.resolve()):p.sha(x)for x in sorted((q/'inputs').rglob('*'))if x.is_file()}
   assert actual==r['input_inventory']
 for prefix in PREFIXES:
  assert {x.name for x in(q/'inputs'/directory(prefix)).iterdir()}=={'probe.wav'}
  cases=p.read(q/'plans'/('native-'+directory(prefix)+'.json'))['cases']
  assert [x['name']for x in cases]==list(ARMS)
 if reference:
  # Root's public-reference GO must explicitly bind the preexisting H2 lock.
  go=p.read(q/'ROOT-GO-reference.json')
  assert go['h2_prefix_predictions_frozen_sha256']==p.sha(OUT/'PREFIX-PREDICTIONS-FROZEN.json')
 else:
  assert not(q/'renders/reference').exists()and not(q/'RECEIPT-reference.json').exists()
 return q


def worker(prefix,repeat):
 import run as r
 f,rows,auth=r.go('prefix-predictions');q=prefix_controls(auth)
 assert not(OUT/'RAW-RESULTS.json').exists(),'Predictions must precede the known930 H2 trial too.'
 assert prefix in PREFIXES and repeat in REPEATS
 lock=r.model_lock('control-wake-recovery')
 import shared_metrics as m
 rowcase=p.read(q/'plans'/('native-'+directory(prefix)+'.json'))['cases']
 source=q/'inputs'/directory(prefix)/'probe.wav'
 x=m.load(source,context(prefix,rowcase[0]))
 before=m.rawsha(x)
 # Every process loads H2 once, renders original then Gain-only, each fresh DSP.
 library,function=m.api(lock['library_file']);results=[];files={}
 for case in rowcase:
  row=context(prefix,case)
  values=m.render(function,row,x,failure_dir=OUT/'renders/failed-prefix',stage='prefix-predictions')
  path=output(prefix,repeat,case['name']);m.save(path,row,values);files[str(path)]=p.sha(path)
  results.append(dict(prefix=prefix,repeat=repeat,arm=case['name'],key=row['key'],frames=row['frames'],
   path=str(path),sha256=files[str(path)],raw_sha256=m.rawsha(values),initial=row['initial'],events=row['events']))
 assert m.rawsha(x)==before
 prefix_controls(auth);p.check_source_freeze();r.model_lock('control-wake-recovery')
 p.dump(OUT/'renders/prefix-predictions'/directory(prefix)/repeat/'WORKER.json',dict(rows=results,files=files,
  fixed_case_order=list(ARMS),fresh_process=True,source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json')))


def predict():
 import run as r
 f,records,auth=r.go('prefix-predictions');q=prefix_controls(auth)
 assert not(OUT/'RAW-RESULTS.json').exists()and not(OUT/'PREFIX-PREDICTIONS-FROZEN.json').exists()
 assert not(OUT/'renders/prefix-predictions').exists()
 attempts=OUT/'prefix-attempts';attempts.mkdir(exist_ok=False)
 results=[];files={}
 try:
  for prefix in PREFIXES:
   for repeat in REPEATS:
    stem=directory(prefix)+'-'+repeat;log=attempts/(stem+'.log')
    command=[sys.executable,'-B',str(OUT/'prefix_predictions.py'),'worker','--prefix',str(prefix),'--repeat',repeat]
    with log.open('x')as stream:
     try:completed=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT,timeout=1200,cwd=OUT)
     except subprocess.TimeoutExpired as error:
      p.dump(attempts/(stem+'-TIMEOUT.json'),dict(error=repr(error),no_retry=True,all_partial_outputs_retained=True));raise
    attempt=attempts/(stem+'.json');p.dump(attempt,dict(command=command,returncode=completed.returncode,log_sha256=p.sha(log)))
    files[str(log)]=p.sha(log);files[str(attempt)]=p.sha(attempt)
    assert completed.returncode==0,'Worker failure retained; no retry.'
    receipt=OUT/'renders/prefix-predictions'/directory(prefix)/repeat/'WORKER.json';value=p.read(receipt)
    p.verify(value['files']);results.extend(value['rows']);files.update(value['files']);files[str(receipt)]=p.sha(receipt)
  assert len(results)==32 and {(x['prefix'],x['repeat'],x['arm'])for x in results}=={(n,b,a)for n in PREFIXES for b in REPEATS for a in ARMS}
  prefix_controls(auth);p.check_source_freeze();r.model_lock('control-wake-recovery')
  p.dump(OUT/'PREFIX-PREDICTIONS-FROZEN.json',dict(source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json'),
   root_GO_sha256=p.sha(OUT/'ROOT-GO-prefix-predictions.json'),
   candidate_compile_receipt_sha256=p.sha(OUT/'COMPILE-control-wake-recovery.json'),
   bookkeeping_parity_sha256=p.sha(OUT/'BOOKKEEPING-PARITY.json'),prefix_source_freeze_sha256=p.sha(q/'SOURCE-FROZEN.json'),
   prefix_inputs_receipt_sha256=p.sha(q/'RECEIPT-inputs.json'),prefix_native_receipt_sha256=p.sha(q/'RECEIPT-native.json'),
   prefix_actual_receipt_sha256=p.sha(q/'RECEIPT-actual.json'),
   outputs=32,records=results,files=files,all32_predicted_before_any_new_prefix_reference=True,
   predicted_before_known930_H2_trial=True,no_fresh_reference_or_result_read=True))
 except BaseException as error:
  if not(OUT/'PREFIX-PREDICTIONS-FAILURE.json').exists():
   retained={str(x):p.sha(x)for base in(OUT/'renders/prefix-predictions',OUT/'renders/failed-prefix',attempts)for x in sorted(base.rglob('*'))if x.is_file()}
   p.dump(OUT/'PREFIX-PREDICTIONS-FAILURE.json',dict(error=repr(error),completed_records=results,files=retained,no_retry=True))
  raise


def assess():
 import run as r
 f,records,auth=r.go('prefix-assess');q=prefix_controls(auth,reference=True)
 assert auth['known930_results_sha256']==p.sha(OUT/'RAW-RESULTS.json')
 known=p.read(OUT/'RAW-RESULTS.json');known_pass=known['all_initial930_gates_pass']is True
 import shared_metrics as m
 scores=[]
 for prefix in PREFIXES:
  cases=p.read(q/'plans'/('native-'+directory(prefix)+'.json'))['cases']
  for repeat in REPEATS:
   for case in cases:
    row=context(prefix,case);base=q/'renders';arm=case['name']
    before=m.load(base/'actual'/directory(prefix)/repeat/arm/'probe.wav',row)
    reference=m.load(base/'reference'/directory(prefix)/repeat/arm/'probe.wav',row)
    h2=m.load(output(prefix,repeat,arm),row)
    old,new=m.score(before,reference,row),m.score(h2,reference,row)
    scores.append(dict(prefix=prefix,repeat=repeat,arm=arm,before=old,after=new,
     strict_peak_regression=new['all']['peak_FS']>old['all']['peak_FS'],
     strict_RMS_regression=new['all']['rms_FS']>old['all']['rms_FS'],
     full_original_new_record_retained=True,no_fit_alignment_trim_or_normalization=True))
 assert len(scores)==32
 anchors=[x for x in scores if x['prefix']==353024];assert len(anchors)==4
 gates=dict(all32_no_strict_peak_or_RMS_regression=all(not x['strict_peak_regression']and not x['strict_RMS_regression']for x in scores),
  both_original8s_cases_all_repeats_peak_improve_at_least_one_percent=all(x['after']['all']['peak_FS']<=.99*x['before']['all']['peak_FS']for x in anchors),
  both_original8s_cases_all_repeats_RMS_improve_at_least_one_percent=all(x['after']['all']['rms_FS']<=.99*x['before']['all']['rms_FS']for x in anchors))
 p.dump(OUT/'PREFIX-COMPARISONS.json',dict(source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json'),
  prediction_lock_sha256=p.sha(OUT/'PREFIX-PREDICTIONS-FROZEN.json'),known930_results_sha256=p.sha(OUT/'RAW-RESULTS.json'),
  prefix_reference_receipt_sha256=p.sha(q/'RECEIPT-reference.json'),rows=scores,gates=gates,all_fresh32_gates_pass=all(gates.values()),
  known930_gates_pass=known_pass,H2_permanently_rejected_by_known930=not known_pass,
  eligible_for_later_separately_frozen_extra_checks=bool(known_pass and all(gates.values())),
  rejected_model_comparison_not_rescue=not known_pass,promotion_authorized=False,sonic_identity_established=False))


if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('worker',));parser.add_argument('--prefix',type=int,choices=PREFIXES,required=True);parser.add_argument('--repeat',choices=REPEATS,required=True)
 args=parser.parse_args();worker(args.prefix,args.repeat)
