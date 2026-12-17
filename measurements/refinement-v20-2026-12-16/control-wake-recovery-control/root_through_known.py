#!/usr/bin/env python3
"""Root-owned one-shot execution; unchanged reviewed experimental scripts."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
sys.dont_write_bytecode=True
B=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v20-2026-12-16')
H=B/'control-wake-recovery';Q=B/'gain-wake-probe';OUT=Path(__file__).resolve().parent
PY='/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python'
CAN='/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK'
HEAD='3eb5d09601d5eebfab872996935c2fed640585ee'
REVIEW=B/'control-wake-recovery-source-review-v12/SOURCE-REVIEW.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):
 with Path(p).open('x')as s:json.dump(v,s,indent=2,allow_nan=False);s.write('\n')
def run(script,stage):
 cmd=[PY,'-B',str(H/script),stage];log=OUT/(stage+'.log');t=time.monotonic()
 print('START',stage,flush=True)
 with log.open('x')as stream:
  result=subprocess.run(cmd,stdout=stream,stderr=subprocess.STDOUT,cwd=H,timeout=7200)
 dump(OUT/(stage+'-EXECUTION.json'),dict(command=cmd,returncode=result.returncode,elapsed_seconds=time.monotonic()-t,log_sha256=sha(log)))
 print('END',stage,result.returncode,'seconds',round(time.monotonic()-t,2),flush=True)
 assert result.returncode==0,('Stage failed, retained without retry',stage)
def go(stage,extra=None):
 v=dict(stage=stage,authorized=True,source_freeze_sha256=sha(H/'SOURCE-FROZEN.json'),frozen_before_sha256=sha(H/'FROZEN-BEFORE.json'))
 if extra:v.update(extra)
 dump(H/('ROOT-GO-'+stage+'.json'),v)
assert subprocess.check_output(['/usr/bin/git','-C',CAN,'rev-parse','HEAD'],text=True).strip()==HEAD
assert sha(H/'SOURCE-PREPARATION.json')=='96b4c6c7018d415c51387751d175cc5258ed38cb46e0cd0ff0b86f7fc0073a5a'
assert sha(REVIEW)=='e195f12b44d5696a8d7e615a2af3dcb5105e85b231e27e919706e04923ed3a19'
assert read(REVIEW)['all_required_source_controls_pass']is True
assert not any((H/n).exists()for n in('SOURCE-FROZEN.json','FROZEN-BEFORE.json','renders','RAW-RESULTS.json'))
assert not(Q/'renders/reference').exists()and not(Q/'RECEIPT-reference.json').exists()
for name,digest in {'SOURCE-FROZEN.json':'926f1dedab89646d0db63fa45c88cb4f2b54a599578c8fe2ca9dc4bbfab718d5','RECEIPT-inputs.json':'c872a6dfd5d756dfe9ce17c5e83d9280b34ca914aa84bf87d7dfc07dec2dcc38','RECEIPT-native.json':'0eee9d9e44d6b10c8754d06c020d3e9037cbaadcae48159ed438ac411fa2759a','RECEIPT-actual.json':'5b8eb865d8811b1c799073044349abb4e7ad352f7dac22af3333956e6c134372'}.items():assert sha(Q/name)==digest
dump(H/'ROOT-SOURCE-GO.json',dict(source_preparation_sha256=sha(H/'SOURCE-PREPARATION.json'),independent_source_review_passed=True,freeze_only_no_build_or_audio=True,independent_source_review=dict(path=str(REVIEW),sha256=sha(REVIEW)),canonical_head=HEAD))
run('prepare.py','freeze')
dump(H/'ROOT-BUILD-GO.json',dict(source_freeze_sha256=sha(H/'SOURCE-FROZEN.json'),allowed_command_keys=['bookkeeping','control-wake-recovery'],one_physical_graph_only=True,no_library_load_or_audio_authorized=True))
run('build_once.py','bookkeeping');run('build_once.py','control-wake-recovery')
go('adopt-baseline');run('run.py','adopt-baseline')
deps=dict(baseline_adoption_sha256=sha(H/'BASELINE-ADOPTION.json'),bookkeeping_compile_receipt_sha256=sha(H/'COMPILE-bookkeeping.json'))
go('bookkeeping-parity',deps);run('run.py','bookkeeping-parity')
assert read(H/'BOOKKEEPING-PARITY.json')['all930_full_words_exact_accepted_cache']is True
deps.update(bookkeeping_parity_sha256=sha(H/'BOOKKEEPING-PARITY.json'),candidate_compile_receipt_sha256=sha(H/'COMPILE-control-wake-recovery.json'))
prefix={key:sha(Q/name)for key,name in [('prefix_source_freeze_sha256','SOURCE-FROZEN.json'),('prefix_inputs_receipt_sha256','RECEIPT-inputs.json'),('prefix_native_receipt_sha256','RECEIPT-native.json'),('prefix_actual_receipt_sha256','RECEIPT-actual.json')]}
go('prefix-predictions',dict(**deps,**prefix));run('run.py','prefix-predictions')
p=read(H/'PREFIX-PREDICTIONS-FROZEN.json');assert p['outputs']==32 and p['all32_predicted_before_any_new_prefix_reference']is True
assert not(Q/'renders/reference').exists()and not(Q/'RECEIPT-reference.json').exists()
deps.update(prefix_predictions_frozen_sha256=sha(H/'PREFIX-PREDICTIONS-FROZEN.json'))
go('candidate930',deps);run('run.py','candidate930')
r=read(H/'RAW-RESULTS.json')
dump(OUT/'COMPLETED.json',dict(known930_all_gates_pass=r['all_initial930_gates_pass'],known_results_sha256=sha(H/'RAW-RESULTS.json'),prefix_predictions_frozen_sha256=sha(H/'PREFIX-PREDICTIONS-FROZEN.json'),accepted_runtime_unchanged=True,no_reference_or_promotion_executed=True))
print(json.dumps(r['gates']),flush=True)
