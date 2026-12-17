from pathlib import Path
import json,hashlib
root=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v23-2026-12-17')
p=root/'color-normalized-float-no-control-snap';review=root/'color-normalized-float-no-control-snap-source-review/REVIEW.json'
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def write(q,v):
 with q.open('x')as f:json.dump(v,f,indent=2);f.write('\n')
assert sha(review)=='8a21ac67fa7128d4908e9b20de93a4a14b17e195e68c66fc68abfc86a37316bb'
assert sha(p/'SOURCE-LOCK.json')=='5af565c893b6b209ad80c5a031504bd882f9da6f8fd7459ac122075a6ccccd77'
lock=json.loads((p/'SOURCE-LOCK.json').read_text())
for group in ('files','external_source_files'):
 for q,h in lock[group].items():assert sha(Path(q))==h,q
r=json.loads(review.read_text());assert r['all_required_source_controls_pass'] is True
assert r['source_lock_sha256']==sha(p/'SOURCE-LOCK.json') and r['protocol_sha256']==sha(p/'PROTOCOL.json')
write(p/'SOURCE-FROZEN.json',dict(source_lock_sha256=sha(p/'SOURCE-LOCK.json'),independent_review=dict(path=str(review),sha256=sha(review)),candidate_sha256=sha(p/'models/normalized-float-no-control-snap/model.cpp'),root_review='Full protocol, H2-to-V18 patch, exact two-call no-snap patch, runner/prepare/data/gates read; no concerns.'))
write(p/'ROOT-GO-build-baseline.json',dict(stage='build-baseline',authorized=True,source_freeze_sha256=sha(p/'SOURCE-FROZEN.json'),source_lock_sha256=sha(p/'SOURCE-LOCK.json'),protocol_sha256=sha(p/'PROTOCOL.json')))
print(sha(p/'SOURCE-FROZEN.json'))
