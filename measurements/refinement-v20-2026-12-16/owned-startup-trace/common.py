#!/usr/bin/env python3
"""Owned trace source/metadata gates. No NumPy, PCM, compiler or DSP import."""
from pathlib import Path
import argparse,hashlib,importlib.metadata,json,platform,struct,subprocess,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
BRIDGE_SHA='cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9'
RATE=44100
FRAMES=639674
PREFIX=BEGIN=353024
END=357434
ROWS=4410
COLUMNS=76
REPEATS=('A','B')
MODES=('off','on')
TIMEOUT=1200
SENTINEL=0x7ff8a0b1c2d3e4f5

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb')as stream:
  for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
 return h.hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(path,data):
 with Path(path).open('x')as stream:stream.write(json.dumps(data,indent=2,allow_nan=False)+'\n')
def verify(pins):
 for path,digest in pins.items():assert sha(path)==digest,path
def word(x):return struct.pack('<f',x).hex()
def plan():return read(OUT/'TRACE-PLAN.json')
def ref(name):return read(OUT/'REFERENCES.json')[name]
def validate_plan():
 p=plan();assert(p['rate'],p['frames'],p['block'],p['warmup_cycles'],p['prefix'],p['trace_window'])==(RATE,FRAMES,128,0,PREFIX,[BEGIN,END])
 assert p['repeats']==list(REPEATS)and p['modes']==list(MODES)and len(p['cases'])==8
 assert len({r['name']for r in p['cases']})==8
 for row in p['cases']:
  assert sha(row['source_plan'])==row['source_plan_sha256']
  old=next(r for r in read(row['source_plan'])['cases']if r['name']==row['name'])
  for name in ('initial','event_frames','event_values'):assert row[name]==old[name]
  assert len(row['event_frames'])==len(row['event_values'])==11
  assert all(len(v)==4 for v in row['event_values'])and len(row['initial'])==4
  assert sha(row['native_receipt'])==row['native_receipt_sha256']
  inherited=read(row['native_receipt']);assert inherited['all_pass']is True
  for repeat in REPEATS:
   cache=row['cache_by_repeat'][repeat]
   assert inherited['output_inventory'][cache['path']]==cache['sha256']
 assert sha(OUT/'canonical209/model.cpp')==RAW_SHA and sha(OUT/'canonical209/bridge.cpp')==BRIDGE_SHA
 return p

def python_runtime_check():
 metadata=ref('python_runtime');assert sha(metadata['path'])==metadata['sha256']
 r=read(metadata['path']);verify(r['files'])
 identity={'executable':str(Path(sys.executable).resolve()),'version':sys.version,'machine':platform.machine(),
  'pointer_bits':struct.calcsize('P')*8,'numpy_version':importlib.metadata.version('numpy'),'scipy_version':importlib.metadata.version('scipy')}
 assert identity==r['identity']
 for folder,expected in r['package_file_sets'].items():
  actual=sorted(str(p.resolve())for p in Path(folder).rglob('*')if p.is_file()and'__pycache__'not in p.parts and p.suffix!='.pyc')
  assert actual==expected,folder
 assert not sys.flags.optimize
 return identity

def protected(name):
 return not name.endswith('.md')and(name.startswith('plugins/Fatstack/')or name.startswith('desktop/')or name.startswith('mpc-skin/plugins/Fatstack/')or name in{'mpc-skin/build_skin.py','mpc-skin/sync_core.py','mpc-skin/CORE-SYNC.json'})
def git(*args):return subprocess.check_output(['/usr/bin/git','-C',str(CANONICAL),*args])
def runtime_check(expected_head):
 baseline=ref('accepted_runtime_baseline');assert sha(baseline['path'])==baseline['sha256']
 old=read(baseline['path']);rows={r['path']:r for r in old['unchanged_runtime_files']};assert len(rows)==57
 head=git('rev-parse','HEAD').decode().strip();assert head==expected_head
 current={}
 for item in git('ls-tree','-rz','HEAD').split(b'\0'):
  if not item:continue
  meta,name=item.split(b'\t',1);name=name.decode();mode,kind,oid=meta.decode().split()
  if protected(name):assert kind=='blob';current[name]=(mode,oid)
 assert set(current)==set(rows)
 assert {p for p in git('ls-files','-z').decode().split('\0')if p and protected(p)}==set(rows)
 for name,row in rows.items():
  p=CANONICAL/name;assert current[name]==(row['git_mode'],row['git_blob_oid'])
  assert p.is_file()and not p.is_symlink()and sha(p)==row['sha256']
  assert('100755'if p.stat().st_mode&0o111 else'100644')==row['git_mode']
 return dict(observed_head=head,all57_current_committed_worktree_bytes_modes_and_set_exact=True)

