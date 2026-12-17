from pathlib import Path
import hashlib,json,gzip,subprocess,os
repo=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
base=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build')
v=base/'fatstack-mpc/measurements/refinement-v21-2026-12-16'
a=base/'fatstack-v21-portable-checkpoint-20261216';c=base/'fatstack-v21-checkpoint-control-20261216';prefix='measurements/refinement-v21-2026-12-16/'
expected_head='74a41459e2fe61e1b23364b6e621b45af96271ea'
protected={'plugins/Fatstack/src/Fatstack.cpp':'677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6','mpc-skin/plugins/Fatstack/src/FatstackCore.h':'b8d758ef954c40d65d143b772231b857eab9a59d6d78f8ef2abc92af553c0f88','mpc-skin/CORE-SYNC.json':'5a4158df576e4b15e02f187dbb9af7857eb84074388428172e4589fcac268e08','mpc-skin/tests/core_parity.cpp':'99da402ad251749938e8612ed009711125c6e80341a9a21e50cceb56d34cbc3a'}
def sha(b):return hashlib.sha256(b).hexdigest()
def git(*args,**kw):return subprocess.check_output(['/usr/bin/git','-C',str(repo),*args],**kw)
def dump(p,x):
 with p.open('x') as f:json.dump(x,f,indent=2);f.write('\n')
assert git('rev-parse','HEAD').decode().strip()==expected_head
assert git('status','--porcelain=v1')==b''
assert not(repo/prefix).exists()
for name,h in protected.items():assert sha((repo/name).read_bytes())==h
assert sha((repo/'README.md').read_bytes())=='f125df386f45ee9007e9899db7ce7b62be1d99dbcea23f3b5af614fbe255b8a5'
manifest=json.loads((a/'ARCHIVE-MANIFEST.json').read_bytes());collection=json.loads((a/'COLLECTION-RECEIPT.json').read_bytes());assert collection['all_pass']
assert collection['manifest_sha256']==sha((a/'ARCHIVE-MANIFEST.json').read_bytes())
assert collection['retained_inventory_sha256']==sha((a/'RETAINED-LOCAL.json').read_bytes())
files={};physical_rows={}
for row in manifest['portable']:
 name=prefix+row['archived_relative'];assert name not in files
 data=(a/row['archived_relative']).read_bytes();assert sha(data)==row['archived_sha256']
 files[name]=data;physical_rows[name]=row
storage={}
for n in ['ARCHIVE-MANIFEST.json','RETAINED-LOCAL.json','COLLECTION-RECEIPT.json']:
 logical=(a/n).read_bytes();compressed=len(logical)>=262144
 physical=n+'.gz'if compressed else n;data=gzip.compress(logical,compresslevel=9,mtime=0)if compressed else logical
 name=prefix+physical;assert name not in files;files[name]=data
 storage[n]={'canonical_path':name,'logical_sha256':sha(logical),'physical_sha256':sha(data),'logical_bytes':len(logical),'physical_bytes':len(data),'encoding':'deterministic-gzip'if compressed else'source-bytes'}
for n in ['README.md','H3-AUDIO-RESULTS.md']:
 name=prefix+n;assert name not in files;files[name]=(v/n).read_bytes()
files['README.md']=(c/'README-root.md').read_bytes()
for name,data in files.items():
 assert len(data)<=5*1024*1024,(name,len(data))
 if name!='README.md':assert not(repo/name).exists(),name
for name,data in files.items():
 p=repo/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
 if name!='README.md':os.chmod(p,0o644)
git('add','-f','--pathspec-from-file=-','--pathspec-file-nul',input=b''.join(n.encode()+b'\0' for n in sorted(files)))
for name,h in protected.items():assert sha((repo/name).read_bytes())==h
plan={'base_HEAD':expected_head,'repo':str(repo),'archive':str(a),'prefix':prefix,'expected_changed_blob_sha256':{n:sha(b) for n,b in files.items()},'portable_rows':physical_rows,'inventory_storage':storage,'protected_accepted_H2_source':protected,'no_H3_runtime_promotion':True,'all_other_paths_must_remain_HEAD_exact':True,'new_metadata_mode':'100644','MAX_new_blob_bytes':5*1024*1024}
dump(c/'COPY-AND-STAGE-PLAN.json',plan)
print(json.dumps({'staged_payload_docs_inventory_paths':len(files),'portable_payload_bytes':sum(len(b)for b in files.values()),'inventory_storage':storage,'H2_source_preserved':True},indent=2))
