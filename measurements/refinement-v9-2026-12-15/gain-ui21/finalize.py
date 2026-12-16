#!/usr/bin/env python3
"""Validate final containment and select source/text evidence for root review."""
from pathlib import Path
import hashlib,json,subprocess
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
PROJECT=OUT/'project'
UI20=ROOT/'measurements/refinement-v8-2026-12-15/ui20-integration/project'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(n,x):(OUT/n).write_text(json.dumps(x,indent=2)+'\n')
def main():
 frozen=json.loads((OUT/'SOURCE-FROZEN-BEFORE.json').read_text())['files']
 assert all(sha(Path(p))==h for p,h in frozen.items())
 integration=json.loads((OUT/'RESULTS.json').read_text());assert integration['approved_integration_stages_pass']
 for folder in ['core-checks','plugin-hosts','menu-checks']:
  assert json.loads((OUT/folder/'results.json').read_text())['status']=='PASS'
 assert all(json.loads((OUT/'LAYOUT-AUDIT.json').read_text())['gates'].values())
 state=json.loads((OUT/'state-tests/attempt2/RESULTS.json').read_text());assert state['status']=='PASS' and state['frozen_inputs_unchanged']
 assert json.loads((OUT/'state-tests/unfused-supplement/RESULTS.json').read_text())['status']=='PASS'
 package=json.loads((OUT/'PACKAGE-VERIFIED.json').read_text());assert package['all_members_byte_exact_expected'] and package['frozen_inputs_unchanged']
 for name in ['native-results.json','sanitized-results.json']:
  assert json.loads((OUT/'state-tests/attempt2'/name).read_text())['failures']==0
 # Root subsequently committed the unchanged donor layout; record that fact
 # separately without altering historical pretest assembly/source freezes.
 assembly=json.loads((OUT/'ASSEMBLY.json').read_text());donor=Path(assembly['layout_checkout'])
 commit='07839e23e3720a9cfef8b4f24d22d90377c93a11'
 verified={}
 for rel,h in assembly['layout9exact_snapshot_before_preview_range_update'].items():
  content=subprocess.check_output(['git','show',commit+':'+rel],cwd=donor)
  assert hashlib.sha256(content).hexdigest()==h and sha(donor/rel)==h;verified[rel]=h
 clean=subprocess.check_output(['git','status','--porcelain'],cwd=donor,text=True)=='';assert clean
 dump('DONOR-COMMIT-PROVENANCE.json',{'posttest_root_commit':commit,'branch':'codex/ui-gain-left','same9_pretest_bytes_verified':verified,'checkout_clean':clean,'pretest_freeze_not_changed':True,'no_Git_mutation_by_this_agent':True})
 changed=[]
 for p in (PROJECT/'mpc-skin').rglob('*'):
  if not p.is_file() or any(n in p.parts for n in ['build','__pycache__']):continue
  if p.name in ['host_sim_meter_aware','host_sim_meter_aware.cpp','mix-regression-preview.png']:continue
  rel=str(p.relative_to(PROJECT));prior=UI20/rel
  if not prior.is_file() or sha(prior)!=sha(p):changed.append({'path':rel,'sha256':sha(p),'base_UI20_sha256':sha(prior) if prior.is_file() else None})
 helper=PROJECT/'plugins/Fatstack/src/FloatGainMapping.h'
 raw=PROJECT/'plugins/Fatstack/src/Fatstack.cpp'
 assert sha(raw)=='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
 assert sha(helper)=='04ab6e7f012c8677919fbc17dac1b23def030954ed98313dda9c5cd18d37a54c'
 source=PROJECT/'mpc-skin/plugins/Fatstack/src'
 assert sha(source/'FloatGainMapping.h')==sha(helper)
 artifact=PROJECT/'mpc-skin/plugins/Fatstack/build'
 binaries=[artifact/'native/fatstack.dylib',artifact/'FreqHeads - VST - Fatstack/VST/fatstack-arm32.so',artifact/'FreqHeads - VST - Fatstack/VST/fatstack-arm64.so']
 asset_changes=[p.name for p in (PROJECT/'mpc-skin/plugins/Fatstack/skins').glob('*.png') if sha(p)!=sha(UI20/'mpc-skin/plugins/Fatstack/skins'/p.name)]
 assert asset_changes==['artwork-background.png']
 dump('FINAL-HASH-AUDIT.json',{'all_source_freeze_inputs_unchanged':True,'frozen_input_count':len(frozen),'raw_source_sha256':sha(raw),'shared_helper_sha256':sha(helper),'wrapper_sha256':sha(source/'Fatstack.cpp'),'changed_skin_PNGs':asset_changes,'other28_skin_PNGs_exact_UI20':True,'local_artifacts':{str(p.relative_to(PROJECT)):sha(p) for p in binaries},'no_installation_publication_Git_or_original_checkout_changes':True})
 dump('PROMOTION-PATHS.json',{'exact_changed_mpc_source_asset_files':sorted(changed,key=lambda r:r['path']),
  'root_helper_must_already_match':{'path':'plugins/Fatstack/src/FloatGainMapping.h','sha256':sha(helper)},
  'root_canonical_raw_must_match':{'path':'plugins/Fatstack/src/Fatstack.cpp','sha256':sha(raw)},
  'merge_docs':['docs/USER_GUIDE.md: Gain range −36..+36, main/QLink order; preserve newer root content.','Historical UI20 README/CORE-SHARING/BUILD/INTEGRATION wording in the contained project must be rewritten by root for final common-core status; do not overwrite newer root docs from prototype.'],
  'preserve_root_H2_desktop':'Never copy the range-only project/desktop over the separately tested H2 adapter. Root owns desktop integration and publication.',
  'no_copy':['build/dist/cache directories','compiled hosts/libraries and host WAVs','generated host_sim_meter_aware.cpp','unchanged historical snapshots as live source'],
  'local_only_not_promoted_or_installed':True})
 evidence={}
 for p in OUT.rglob('*'):
  if not p.is_file() or p.is_symlink() or p.name=='CHECKPOINT-MANIFEST.json':continue
  rel=p.relative_to(OUT)
  if any(n in rel.parts for n in ['cache','build','build-mac','__pycache__']):continue
  if str(rel).startswith('project/'):
   live=str(p.relative_to(PROJECT))
   if live not in {x['path'] for x in changed} and live not in ['plugins/Fatstack/src/Fatstack.cpp','plugins/Fatstack/src/FloatGainMapping.h','plugins/Fatstack/plugin.json','docs/USER_GUIDE.md']:continue
  elif p.suffix not in ['.cpp','.py','.json','.jsonl','.md','.log','.inc']:continue
  evidence[str(rel)]=sha(p)
 dump('CHECKPOINT-MANIFEST.json',{'source_text_and_changed_assets':dict(sorted(evidence.items())),'local_artifacts_are_hashes_only':True,'source_freeze_unchanged':True,'generic_host_failure_retained':True,'earlier_rawSDK_nearzero_failure_remains_in_separate_closed_study':True})
 print(json.dumps({'checkpoint_manifest_sha256':sha(OUT/'CHECKPOINT-MANIFEST.json'),'changed_live_mpc_files':len(changed),'evidence_files':len(evidence),'raw_source_sha256':sha(raw),'native_wrapper_sha256':sha(binaries[0])},indent=2))
if __name__=='__main__':main()
