from pathlib import Path
import gzip,hashlib,json,subprocess
repo=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
c=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-v21-checkpoint-control-20261216')
plan=json.loads((c/'COPY-AND-STAGE-PLAN.json').read_bytes());expected=plan['expected_changed_blob_sha256'];portable=plan['portable_rows']
def sha(d):return hashlib.sha256(d).hexdigest()
def git(*a):return subprocess.check_output(['/usr/bin/git','-C',str(repo),*a])
def entries():
 d={}
 for s in git('ls-files','--stage','-z').split(b'\0'):
  if not s:continue
  inf,n=s.split(b'\t',1);mode,oid,stage=inf.decode().split();assert stage=='0';d[n.decode()]=(mode,oid)
 return d
def head():
 d={}
 for s in git('ls-tree','-rz','--full-tree','HEAD').split(b'\0'):
  if not s:continue
  inf,n=s.split(b'\t',1);mode,kind,oid=inf.decode().split();assert kind=='blob';d[n.decode()]=(mode,oid)
 return d
assert git('rev-parse','HEAD').decode().strip()==plan['base_HEAD']
assert git('diff','--name-only')==b''
idx=entries();old=head();assert not(set(old)-set(idx))
changed={n for n,x in idx.items() if old.get(n)!=x};assert changed==set(expected),(changed^set(expected))
assert all(n=='README.md' or n.startswith(plan['prefix']) for n in changed)
assert all(idx[n]==old[n] for n in old if n!='README.md')
for n,x in idx.items():
 assert x[0] in {'100644','100755'}
 if n in old:assert x[0]==old[n][0]
 else:assert x[0]=='100644'
for n,h in plan['protected_accepted_H2_source'].items():assert sha((repo/n).read_bytes())==h
magic=(b'RIFF',b'RIFX',b'RF64',b'\x93NUMPY',b'PK\x03\x04',b'\x7fELF',b'MZ',b'!<arch>\n',b'\xfe\xed\xfa\xce',b'\xce\xfa\xed\xfe',b'\xfe\xed\xfa\xcf',b'\xcf\xfa\xed\xfe',b'\xca\xfe\xba\xbe',b'\xbe\xba\xfe\xca')
textsuffix={'.json','.md','.py','.cpp','.cc','.c','.h','.hpp','.mm','.m','.patch','.diff','.txt','.log','.yaml','.yml','.xml','.cmake','.toml','.sh'}
batch=subprocess.Popen(['/usr/bin/git','-C',str(repo),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE);rows=[]
try:
 for n in sorted(idx):
  mode,oid=idx[n];batch.stdin.write((oid+'\n').encode());batch.stdin.flush();parts=batch.stdout.readline().decode().split();assert parts[0]==oid and parts[1]=='blob';size=int(parts[2]);hasher=hashlib.sha256();chunks=[];remaining=size
  while remaining:
   d=batch.stdout.read(min(1<<20,remaining));assert d;remaining-=len(d);hasher.update(d)
   if n in expected:chunks.append(d)
  assert batch.stdout.read(1)==b'\n';digest=hasher.hexdigest()
  if n in expected:
   assert size<=plan['MAX_new_blob_bytes'] and digest==expected[n],n
   data=b''.join(chunks);logical=gzip.decompress(data) if n.endswith('.gz') else data;lname=n.removesuffix('.gz');path=Path(lname)
   assert not any(logical.startswith(x) for x in magic) and b'\0'not in logical,n
   assert path.suffix.lower() in textsuffix or path.name in {'LICENSE','CMakeLists.txt','.gitignore','flags.make'},n
   text=logical.decode('utf-8')
   if path.suffix.lower()=='.json':json.loads(logical)
   if n in portable:
    r=portable[n];assert len(data)==r['archived_bytes'];assert sha(logical)==r['logical_source_sha256'] and len(logical)==r['logical_source_bytes'],n
    if r['encoding']=='deterministic-gzip':assert data==gzip.compress(logical,compresslevel=9,mtime=0) and sha(logical)==r['source_sha256'],n
    else:assert sha(data)==r['source_sha256'] and len(data)==r['source_bytes'],n
    lines=text.splitlines();force=path.suffix.lower()in{'.patch','.diff','.log'}or '\r'in text or any(x.endswith((' ','\t'))for x in lines)or bool(lines and lines[-1]=='')or len(logical)>=262144
    assert not force or n.endswith('.gz'),n
   if n in {x['canonical_path'] for x in plan['inventory_storage'].values()}:
    r=next(x for x in plan['inventory_storage'].values()if x['canonical_path']==n)
    assert sha(logical)==r['logical_sha256'] and sha(data)==r['physical_sha256']
    if r['encoding']=='deterministic-gzip':assert data==gzip.compress(logical,compresslevel=9,mtime=0)
  rows.append({'path':n,'mode':mode,'git_blob_oid':oid,'bytes':size,'sha256':digest,'changed':n in changed})
 batch.stdin.close();assert batch.wait()==0
finally:
 if batch.poll()is None:batch.kill();batch.wait()
assert entries()==idx and head()==old
q=subprocess.run(['/usr/bin/git','-C',str(repo),'diff','--cached','--check'],capture_output=True);(c/'CACHED-WHITESPACE-CHECK.log').write_bytes(q.stdout+q.stderr);assert q.returncode==0
assert entries()==idx and git('diff','--name-only')==b''
result={'status':'PASS_ALL_INDEX_BLOBS_AND_RESEARCH_ONLY_ALLOWLIST','base_HEAD':plan['base_HEAD'],'audit_script_sha256':sha(Path(__file__).read_bytes()),'copy_plan_sha256':sha((c/'COPY-AND-STAGE-PLAN.json').read_bytes()),'index_entries':len(rows),'changed_paths':len(changed),'all_index_blobs_read':True,'all_other_HEAD_entries_exact':True,'all_prior_V17_V18_V19_V20_evidence_unchanged':True,'accepted_H2_runtime_source_unchanged':plan['protected_accepted_H2_source'],'all_new_text_and_exact_gzip_logical_hash_checks_pass':True,'no_PCM_plugins_assets_objects_or_oversized_new_blobs':True,'cached_whitespace_check_exit':q.returncode,'no_H3_promotion_or_Git_mutation_by_auditor':True,'rows':rows}
with (c/'INDEX-AUDIT.json').open('x')as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
