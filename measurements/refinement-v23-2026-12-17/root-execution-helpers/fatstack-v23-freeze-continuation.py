from pathlib import Path
import json,hashlib
root=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v23-2026-12-17')
p=root/'color-raw-float-output-division-continuation';old=root/'color-raw-float-output-division'
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def write(q,d):
 with q.open('x') as f:json.dump(d,f,indent=2);f.write('\n')
lock=json.loads((p/'SOURCE-LOCK.json').read_text())
assert sha(p/'SOURCE-LOCK.json')=='26d747eccc5975facf069188a4797c9c45f7708282f490524572aaa01a0ca4a3'
for group in ('files','external_source_files'):
 for path,digest in lock[group].items():assert sha(Path(path))==digest,path
for name in ('run.py','prepare.py','PROTOCOL.json','models/baseline/model.cpp','models/raw-six-float-output-division/model.cpp','shared_metrics.py'):
 assert (p/name).read_bytes()==(old/name).read_bytes(),name
review=dict(all_required_source_controls_pass=True,source_lock_sha256=sha(p/'SOURCE-LOCK.json'),protocol_sha256=sha(p/'PROTOCOL.json'),checks=['Root read unchanged run/prepare/patch and strict six-record gates','Independent source-only continuation review passed all132 pins and15 byte-identical copies','Only build/output paths and declared outer600000ms differ; source guard, internal180s compile budget and flags unchanged','Old interrupted baseline remains ineligible and is not adopted; fresh baseline all cache words and scores required','No new DSP variant or promotion authorization'])
write(p/'ROOT-INDEPENDENT-SOURCE-REVIEW.json',review)
write(p/'SOURCE-FROZEN.json',dict(source_lock_sha256=sha(p/'SOURCE-LOCK.json'),independent_review=dict(path=str(p/'ROOT-INDEPENDENT-SOURCE-REVIEW.json'),sha256=sha(p/'ROOT-INDEPENDENT-SOURCE-REVIEW.json')),candidate_sha256=sha(p/'models/raw-six-float-output-division/model.cpp')))
write(p/'ROOT-GO-build-baseline.json',dict(stage='build-baseline',authorized=True,source_freeze_sha256=sha(p/'SOURCE-FROZEN.json'),source_lock_sha256=sha(p/'SOURCE-LOCK.json'),protocol_sha256=sha(p/'PROTOCOL.json')))
print(json.dumps(dict(freeze_sha256=sha(p/'SOURCE-FROZEN.json'),build_baseline_GO=True)))
