from pathlib import Path
import json,hashlib,sys
p=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v23-2026-12-17/callback-and-active-feedback-floor')
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
stage=sys.argv[1]
frozen=json.loads((p/'SOURCE-FROZEN.json').read_text())
clock=frozen['clock_guard_evidence_review'];assert sha(Path(clock['path']))==clock['sha256']
clock_review=json.loads(Path(clock['path']).read_text());assert clock_review['all_required_clock_evidence_reviewed'] is True
for path,digest in clock_review['files'].items():assert sha(Path(path))==digest,path
assert stage in ('baseline','build-candidate','candidate')
prior='build-baseline' if stage=='baseline' else 'baseline' if stage=='build-candidate' else 'build-candidate'
a=json.loads((p/('STAGE-AUDIT-'+prior+'.json')).read_text())
assert a['original_stage_error'] is None and a['final_source_runtime_audit_passed']
r=dict(stage=stage,authorized=True,source_freeze_sha256=sha(p/'SOURCE-FROZEN.json'),source_lock_sha256=sha(p/'SOURCE-LOCK.json'),protocol_sha256=sha(p/'PROTOCOL.json'))
if stage=='baseline':r['compile_receipt_sha256']=sha(p/'COMPILE-baseline.json')
if stage in ('build-candidate','candidate'):
 b=json.loads((p/'BASELINE-PARITY.json').read_text());assert b['all_twelve_full_words_exact_H2_cache'] and b['all_twelve_original_scores_exact']
 r['baseline_parity_sha256']=sha(p/'BASELINE-PARITY.json')
if stage=='candidate':r['compile_receipt_sha256']=sha(p/'COMPILE-callback-active-feedback-floor.json')
with (p/('ROOT-GO-'+stage+'.json')).open('x') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