def source_check():
 f=read(OUT/'SOURCE-FROZEN.json');verify(f['files'])
 validate_plan();runtime_check(f['canonical_head']);python_runtime_check()
 return f

def go(stage):
 f=source_check();a=read(OUT/('ROOT-GO-'+stage+'.json'))
 assert a['stage']==stage and a['authorized']is True
 assert a['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
 if stage in('render','export'):
  assert a['compiled_receipt_sha256']==sha(OUT/'COMPILE-instrumented.json')
 if stage=='export':
  assert a['render_receipt_sha256']==sha(OUT/'RECEIPT-render.json')
  r=read(OUT/'RECEIPT-render.json');verify(r['files'])
  assert r['all16_trace_ON_fullrecord_cache_words_exact']is True
  assert r['all16_trace_OFF_fullrecord_cache_words_exact']is True
  assert r['all_trace_sentinel_shape_control_checks_pass']is True
  assert r['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
  assert r['compiled_receipt_sha256']==sha(OUT/'COMPILE-instrumented.json')
 return f,a

def model_lock():
 r=read(OUT/'COMPILE-instrumented.json');assert r['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
 assert r['source_file']==str(OUT/'instrumented/model.cpp')and r['bridge_file']==str(OUT/'instrumented/bridge.cpp')
 assert r['library_file']==str(OUT/'instrumented/render.dylib')and r['log_file']==str(OUT/'compile-instrumented.log')
 assert r['model_key']=='instrumented'and r['returncode']==0 and r['compiled_before_any_load_or_audio']is True
 assert r['command']==read(OUT/'BUILD-COMMANDS.json')['commands']['instrumented']
 for key in('source','bridge','library','log'):assert sha(r[key+'_file'])==r[key+'_sha256']
 return r

def freeze():
 assert not(OUT/'SOURCE-FROZEN.json').exists()and not(OUT/'renders').exists()
 assert not list(OUT.glob('*/render.dylib'))
 a=read(OUT/'ROOT-SOURCE-GO.json');assert a['source_preparation_sha256']==sha(OUT/'SOURCE-PREPARATION.json')
 assert a['independent_source_review_passed']is True and a['freeze_only_no_build_load_audio']is True
 review=a['independent_source_review'];assert sha(review['path'])==review['sha256']
 prepared=read(OUT/'SOURCE-PREPARATION.json');verify(prepared['files'])
 validate_plan();refs=read(OUT/'REFERENCES.json');verify(refs['source_plan_files']);verify(refs['toolchain_files'])
 for key in('artifact_lock','python_runtime','accepted_runtime_baseline','accepted_native_bridge','accepted_canonical_source'):
  assert sha(refs[key]['path'])==refs[key]['sha256']
 runtime=runtime_check(a['canonical_head']);python_runtime_check()
 files=dict(prepared['files']);files[str(OUT/'SOURCE-PREPARATION.json')]=sha(OUT/'SOURCE-PREPARATION.json')
 files[str(OUT/'ROOT-SOURCE-GO.json')]=sha(OUT/'ROOT-SOURCE-GO.json');files[review['path']]=review['sha256']
 files.update(refs['toolchain_files']);files.update(refs['source_plan_files'])
 for key in('artifact_lock','python_runtime','accepted_runtime_baseline','accepted_native_bridge','accepted_canonical_source'):
  files[refs[key]['path']]=refs[key]['sha256']
 dump(OUT/'SOURCE-FROZEN.json',dict(status='ROOT_REVIEWED_OWNED_TRACE_SOURCE_BEFORE_BUILD_OR_AUDIO',files=files,
  canonical_head=a['canonical_head'],runtime_audit=runtime,root_GO_sha256=sha(OUT/'ROOT-SOURCE-GO.json'),
  independent_review=review,one_owned_instrumentation_graph=True,no_reference_execution_or_introspection=True,
  fixed_ON_records=16,fixed_OFF_controls=16))
 print(sha(OUT/'SOURCE-FROZEN.json'))



def expected_timing(case):
 """Fixed integer bridge/callback<=64 chunk coordinates, not DSP predictions."""
 rows=[];offset=event=0;events=case['event_frames']
 while offset<FRAMES:
  while event<len(events)and events[event]==offset:event+=1
  end=min(offset+128,FRAMES)
  if event<len(events):end=min(end,events[event])
  assert end>offset
  for chunk in range(offset,end,64):
   count=min(64,end-chunk)
   for frame in range(max(BEGIN,chunk),min(END,chunk+count)):
    rows.append((frame,offset,end-offset,chunk,count,frame-chunk))
  offset=end
 assert len(rows)==ROWS and event==11
 return rows

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('freeze',));args=parser.parse_args();freeze()
