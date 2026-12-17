#!/usr/bin/env python3
"""Root reviewed public Color notification acquisition; interpretation held."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
sys.dont_write_bytecode=True
B=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v20-2026-12-16')
C=B/'color-notification-control';Q=B/'color-notification-probe';OUT=Path(__file__).resolve().parent
PY='/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):
 with Path(p).open('x')as s:json.dump(v,s,indent=2,allow_nan=False);s.write('\n')
assert sha(C/'SOURCE-LOCK.json')=='edce40cd634dacc2aaa511ebf8117df9c2b730ad5cc923b0a5105cd0933940c4'
assert sha(Q/'SOURCE-LOCK.json')=='63e9d58509f5fd71a3eb06eb4df0cd657ad02dd1fbb5101b7c0df5246efda893'
assert sha(C/'DRAFT-HOST-ADMISSION.json')=='ca11b8a6c4da22296b55819760c2d5f67dcfbf9a8ed1ebd986d8efd1ea738517'
for root in (C,Q):
 for p,d in read(root/'SOURCE-LOCK.json')['files'].items():assert sha(p)==d
draft=read(C/'DRAFT-HOST-ADMISSION.json')
assert read(draft['actual_HOST_BUILD_receipt']['path'])['returncode']==0
assert sha(draft['binary']['path'])==draft['binary']['sha256']
for p,d in draft['files'].items():assert sha(p)==d
admission=OUT/'COLOR-HOST-ADMISSION.json'
dump(admission,dict(**{**draft,'status':'ROOT_APPROVED_FOR_THIS_STUDY'},Root_approved=True,draft_admission_sha256=sha(C/'DRAFT-HOST-ADMISSION.json')))
review=OUT/'COLOR-ACQUISITION-SOURCE-REVIEW.json'
dump(review,dict(all_required_source_controls_pass=True,control_source_lock_sha256=sha(C/'SOURCE-LOCK.json'),Root_read_complete_worker_driver_protocol_and_host_source_provenance_contract=True,no_variant_interpretation_authorized=True,old_tiny_history_requires_separate_strict_qualification=True,one_file_fresh_process_context_difference_retained=True))
hostpin=dict(path=str(admission),sha256=sha(admission))
dump(C/'CONTROL-FROZEN.json',dict(control_source_lock_sha256=sha(C/'SOURCE-LOCK.json'),study_source_lock_sha256=sha(Q/'SOURCE-LOCK.json'),draft_host_admission_sha256=sha(C/'DRAFT-HOST-ADMISSION.json'),independent_source_review=dict(path=str(review),sha256=sha(review)),approved_host_admission=hostpin))
for stage in ('native','reference'):
 auth=dict(stage=stage,authorized=True,control_freeze_sha256=sha(C/'CONTROL-FROZEN.json'),control_source_lock_sha256=sha(C/'SOURCE-LOCK.json'),study_source_lock_sha256=sha(Q/'SOURCE-LOCK.json'),approved_host_admission=hostpin)
 if stage=='reference':
  assert read(C/'RECEIPT-native.json')['all_pass']is True
  rt=read(C/'RUNTIME-native.json');assert rt['all_pass']is True and rt['call_error']is None
  auth.update(native_receipt_sha256=sha(C/'RECEIPT-native.json'),native_runtime_sha256=sha(C/'RUNTIME-native.json'))
 dump(C/('ROOT-GO-'+stage+'.json'),auth)
 cmd=[PY,'-B',str(C/'acquire.py'),stage];log=OUT/('color-'+stage+'.log');t=time.monotonic()
 print('START color',stage,flush=True)
 with log.open('x')as stream:r=subprocess.run(cmd,cwd=C,stdout=stream,stderr=subprocess.STDOUT,timeout=7200)
 dump(OUT/('color-'+stage+'-EXECUTION.json'),dict(command=cmd,returncode=r.returncode,elapsed_seconds=time.monotonic()-t,log_sha256=sha(log)))
 print('END color',stage,r.returncode,flush=True);assert r.returncode==0,('Failure retained; no retry or interpretation',stage)
 receipt=read(C/('RECEIPT-'+stage+'.json'));assert receipt['all_pass']is True
 print(stage,'controls PASS; tiny-history qualification',receipt['tiny_history_interpretation_guard_pass'],flush=True)
dump(OUT/'COLOR-ACQUISITION-COMPLETE.json',dict(native_receipt_sha256=sha(C/'RECEIPT-native.json'),reference_receipt_sha256=sha(C/'RECEIPT-reference.json'),reference_tiny_history_interpretation_guard_pass=read(C/'RECEIPT-reference.json')['tiny_history_interpretation_guard_pass'],no_variant_interpretation_performed=True))
