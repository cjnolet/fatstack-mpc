#!/usr/bin/env python3
"""Apply exact validated source/doc bytes; no commit, install or release."""
from pathlib import Path
import hashlib,json,subprocess
HERE=Path(__file__).resolve().parent;B=HERE.parent
PLAN=HERE/'promotion/PLAN.json'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,v):
 with Path(p).open('x')as s:json.dump(v,s,indent=2,allow_nan=False);s.write('\n')
p=read(PLAN);repo=Path(p['canonical'])
def git(*args):return subprocess.check_output(['/usr/bin/git','-C',str(repo),*args])
assert git('rev-parse','HEAD').decode().strip()==p['base_HEAD']
assert not git('status','--porcelain'),'Worktree/index changed; stop without overwrite'
assert read(B/'control-wake-recovery/RAW-RESULTS.json')['all_initial930_gates_pass']is True
assert read(B/'control-wake-recovery/PREFIX-COMPARISONS.json')['eligible_for_later_separately_frozen_extra_checks']is True
assert read(B/'control-wake-recovery-data-review/known-results/AUDIT.json')['independent_initial930_gates_pass']is True
assert read(B/'control-wake-recovery-data-review/fresh-results/AUDIT.json')['eligible_for_later_separately_frozen_extra_checks']is True
assert read(B/'control-wake-recovery-extras/analysis/RAW-RESULTS.json')['all_extra_guards_pass']is True
for stage in ('known930','prefix32'):
 r=read(B/'control-wake-recovery-actual-check'/('RECEIPT-'+stage+'.json'))
 assert r['all_pass']is True and r['all_reported_latencies_zero']is True
for f in ('NATIVE-RESULTS.json','ACTUAL-RESULTS.json'):assert read(B/'control-wake-factorial-guard'/f)['all_pass']is True
mpc=read(B/'control-wake-recovery-mpc/VALIDATION.json')
assert mpc['SDK_native_ARM32_ARM64_pass']is True and mpc['SDK_validator_errors']==mpc['SDK_validator_warnings']==0
assert mpc['all17IDs_order_wrapper_assets_versions_controls_presets_Output_Gain_semantics_unchanged']is True
reg=read(B/'control-wake-regression/VALIDATION.json')
assert reg['positive_nonzero_finite_exact_no_shift_or_normalization']is True and reg['no_sanitizer_error']is True
assert reg['expected_negative_message']=='FAIL Long-idle Gain wake must use current Gain before first audio sample'
assert read(B/'short-prefix-neutral-probe/execution/COMPLETE-CONTROLS.json')['all_controls_pass']is True
assert read(B/'short-prefix-neutral-probe/analysis/COMPLETE.json')['all_controls_pass']is True
assert read(B/'color-notification-control/analysis/COMPLETE.json')['all_required_analysis_controls_pass']is True
accepted=read(B.parent/'refinement-v19-2026-12-16/sleep-target-snap/provenance/ACCEPTED-RUNTIME-BASELINE.json')['unchanged_runtime_files']
assert len(accepted)==57
runtime_changes={x['path']for x in mpc['tracked_source_changes']}
assert len(runtime_changes)==3
for item in accepted:
 name=item['path'];assert sha(repo/name)==item['sha256'],name
 assert ('100755'if(repo/name).stat().st_mode&0o111 else'100644')==item['git_mode'],name
for name,item in p['sources'].items():
 assert sha(item['path'])==item['sha256'] and sha(repo/name)==item['before_sha256'],name
for name,item in p['documentation'].items():assert sha(item['path'])==item['sha256'],name
before={name:sha(repo/name)for name in p['sources']}
for name,item in {**p['sources'],**p['documentation']}.items():
 target=repo/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(Path(item['path']).read_bytes())
for name,item in {**p['sources'],**p['documentation']}.items():assert sha(repo/name)==item['sha256'],name
unchanged=[]
for item in accepted:
 name=item['path']
 if name not in runtime_changes:
  assert sha(repo/name)==item['sha256'];unchanged.append(name)
 assert ('100755'if(repo/name).stat().st_mode&0o111 else'100644')==item['git_mode'],name
assert len(unchanged)==54
subprocess.run(['/usr/bin/python3','-B',str(repo/'mpc-skin/sync_core.py'),'--check'],cwd=repo,check=True)
subprocess.run(['/usr/bin/git','-C',str(repo),'diff','--check'],check=True)
dump(HERE/'promotion/PROMOTION.json',dict(base_HEAD=p['base_HEAD'],plan_sha256=sha(PLAN),source_before_sha256=before,
 exact_source_after_sha256={n:i['sha256']for n,i in p['sources'].items()},documentation_sha256={n:i['sha256']for n,i in p['documentation'].items()},
 protected_runtime_files=57,runtime_changes=sorted(runtime_changes),other54_runtime_files_unchanged=unchanged,
 all17IDs_wrapper_assets_layout_defaults_routing_preserved=True,unreleased_versions_209_UI21_retained=True,
 generator_check_and_diff_check_pass=True,no_Git_mutation_install_restart_release_or_publication=True))
print('Applied exact 3 runtime + 1 regression files and 4 documentation files; other54 runtime files unchanged.')
