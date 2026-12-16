#!/usr/bin/env python3
"""Closeout-only read audit. Writes recommendations beside immutable evidence."""
from pathlib import Path
import collections,hashlib,json,subprocess,zipfile
OUT=Path(__file__).resolve().parent
STAGING=OUT.parents[2]
EVIDENCE=OUT.parent/'gain-ui21'
TESTED=EVIDENCE/'project'
LIVE=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=LIVE)
def dump(name,value):(OUT/name).write_text(json.dumps(value,indent=2)+'\n')
def main():
 head=git('rev-parse','HEAD').decode().strip()
 promotion=json.loads((EVIDENCE/'PROMOTION-PATHS.json').read_text())
 checkpoint=json.loads((EVIDENCE/'CHECKPOINT-MANIFEST.json').read_text())
 frozen=json.loads((EVIDENCE/'SOURCE-FROZEN-BEFORE.json').read_text())
 rows=[]
 for entry in promotion['exact_changed_mpc_source_asset_files']:
  rel=entry['path'];p=TESTED/rel;q=LIVE/rel
  probe=subprocess.run(['git','show',head+':'+rel],cwd=LIVE,capture_output=True)
  base_sha=hashlib.sha256(probe.stdout).hexdigest() if probe.returncode==0 else None
  rows.append({'path':rel,'tested_sha_matches_manifest':sha(p)==entry['sha256'],
   'working_tree_exists':q.is_file(),'working_tree_matches_tested':q.is_file() and sha(q)==sha(p),
   'committed_baseline_exists':probe.returncode==0,'committed_baseline_sha256':base_sha,
   'manifest_base_UI20_sha256':entry['base_UI20_sha256'],
   'committed_baseline_matches_staging_base':base_sha==entry['base_UI20_sha256']})
 prereq=[]
 for key in ['root_helper_must_already_match','root_canonical_raw_must_match']:
  e=promotion[key];q=LIVE/e['path'];prereq.append({'key':key,**e,'working_tree_exists':q.is_file(),'working_tree_matches':q.is_file() and sha(q)==e['sha256']})
 cp=checkpoint['source_text_and_changed_assets']
 bad=[rel for rel,h in cp.items() if not (EVIDENCE/rel).is_file() or sha(EVIDENCE/rel)!=h]
 frozen_bad=[str(p) for p,h in frozen['files'].items() if sha(Path(p))!=h]
 package=json.loads((EVIDENCE/'PACKAGE-VERIFIED.json').read_text())
 with zipfile.ZipFile(package['archive']) as z:
  members={name:hashlib.sha256(z.read(name)).hexdigest() for name in z.namelist()}
 tracked=git('ls-tree','-r','--name-only',head,'--','mpc-skin').decode().splitlines()
 selected={x['path'] for x in rows}
 absent=[rel for rel in tracked if not(TESTED/rel).is_file()]
 inherited_doc_diff=[]
 for rel in tracked:
  p=TESTED/rel
  if not p.is_file() or rel in selected:continue
  original=git('show',head+':'+rel)
  if hashlib.sha256(original).hexdigest()!=sha(p):inherited_doc_diff.append(rel)
 h2=OUT.parent/'gain-parameter-candidate/project'
 h2_desktop={rel:sha(LIVE/rel)==sha(h2/rel) for rel in ['desktop/PluginProcessor.cpp','desktop/CMakeLists.txt']}
 report={'task_baseline_commit':head,'working_tree_status_read_only':git('status','--short').decode(),
  'promotion_manifest':{'file_sha256':sha(EVIDENCE/'PROMOTION-PATHS.json'),'keys':list(promotion),'live_mpc_path_count':len(rows),'unique_live_paths_including_two_prerequisites':len(selected|{x['path'] for x in prereq}),'merge_docs_entries':len(promotion['merge_docs']),'no_copy_entries':len(promotion['no_copy'])},
  'checkpoint_manifest':{'file_sha256':sha(EVIDENCE/'CHECKPOINT-MANIFEST.json'),'keys':list(checkpoint),'path_count':len(cp),'project_path_count':sum(x.startswith('project/') for x in cp),'research_path_count':sum(not x.startswith('project/') for x in cp),'changed_or_missing':bad},
  'source_freeze':{'path_count':len(frozen['files']),'changed_or_missing':frozen_bad},
  'promotion_paths':rows,'prerequisites':prereq,'preserved_H2_desktop_matches':h2_desktop,
  'committed_baseline_counts':{'modified_existing':sum(x['committed_baseline_exists'] for x in rows),'new_paths':sum(not x['committed_baseline_exists'] for x in rows),'staging_vs_Git_base_differences':[x['path'] for x in rows if not x['committed_baseline_matches_staging_base']]},
  'contained_source_is_not_complete_checkout':{'baseline_mpc_tracked_count':len(tracked),'not_carried_count':len(absent),'action':'Copy the explicit promotion paths; do not delete uncopied historical files or bulk-replace root docs.','unlisted_inherited_text_differences':inherited_doc_diff},
  'package':{'sha256':sha(Path(package['archive'])),'sha_matches_manifest':sha(Path(package['archive']))==package['sha256'],'members':len(members),'members_match':members==package['members']},
  'scope':'Only read tools against Git, candidates, artifacts and immutable manifests. Recommendations and this audit are written outside them.'}
 assert git('rev-parse','HEAD').decode().strip()==head
 dump('AUDIT.json',report)
 print(json.dumps({'baseline_commit':head,'all20_working_paths_match_tested':all(x['working_tree_matches_tested'] for x in rows),'prerequisites_match':all(x['working_tree_matches'] for x in prereq),'all_H2_desktop_matches':all(h2_desktop.values()),'checkpoint_paths':len(cp),'checkpoint_bad':bad,'source_freeze_bad':frozen_bad,'staging_Git_base_difference':report['committed_baseline_counts']['staging_vs_Git_base_differences'],'package_verified':report['package']['members_match']},indent=2))
if __name__=='__main__':main()
