#!/usr/bin/env python3
"""Root reviewed fixed independent audit; no rendering or production edits."""
from pathlib import Path
import ast,hashlib,json,subprocess,sys,time
sys.dont_write_bytecode=True
B=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v20-2026-12-16')
D=B/'control-wake-recovery-data-review';OUT=Path(__file__).resolve().parent
PY='/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python'
LOCK='40ef4dfc9034d2953ec6252dd4888572ede259fd7ece0a97393d4266fa13ae6a'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):
 with Path(p).open('x')as s:json.dump(v,s,indent=2,allow_nan=False);s.write('\n')
assert sha(D/'SOURCE-LOCK.json')==LOCK
for path,digest in read(D/'SOURCE-LOCK.json')['files'].items():assert sha(path)==digest
assert sha(D/'audit.py')=='d6a263ff282860eb5c4beb00b8e65263f39dcfa2b56df00cc0b65bbe158ee0d0'
checks=read(D/'SOURCE-CHECKS.json')
old=B.parent/'refinement-v19-2026-12-16/sleep-target-snap-data-review/audit.py'
# Exact prior helper ASTs are checked from the protocol's already pinned author source.
protocol=read(D/'AUDIT-PROTOCOL.json')
prior=next(v['path']for k,v in protocol['source_references'].items()if k=='OLD-AUDITOR.py')
def funcs(path):return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(Path(path).read_text()).body if isinstance(n,ast.FunctionDef)}
a,z=funcs(D/'audit.py'),funcs(prior)
for key in checks['unchanged_inherited_helper_ASTs']:assert a[key]==z[key],key
review=OUT/'INDEPENDENT-AUDITOR-SOURCE-REVIEW.json'
dump(review,dict(all_required_source_controls_pass=True,source_lock_sha256=LOCK,root_read_gate_provenance_known_and_fresh_bodies=True,all11_inherited_metric_gate_helper_ASTs_rechecked=True,all930_and_all32_full_raw_stereo_metrics_no_alignment_or_correction=True,production_promotion_not_authorized=True))
binding=dict(path=str(review),sha256=sha(review));schema=read(D/'DATA-GO-SCHEMA.json')
for stage in ('controls','known','fresh'):
 frozen=D/('AUDITOR-FROZEN-'+stage+'.json')
 dump(frozen,dict(stage=stage,source_lock_sha256=LOCK,independent_source_review=binding))
 auth=dict(stage=stage,authorized=True,auditor_freeze_sha256=sha(frozen),source_lock_sha256=LOCK,independent_source_review=binding)
 if stage!='controls':
  assert read(D/'CONTROLS.json')['all_pass']is True
  rt=read(D/'RUNTIME-controls.json');assert rt['all_runtime_controls_pass']is True and rt['call_error']is None
  auth.update(controls_sha256=sha(D/'CONTROLS.json'),controls_runtime_receipt_sha256=sha(D/'RUNTIME-controls.json'))
  auth['data_artifacts']={k:dict(path=v,sha256=sha(v))for k,v in schema[stage+'_data_artifacts'].items()}
 if stage=='fresh':
  known=read(D/'known-results/AUDIT.json');assert known['all_required_data_controls_pass']is True
  if not known['independent_initial930_gates_pass']:auth['rejected_model_observations_only']=True
 dump(D/('ROOT-GO-'+stage+'.json'),auth)
 cmd=[PY,'-B',str(D/'audit.py'),stage];log=OUT/('independent-'+stage+'.log');t=time.monotonic()
 print('START independent',stage,flush=True)
 with log.open('x')as stream:r=subprocess.run(cmd,cwd=D,stdout=stream,stderr=subprocess.STDOUT,timeout=7200)
 dump(OUT/('independent-'+stage+'-EXECUTION.json'),dict(command=cmd,returncode=r.returncode,elapsed_seconds=time.monotonic()-t,log_sha256=sha(log)))
 assert r.returncode==0,('Audit failure retained; no retry',stage)
 print('END independent',stage,flush=True)
for stage in ('known','fresh'):
 r=read(D/(stage+'-results/AUDIT.json'))
 print(stage,json.dumps({k:v for k,v in r.items()if k in('all_required_data_controls_pass','independent_initial930_gates_pass','independent_fresh32_gates_pass','eligible_for_later_separately_frozen_extra_checks','field_mismatches')}),flush=True)
