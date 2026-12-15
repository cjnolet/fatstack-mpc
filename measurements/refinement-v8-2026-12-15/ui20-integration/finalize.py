#!/usr/bin/env python3
"""Selective immutable UI20 source/evidence manifest; no build or test."""
from pathlib import Path
import hashlib
import importlib.util
import json

OUT=Path(__file__).resolve().parent
PROJECT=OUT/'project'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')

def main():
 assert not (OUT/'MANIFEST.json').exists()
 spec=importlib.util.spec_from_file_location('ui20_final_source_check',OUT/'menu_dso_retry.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.check_sources()
 assert json.loads((OUT/'RUN-RESULTS.json').read_text())['all_stages_pass']
 package=json.loads((OUT/'PACKAGE-VERIFIED.json').read_text());assert package['status']=='PASS' and sha(package['archive'])==package['archive_sha256']
 assert package['archive_sha256']=='e13d4c98c90fbfb8b51f018644f1f6e754524a88022862156f5f15bceae4559d'
 inputs=json.loads((OUT/'ASSEMBLY-INPUTS.json').read_text())
 for rel,h in inputs['raw_four_exact'].items():assert sha(PROJECT/rel)==h,rel
 ui=Path('/Users/cnolet/Documents/New project 2/FATSTACK-release-v0219-20261215')
 wrapper=PROJECT/'mpc-skin/plugins/Fatstack/src/Fatstack.cpp';assert wrapper.read_text().replace('info.version = 220;','info.version = 219;')==(ui/'mpc-skin/plugins/Fatstack/src/Fatstack.cpp').read_text()
 pngs=list((PROJECT/'mpc-skin/plugins/Fatstack/skins').glob('*.png'));assert len(pngs)==29
 for p in pngs:assert p.read_bytes()==(ui/'mpc-skin/plugins/Fatstack/skins'/p.name).read_bytes()
 exact=['mpc-skin/build_skin.py','mpc-skin/CORE-SYNC.json','mpc-skin/plugins/Fatstack/src/Fatstack.cpp','mpc-skin/plugins/Fatstack/src/FatstackCore.h','mpc-skin/plugins/Fatstack/plugin.json',
  'mpc-skin/README.md','mpc-skin/plugins/Fatstack/README.md','mpc-skin/UI-LAYOUT.md','mpc-skin/CORE-SHARING.md','mpc-skin/INTEGRATION.md','docs/USER_GUIDE.md']
 exact += ['mpc-skin/tests/'+n for n in ['core_parity.cpp','meter_aware_host.py','meter_notifications.cpp','oversampling_menu_host.cpp','run_menu_checks.py','skin_regressions.py']]
 exact += [str(p.relative_to(PROJECT)) for p in (PROJECT/'mpc-skin/plugins/Fatstack/skins').iterdir() if p.is_file()]
 exact += [str(p.relative_to(PROJECT)) for p in (PROJECT/'mpc-skin/tests/fixtures').rglob('*') if p.is_file()]
 dump(OUT/'PROMOTION-PATHS.json',{'destination_base':'Root-owned clean branch at3f1fe19 or its descendant; no child Git action.',
  'exact_copy_from_project':[{'path':p,'sha256':sha(PROJECT/p)} for p in sorted(exact)],
  'preserve_root_exact':inputs['raw_four_exact'],
  'same_existing_root_files':['mpc-skin/sync_core.py','mpc-skin/plugins/Fatstack/src/FastApproxMath.h','mpc-skin/plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt','mpc-skin/plugins/Fatstack/Content/LICENSE.txt','LICENSE'],
  'merge_docs_from_project':['README.md','docs/BUILD.md'],
  'preserve_newest_root_research_docs':['docs/REFERENCE-MATCHING-POLICY.md','docs/STATIC-CONTROLS.md','docs/MODEL-V2.md','docs/COMPARISON.md','desktop/README.md'],
  'evidence_only':'Other project/baselines and parent scripts/logs/reports remain contained integration evidence, not live production plugin files.',
  'no_copy':'Do not copy historical root206 sources/desktop adapters/publication claims, build/dist directories, compiled legacy controls or local ZIP into live source paths.'})
 pre=json.loads((OUT/'CONTAINMENT-SNAPSHOT.json').read_text())['code_assets_baselines']
 approved_png={str((PROJECT/name).relative_to(OUT)) for name in pre if not name.startswith('/') and name.endswith('.png')}
 allowed={'.py','.cpp','.h','.json','.md','.patch','.log','.txt','.csv'};selected=[]
 for p in sorted(OUT.rglob('*')):
  if not p.is_file() or p.is_symlink():continue
  rel=p.relative_to(OUT)
  if any(x in ['__pycache__','build','dist','cache','packages','build-baselines'] or x.endswith('.dSYM') for x in rel.parts):continue
  if p.suffix=='.png':
   if str(rel) not in approved_png:continue
  elif p.suffix not in allowed and p.name!='LICENSE':continue
  else:p.read_text()
  selected.append({'path':str(rel),'sha256':sha(p),'bytes':p.stat().st_size})
 dump(OUT/'MANIFEST.json',{'scope':'Selective source/text and approved PNG evidence; copy manifest and final audit separately. No binaries/audio/ZIPs/arrays/debug bundles/caches/symlinks.',
  'files':selected,'count':len(selected),'bytes':sum(r['bytes'] for r in selected)})
 for row in selected:assert sha(OUT/row['path'])==row['sha256']
 dump(OUT/'FINAL-HASH-AUDIT.json',{'production_and_raw_source_unchanged_during_validation':True,'all29_UI19_PNGs_exact':True,'wrapper_only_version_change_from_UI19':True,
  'test_only_additive_changes_verified':['Separate same-core audio baseline','SDK visibility flags','ASan-only DSO fixture retention'],
  'all_required_checks_pass':True,'package_sha256':package['archive_sha256'],'package_bytes':package['archive_bytes'],
  'manifest_sha256':sha(OUT/'MANIFEST.json'),'report_sha256':sha(OUT/'REPORT.md'),'promotion_paths_sha256':sha(OUT/'PROMOTION-PATHS.json'),
  'source_evidence_count':len(selected),'source_evidence_bytes':sum(r['bytes'] for r in selected),'no_original_Git_device_or_publication_mutation':True})
 print(json.dumps({p.name:sha(p) for p in [OUT/'MANIFEST.json',OUT/'FINAL-HASH-AUDIT.json',OUT/'PROMOTION-PATHS.json',OUT/'REPORT.md']},indent=2));print('files',len(selected),'bytes',sum(r['bytes'] for r in selected))

if __name__=='__main__':main()
