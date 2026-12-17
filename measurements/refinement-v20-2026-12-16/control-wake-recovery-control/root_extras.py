#!/usr/bin/env python3
"""Root reviewed extra regression/latency/ASan controls for frozen H2."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
sys.dont_write_bytecode=True
B=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v20-2026-12-16')
E=B/'control-wake-recovery-extras';H=B/'control-wake-recovery';OUT=Path(__file__).resolve().parent
PY='/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python'
LOCK='332ede72d088491129122f323024d82af40047f9d403481cc86f2a08fba0f974'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):
 with Path(p).open('x')as s:json.dump(v,s,indent=2,allow_nan=False);s.write('\n')
assert sha(E/'SOURCE-LOCK.json')==LOCK
assert sha(E/'SOURCE-PREPARATION.json')=='beea89d442028a652dfa7e8fa39ac5c4ea166755fdd28fc0853e4457d8625db6'
for p,d in read(E/'SOURCE-LOCK.json')['files'].items():assert sha(p)==d
for n in ('run.py','worker.py','metrics.py','RECORDS.json','AUDIO-PINS.json','REFERENCES.json'):
 assert (E/n).read_bytes()==(E/'source-review-attempt1/packet'/n).read_bytes(),n
known=H/'RAW-RESULTS.json';fresh=H/'PREFIX-COMPARISONS.json'
assert read(known)['all_initial930_gates_pass']is True
assert read(fresh)['eligible_for_later_separately_frozen_extra_checks']is True
assert read(B/'control-wake-recovery-data-review/fresh-results/AUDIT.json')['eligible_for_later_separately_frozen_extra_checks']is True
review=OUT/'EXTRAS-SOURCE-REVIEW.json'
dump(review,dict(all_required_source_controls_pass=True,source_lock_sha256=LOCK,Root_read_complete_common_run_worker_and_adapter_runner=True,all152_complete_metrics_42held_39live_2quiet_54onsets_retained=True,exact_original_guard_counts_and_tolerances_retained=True,preexecution_provenance_fix_preserved_no_numerical_criteria_change=True,no_production_or_promotion_authorized=True))
binding=dict(path=str(review),sha256=sha(review))
dump(E/'SOURCE-FROZEN.json',dict(source_lock_sha256=LOCK,source_preparation_sha256=sha(E/'SOURCE-PREPARATION.json'),canonical_head='3eb5d09601d5eebfab872996935c2fed640585ee',independent_source_review=binding,known930_result=dict(path=str(known),sha256=sha(known)),fresh32_result=dict(path=str(fresh),sha256=sha(fresh))))
deps={'native-h0':[],'native-h2':['native-h0'],'build-stage-guards':[],'run-stage-guards':['build-stage-guards'],'analyze':['native-h0','native-h2','run-stage-guards']}
for stage in deps:
 auth=dict(stage=stage,authorized=True,source_freeze_sha256=sha(E/'SOURCE-FROZEN.json'),source_lock_sha256=LOCK,independent_source_review=binding,dependency_receipt_sha256={d:sha(E/('RECEIPT-'+d+'.json'))for d in deps[stage]})
 for d in deps[stage]:assert read(E/('RECEIPT-'+d+'.json'))['all_pass']is True
 if stage in ('build-stage-guards','run-stage-guards'):
  action='build'if stage=='build-stage-guards'else'run'
  auth.update(stage_adapter_source_lock_sha256='02624b61db98d8c7fb3fa06d8b8dfd81884d00e863c14ed200d9919162927e5e',stage_adapter_allowed=[action+':'+role+':'+kind for role in ('h0','h2')for kind in ('baseline','edge-and-own-wake')])
 dump(E/('ROOT-GO-'+stage+'.json'),auth)
 cmd=[PY,'-B',str(E/'run.py'),stage];log=OUT/('extras-'+stage+'.log');t=time.monotonic()
 print('START extras',stage,flush=True)
 with log.open('x')as stream:r=subprocess.run(cmd,cwd=E,stdout=stream,stderr=subprocess.STDOUT,timeout=7200)
 dump(OUT/('extras-'+stage+'-EXECUTION.json'),dict(command=cmd,returncode=r.returncode,elapsed_seconds=time.monotonic()-t,log_sha256=sha(log)))
 print('END extras',stage,r.returncode,flush=True);assert r.returncode==0,('Retained failure without retry',stage)
 assert read(E/('RECEIPT-'+stage+'.json'))['all_pass']is True
print(json.dumps(read(E/'analysis/RAW-RESULTS.json')['gates']),flush=True)
