from pathlib import Path
import json,hashlib,sys
p=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v23-2026-12-17/color-zero-clock-guard')
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def put(q,d):
 with q.open('x')as f:json.dump(d,f,indent=2);f.write('\n')
stages=['inputs','native','actual','reference','analysis'];stage=sys.argv[1];assert stage in stages
if stage=='inputs':
 review=p.parent/'color-zero-clock-guard-source-review/REVIEW.json'
 assert sha(review)==sys.argv[2]
 assert sha(p/'SOURCE-LOCK.json')=='165385fcca0d251fdf76d97a8b775bca05db8db36cbbe13f7c1c62fc2a84fdc9'
 r=json.loads(review.read_text());assert r['all_required_source_controls_pass'] is True
 assert r['source_lock_sha256']==sha(p/'SOURCE-LOCK.json') and r['protocol_sha256']==sha(p/'PROTOCOL.json')
 lock=json.loads((p/'SOURCE-LOCK.json').read_text())
 for field in ('files','external_metadata_and_source'):
  for q,h in lock[field].items():assert sha(Path(q))==h,q
 put(p/'FROZEN-BEFORE.json',dict(source_lock_sha256=sha(p/'SOURCE-LOCK.json'),protocol_sha256=sha(p/'PROTOCOL.json'),head_binding_sha256=sha(p/'HEAD-BINDING.json'),records_per_role=12,shared_inputs=2,independent_review=dict(path=str(review),sha256=sha(review)),root_review='Read full protocol, singletonjob/block/cachecontrol diffs and experiment. Source agrees with exact oldA fullword controls beforeB/C, 12actualnative gate beforeReference, primaryscores unchanged, observational contrasts separate. Supplementalperiod256 plan declared before anyoutputs in separatefolder.'))
previous={}
for prior in stages[:stages.index(stage)]:
 r=json.loads((p/('RECEIPT-'+prior+'.json')).read_text());e=json.loads((p/('RUNTIME-'+prior+'.json')).read_text())
 assert r['all_pass'] and e['all_pass'] and e['call_error'] is None and e['post_error'] is None
 if prior in ('native','actual','reference'):assert r['all4_Aoldcachewords_exact'] is True
 if prior=='actual':assert r['all12_native_words_exact'] is True
 previous[prior]=dict(receipt_sha256=sha(p/('RECEIPT-'+prior+'.json')),runtime_sha256=sha(p/('RUNTIME-'+prior+'.json')))
put(p/('ROOT-GO-'+stage+'.json'),dict(stage=stage,authorized=True,source_lock_sha256=sha(p/'SOURCE-LOCK.json'),source_freeze_sha256=sha(p/'FROZEN-BEFORE.json'),protocol_sha256=sha(p/'PROTOCOL.json'),prerequisites=previous))
print(json.dumps(dict(stage=stage,freeze_sha256=sha(p/'FROZEN-BEFORE.json'),all_previous_passed=list(previous))))
