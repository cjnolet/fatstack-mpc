from pathlib import Path
import json,hashlib,sys
p=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v23-2026-12-17/color-left-polarity-zero-fresh-process')
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def put(q,d):
 with q.open('x')as f:json.dump(d,f,indent=2);f.write('\n')
stages=['inputs','native','actual','reference','analysis'];stage=sys.argv[1];assert stage in stages
if stage=='inputs':
 review=p.parent/'color-left-polarity-zero-fresh-process-source-review/REVIEW.json'
 assert sha(review)=='f482b9307522903d19067a6cebc537743276949fed5bb2d4388468477891711e'
 assert sha(p/'SOURCE-LOCK.json')=='70558595e8a99eb36f837733a9f615f4a410451772c1f1001efc526bed772269'
 lock=json.loads((p/'SOURCE-LOCK.json').read_text())
 for field in ('files','external_metadata_and_source'):
  for q,h in lock[field].items():assert sha(Path(q))==h,q
 put(p/'FROZEN-BEFORE.json',dict(source_lock_sha256=sha(p/'SOURCE-LOCK.json'),protocol_sha256=sha(p/'PROTOCOL.json'),head_binding_sha256=sha(p/'HEAD-BINDING.json'),records_per_role=18,shared_inputs=3,independent_review=dict(path=str(review),sha256=sha(review)),root_review='Read originalprepare/run/experiment/protocol and complete successor diffs; fresh perfile native/actual/reference processes, singleton plans/inputs/paths, all output and latency findings retained; no source concerns.'))
previous={}
for prior in stages[:stages.index(stage)]:
 r=json.loads((p/('RECEIPT-'+prior+'.json')).read_text());e=json.loads((p/('RUNTIME-'+prior+'.json')).read_text())
 assert r['all_pass'] and e['all_pass'] and e['call_error'] is None and e['post_error'] is None
 if prior=='actual':assert r['all18_native_words_exact'] is True
 previous[prior]=dict(receipt_sha256=sha(p/('RECEIPT-'+prior+'.json')),runtime_sha256=sha(p/('RUNTIME-'+prior+'.json')))
put(p/('ROOT-GO-'+stage+'.json'),dict(stage=stage,authorized=True,source_lock_sha256=sha(p/'SOURCE-LOCK.json'),source_freeze_sha256=sha(p/'FROZEN-BEFORE.json'),protocol_sha256=sha(p/'PROTOCOL.json'),prerequisites=previous))
print(json.dumps(dict(stage=stage,freeze_sha256=sha(p/'FROZEN-BEFORE.json'),all_previous_passed=list(previous))))
