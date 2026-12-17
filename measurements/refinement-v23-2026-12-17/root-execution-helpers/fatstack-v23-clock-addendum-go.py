from pathlib import Path
import hashlib,json
p=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v23-2026-12-17/color-zero-clock-period256-addendum');m=p.parent/'color-zero-clock-guard'
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
assert sha(p/'SOURCE-LOCK.json')=='8a3b2c170e170371b0391bc690ab8dfc752c5b0731cc0e1a41f31dbf8f486dd5'
lock=json.loads((p/'SOURCE-LOCK.json').read_text())
for q,h in lock['files'].items():assert sha(Path(q))==h,q
stages={}
for s in ('inputs','native','actual','reference','analysis'):
 r=json.loads((m/('RECEIPT-'+s+'.json')).read_text());e=json.loads((m/('RUNTIME-'+s+'.json')).read_text())
 assert r['all_pass'] and e['all_pass'] and e['call_error'] is None and e['post_error'] is None
 stages[s]=dict(receipt_sha256=sha(m/('RECEIPT-'+s+'.json')),runtime_sha256=sha(m/('RUNTIME-'+s+'.json')))
v=dict(authorized=True,stage='analysis',source_lock_sha256=sha(p/'SOURCE-LOCK.json'),plan_sha256=sha(p/'PLAN.md'),first_difference_plan_sha256=sha(p/'FIRST-DIFFERENCE-PLAN.md'),main_source_lock_sha256=sha(m/'SOURCE-LOCK.json'),main_source_freeze_sha256=sha(m/'FROZEN-BEFORE.json'),main_completed_stages=stages,root_source_review='Read complete supplemental script/guard sequence/all36loops/fixedlags/Float32signbitcomparison/phase256/firstdifference logic. No source concern. Plans precede main acquisition; no numerical selection or raw score correction.')
with(p/'ROOT-GO-analysis.json').open('x')as f:json.dump(v,f,indent=2);f.write('\n')
print(sha(p/'ROOT-GO-analysis.json'))
