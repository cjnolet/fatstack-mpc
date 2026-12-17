#!/usr/bin/env python3
"""Run fixed public prefix study only after immutable H2 predictions exist."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
sys.dont_write_bytecode=True
B=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v20-2026-12-16')
H=B/'control-wake-recovery';Q=B/'gain-wake-probe';OUT=Path(__file__).resolve().parent
PY='/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):
 with Path(p).open('x')as s:json.dump(v,s,indent=2,allow_nan=False);s.write('\n')
def run(folder,stage):
 cmd=[PY,'-B',str(folder/'run.py'),stage];log=OUT/('public-'+stage+'.log');t=time.monotonic()
 print('START',stage,flush=True)
 with log.open('x')as stream:r=subprocess.run(cmd,cwd=folder,stdout=stream,stderr=subprocess.STDOUT,timeout=7200)
 dump(OUT/('public-'+stage+'-EXECUTION.json'),dict(command=cmd,returncode=r.returncode,elapsed_seconds=time.monotonic()-t,log_sha256=sha(log)))
 assert r.returncode==0,('Preserved failure; no retry',stage)
 print('END',stage,flush=True)
assert not(Q/'ROOT-GO-reference.json').exists()and not(Q/'renders/reference').exists()
assert sha(Q/'SOURCE-FROZEN.json')=='926f1dedab89646d0db63fa45c88cb4f2b54a599578c8fe2ca9dc4bbfab718d5'
prediction=read(H/'PREFIX-PREDICTIONS-FROZEN.json');P=sha(H/'PREFIX-PREDICTIONS-FROZEN.json')
assert prediction['outputs']==32 and prediction['all32_predicted_before_any_new_prefix_reference']is True
assert prediction['predicted_before_known930_H2_trial']is True
for path,digest in prediction['files'].items():assert sha(path)==digest
assert read(H/'RAW-RESULTS.json')['records']==930
qfreeze=read(Q/'SOURCE-FROZEN.json')
def qgo(stage,prior):
 dependencies={}
 for key in prior:
  receipt=Q/('RECEIPT-'+key+'.json');assert read(receipt)['all_pass']is True;dependencies[key]=sha(receipt)
 value=dict(stage=stage,authorized=True,source_freeze_sha256=sha(Q/'SOURCE-FROZEN.json'),independent_source_review=qfreeze['independent_source_review'],dependency_receipt_sha256=dependencies)
 if stage=='reference':value['h2_prefix_predictions_frozen_sha256']=P
 dump(Q/('ROOT-GO-'+stage+'.json'),value)
qgo('reference',('synthetic','inputs','native','actual'));run(Q,'reference')
assert read(Q/'RECEIPT-reference.json')['all_pass']is True
qgo('analyze',('synthetic','inputs','native','actual','reference'));run(Q,'analyze')
auth=dict(stage='prefix-assess',authorized=True,source_freeze_sha256=sha(H/'SOURCE-FROZEN.json'),frozen_before_sha256=sha(H/'FROZEN-BEFORE.json'))
for key,name in [('baseline_adoption_sha256','BASELINE-ADOPTION.json'),('bookkeeping_compile_receipt_sha256','COMPILE-bookkeeping.json'),('bookkeeping_parity_sha256','BOOKKEEPING-PARITY.json'),('candidate_compile_receipt_sha256','COMPILE-control-wake-recovery.json'),('prefix_predictions_frozen_sha256','PREFIX-PREDICTIONS-FROZEN.json'),('known930_results_sha256','RAW-RESULTS.json')]:auth[key]=sha(H/name)
for key,name in [('prefix_source_freeze_sha256','SOURCE-FROZEN.json'),('prefix_inputs_receipt_sha256','RECEIPT-inputs.json'),('prefix_native_receipt_sha256','RECEIPT-native.json'),('prefix_actual_receipt_sha256','RECEIPT-actual.json'),('prefix_reference_receipt_sha256','RECEIPT-reference.json')]:auth[key]=sha(Q/name)
dump(H/'ROOT-GO-prefix-assess.json',auth);run(H,'prefix-assess')
result=read(H/'PREFIX-COMPARISONS.json')
print(json.dumps({k:v for k,v in result.items()if k not in('rows',)}),flush=True)
dump(OUT/'PREFIX-COMPLETED.json',dict(prediction_lock_sha256=P,reference_receipt_sha256=sha(Q/'RECEIPT-reference.json'),prefix_comparisons_sha256=sha(H/'PREFIX-COMPARISONS.json'),known930_gates_pass=result['known930_gates_pass'],all_fresh32_gates_pass=result['all_fresh32_gates_pass'],no_promotion_or_new_model=True))
