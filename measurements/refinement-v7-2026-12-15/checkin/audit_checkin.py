#!/usr/bin/env python3
"""Select completed v7 source/text evidence without copying or Git mutations."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,subprocess

HERE=Path(__file__).resolve().parent
V7=HERE.parent
STAGING=V7.parents[1]
ORIGINAL=Path('/Users/cnolet/fatstack-mpc')
BASE='e7dd745c6dbb9160630612b59e66f7f2aeb5f6fd'
TEXT_EXT={'.py','.cpp','.c','.h','.hpp','.md','.txt','.json','.csv','.log','.patch','.sha256'}
COMPLETED={'settled-controls','static-color','fatstack-static-contract','first-color-wake','unseen-actual-v027','prior-static-v027'}

def sha(data):return hashlib.sha256(data).hexdigest()
def git(*args,input=None):
 p=subprocess.run(['git','--no-optional-locks','-C',str(ORIGINAL),*args],input=input,capture_output=True)
 assert p.returncode==0,(args,p.returncode,p.stderr.decode(errors='replace'))
 return p.stdout

def main():
 assert git('rev-parse','HEAD').decode().strip()==BASE
 before_status=git('status','--porcelain=v1').decode();assert before_status=='',before_status
 tree={}
 for entry in git('ls-tree','-r','-z',BASE).split(b'\0'):
  if not entry:continue
  meta,name=entry.split(b'\t',1);mode,kind,blob=meta.split();tree[name.decode()]=(mode.decode(),blob.decode())
 arch=json.loads((V7/'architecture/HANDOFF-MANIFEST.json').read_text())
 assert arch['file_count']==388
 paths={row['path'] for row in arch['files']}
 for row in arch['files']:
  p=STAGING/row['path'];assert sha(p.read_bytes())==row['sha256'],str(p)
 paths.update(str(p.relative_to(STAGING)) for p in [V7/'architecture/HANDOFF-MANIFEST.json',V7/'architecture/FINAL-HASH-AUDIT.json'])
 excluded=Counter();excluded_examples={}
 def reject(p,reason):
  excluded[reason]+=1;excluded_examples.setdefault(reason,[])
  if len(excluded_examples[reason])<8:excluded_examples[reason].append(str(p.relative_to(STAGING)))
 def consider(p):
  if p.is_symlink():reject(p,'symlink');return
  if not p.is_file():return
  if any(x=='__pycache__' or x=='.zig-cache' or x.endswith('.dSYM') or x=='frozen-host' for x in p.parts):reject(p,'cache_dsym_or_frozen_host');return
  if p.suffix.lower() not in TEXT_EXT:reject(p,'not_curated_source_text_extension');return
  data=p.read_bytes()
  try:data.decode('utf-8')
  except UnicodeDecodeError:reject(p,'not_utf8');return
  if b'\0' in data:reject(p,'nul_binary');return
  paths.add(str(p.relative_to(STAGING)))
 for directory in sorted(COMPLETED):
  for p in sorted((V7/directory).rglob('*')):consider(p)
 # The whole candidate/project private build tree is excluded. Sanitizer
 # evidence is included only through its final curated source/text manifest.
 for p in sorted((V7/'candidate').iterdir()):
  if p.is_file():consider(p)
 consider(V7/'build-mpc.log')
 for p in sorted((STAGING/'tools').glob('*v7*.py')):consider(p)
 consider(STAGING/'docs/STATIC-CONTROLS.md')
 consider(Path(__file__))
 sanitizer_path=V7/'candidate/sanitizer/MANIFEST.json'
 assert sha(sanitizer_path.read_bytes())=='185886157f96f02a299d29682492a522af01ce508c5dbb56704ff04e8a1fb4b2'
 sanitizer=json.loads(sanitizer_path.read_text());assert len(sanitizer['files'])==23
 sanitizer_paths={row['path'] for row in sanitizer['files']}
 for row in sanitizer['files']:assert sha((STAGING/row['path']).read_bytes())==row['sha256'],row['path']
 sanitizer_paths.add(str(sanitizer_path.relative_to(STAGING)));paths.update(sanitizer_paths)
 findings=[];selected=[];unchanged=[]
 signatures={
  'private_key_pem':re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----'),
  'github_access_token':re.compile(rb'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b'),
  'openai_secret_token':re.compile(rb'\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{24,}\b'),
  'aws_access_key_id':re.compile(rb'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
  'literal_bearer_header':re.compile(rb'(?i)authorization[\x22\x27]?\s*[:=]\s*[\x22\x27]?Bearer\s+[A-Za-z0-9._~-]{20,}'),
 }
 forbidden_ext={'.wav','.bin','.npy','.npz','.nmz','.dylib','.so','.o','.a','.zip','.exe','.ll','.s','.pyc'}
 for rel in sorted(paths):
  p=STAGING/rel;assert p.is_file() and not p.is_symlink(),rel
  assert p.suffix.lower() not in forbidden_ext,rel
  assert not any(x in {'__pycache__','.zig-cache','frozen-host'} or x.endswith('.dSYM') for x in p.parts),rel
  assert not rel.startswith(str((V7/'candidate/project').relative_to(STAGING))+'/'),rel
  if rel.startswith(str((V7/'candidate/sanitizer').relative_to(STAGING))+'/'):assert rel in sanitizer_paths,rel
  data=p.read_bytes();data.decode('utf-8');assert b'\0' not in data,rel
  for label,pattern in signatures.items():
   if pattern.search(data):findings.append({'path':rel,'kind':label,'matched_content_disclosed':False})
  blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
  old=tree.get(rel)
  if old and old[1]==blob:unchanged.append(rel);continue
  entry={'path':rel,'sha256':sha(data),'bytes':len(data),'git_blob':blob,'change':'modified' if old else 'new'}
  if old:
   baseline=git('show',BASE+':'+rel);entry['base_sha256']=sha(baseline);entry['base_git_blob']=old[1]
  selected.append(entry)
 ignored=subprocess.run(['git','--no-optional-locks','-C',str(ORIGINAL),'check-ignore','--stdin'],input=('\n'.join(r['path'] for r in selected)+'\n').encode(),capture_output=True)
 assert ignored.returncode in (0,1),(ignored.returncode,ignored.stderr.decode(errors='replace'))
 assert not ignored.stdout,ignored.stdout.decode()
 assert not findings,findings
 assert git('rev-parse','HEAD').decode().strip()==BASE
 assert git('status','--porcelain=v1').decode()==before_status
 payload={'status':'PASS_FINAL_CHILD_SELECTION','base_commit':BASE,'original_repository':str(ORIGINAL),'staging_root':str(STAGING),
  'scope':'Completed v7 experiment/source/text evidence, v7 tools and STATIC-CONTROLS. Parent owns source promotion and original Git writes.',
  'files':selected,'file_count':len(selected),'total_bytes':sum(r['bytes'] for r in selected),
  'architecture_seed':{'path':str((V7/'architecture/HANDOFF-MANIFEST.json').relative_to(STAGING)),'sha256':sha((V7/'architecture/HANDOFF-MANIFEST.json').read_bytes()),'seed_file_count':388},
  'completed_experiment_directories':sorted(COMPLETED),'unchanged_base_paths_not_readded':unchanged,
  'sanitizer_seed':{'path':str(sanitizer_path.relative_to(STAGING)),'sha256':sha(sanitizer_path.read_bytes()),'seed_file_count':23},
  'pending_parent_addendum':'Parent-owned new v7 README/NEXT/release metadata, root product promotion/source/version/docs and final artifact hashes are intentionally outside this child selection.',
  'excluded_whole_trees':['measurements/refinement-v7-2026-12-15/candidate/project'],
  'excluded_policy':['all WAV/binary inputs/numpy arrays/ZIPs/libraries/compiled executables','all symlinks/caches/dSYM/frozen hosts','compiler .ll/.s intermediates','redundant architecture per-render stdout not in its frozen388-file handoff'],
  'nonarchitecture_scanned_exclusions':dict(excluded),'exclusion_examples':excluded_examples,
  'audit':{'all_selected_files_regular_UTF8_without_NUL':True,'compiled_binary_or_forbidden_path_findings':0,'credential_pattern_findings':findings,
   'credential_patterns_checked':list(signatures),'ignored_paths':[],'force_add_used':False,'original_HEAD_and_clean_status_unchanged':True,
   'operations_on_original':'Read-only rev-parse/status/ls-tree/show/check-ignore only; no index/worktree/Git configuration mutation.'},
  'copyright_notice_preservation':'Architecture seed includes full unmodified SDK MIT license/header snapshots and BSD FastApproxMath notices; no source/header license text edited.'}
 output=HERE/'SELECTED-FINAL.json';output.write_text(json.dumps(payload,indent=2)+'\n')
 print(json.dumps({'manifest':str(output),'sha256':sha(output.read_bytes()),'files':len(selected),'bytes':payload['total_bytes'],
  'modified':[r['path'] for r in selected if r['change']=='modified'],'credential_findings':len(findings),'binary_findings':0,'pending':'parent-owned new release/docs metadata only'},indent=2))

if __name__=='__main__':main()
