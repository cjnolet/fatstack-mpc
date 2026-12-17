#!/usr/bin/env python3
"""Root-gated fresh-process controls. Prints no trace values before all parity passes."""
import argparse,subprocess,sys
sys.dont_write_bytecode=True
import common as c

def main():
 f,a=c.go('render');lock=c.model_lock();p=c.validate_plan()
 assert not(c.OUT/'renders').exists()and not(c.OUT/'RECEIPT-render.json').exists()
 (c.OUT/'attempts').mkdir(exist_ok=False);rows=[];files={}
 try:
  for mode in c.MODES:
   for repeat in c.REPEATS:
    for case in p['cases']:
     name=case['name'];stem=mode+'-'+repeat+'-'+name
     command=[sys.executable,'-B',str(c.OUT/'worker.py'),'--mode',mode,'--repeat',repeat,'--arm',name]
     log=c.OUT/'attempts'/(stem+'.log');attempt=c.OUT/'attempts'/(stem+'.json')
     c.dump(attempt,dict(command=command,source_freeze_sha256=c.sha(c.OUT/'SOURCE-FROZEN.json'),
      ROOT_GO_sha256=c.sha(c.OUT/'ROOT-GO-render.json'),fresh_process=True,timeout_seconds=c.TIMEOUT))
     with log.open('x')as stream:
      try:result=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT,timeout=c.TIMEOUT,cwd=c.OUT)
      except subprocess.TimeoutExpired as error:
       c.dump(c.OUT/'attempts'/(stem+'-TIMEOUT.json'),dict(error=repr(error),partial_file_backed_buffers_retained=True,no_retry=True));raise
     files[str(attempt)]=c.sha(attempt);files[str(log)]=c.sha(log)
     receipt=c.OUT/'renders'/mode/repeat/name/'WORKER-RECEIPT.json'
     if receipt.exists():
      value=c.read(receipt);c.verify(value['files']);files.update(value['files']);files[str(receipt)]=c.sha(receipt);rows.append(value)
     assert result.returncode==0 and receipt.is_file(),(stem,result.returncode,'No automatic retry.')
     print(stem,'recorded',len(rows),'/32',flush=True)
  on=[r for r in rows if r['mode']=='on'];off=[r for r in rows if r['mode']=='off']
  assert len(on)==len(off)==16
  # Trace values are not read here: this stage reports only fidelity/control receipts.
  all_on=all(r['fullrecord_words_exact_accepted_cache']for r in on)
  all_off=all(r['fullrecord_words_exact_accepted_cache']for r in off)
  controls=all(r['trace_control_checks_pass']and r['input_words_unchanged']for r in rows)
  by={(r['mode'],r['repeat'],r['arm']):r for r in rows}
  repeat_trace_exact=all(by[('on','A',case['name'])]['trace_raw_sha256']==by[('on','B',case['name'])]['trace_raw_sha256']for case in p['cases'])
  ON_OFF_exact=all(by[('on',repeat,case['name'])]['audio_raw_sha256']==by[('off',repeat,case['name'])]['audio_raw_sha256']for repeat in c.REPEATS for case in p['cases'])
  controls=bool(controls and repeat_trace_exact and ON_OFF_exact)
  c.source_check();c.model_lock()
  c.dump(c.OUT/'RECEIPT-render.json',dict(source_freeze_sha256=c.sha(c.OUT/'SOURCE-FROZEN.json'),
   ROOT_GO_sha256=c.sha(c.OUT/'ROOT-GO-render.json'),compiled_receipt_sha256=c.sha(c.OUT/'COMPILE-instrumented.json'),
   records_ON=16,controls_OFF=16,rows=rows,files=files,
   all16_trace_ON_fullrecord_cache_words_exact=all_on,all16_trace_OFF_fullrecord_cache_words_exact=all_off,
   all_trace_sentinel_shape_control_checks_pass=controls,all8_trace_repeat_A_B_words_exact=repeat_trace_exact,
   all16_ON_OFF_audio_words_exact=ON_OFF_exact,fresh_worker_process_calls=32,all_pass=bool(all_on and all_off and controls),
   no_trace_value_interpretation_performed=True,no_reference_load_or_host_call=True,
   no_new_DSP_variant_or_scientific_acceptance=True,full_failure_outputs_retained=True))
  print('Owned trace fidelity controls:',bool(all_on and all_off and controls),flush=True)
 except BaseException as error:
  partial={str(p):c.sha(p)for p in sorted(c.OUT.rglob('*'))if p.is_file()and('renders'in p.relative_to(c.OUT).parts or'attempts'in p.relative_to(c.OUT).parts)}
  if not(c.OUT/'RENDER-FAILURE.json').exists():c.dump(c.OUT/'RENDER-FAILURE.json',dict(error=repr(error),completed_receipts=rows,
   partial_files=partial,all_returned_or_partial_buffers_retained=True,no_retry_or_trace_interpretation=True))
  raise
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=('render',));p.parse_args();main()
