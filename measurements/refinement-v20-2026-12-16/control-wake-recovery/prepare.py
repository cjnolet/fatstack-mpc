#!/usr/bin/env python3
"""Source/metadata helpers. No numerical or DSP imports; freeze requires Root GO."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,importlib.metadata,platform,struct
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
BASE=OUT.parents[2]
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
V15=BASE/'measurements/refinement-v15-2026-12-16/broad-checks'
V14=BASE/'measurements/refinement-v14-2026-12-16/color-eq-lowlevel'
OLD=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
BRIDGE_SHA='cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9'
NATIVE_SHA='4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'
TOTAL_WORDS=1310264056
COUNTS={'benchmark822':822,'color24':24,'color_eq84':84}
COHORT_FIELDS=('suite','kind','family','rate','history','block','scalar')
PICTURED='main-r44100-delayed/automation_jumps/probe.wav'
MODEL_KEYS=('canonical209','refactor','bookkeeping','control-wake-recovery')
EXPECTED={'RECORDS.json':'47f914be980db26f0ff030c1abbc03daaaf5f51b9af3fa6b29b33c5c3bf36848',
 'EXPECTED-INPUTS.json':'2351e93056f10dce3e0dc9e0af3eb1f6e717a6b2e8850358f32d319252aa8a94',
 'COHORTS.json':'3258253540c53d14c866814466d61e1a811ab2f3d8a4d9e75ae69bc9b0b6e62c',
 'BASELINE-PARITY.json':'a7bfb376e2a60a44e73a6f0abbc415ef5e714d90d70076c1b81953a05dfacdb2'}

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as stream:
  for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
 return h.hexdigest()
def sha256_buffer(samples):return hashlib.sha256(samples.tobytes()).hexdigest()
def references():return json.loads((OUT/'REFERENCES.json').read_text())
def data(name):return Path(references()['tables'][name]['path'])
def read(path):return json.loads(Path(path).read_text())
def dump(path,value):
 with Path(path).open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def verify(files):
 for path,digest in files.items():assert sha(path)==digest,path
def protected(name):
 return not name.endswith('.md') and (name.startswith('plugins/Fatstack/') or name.startswith('desktop/') or
  name.startswith('mpc-skin/plugins/Fatstack/') or name in {'mpc-skin/build_skin.py','mpc-skin/sync_core.py','mpc-skin/CORE-SYNC.json'})
def git(*args,input=None):
 return subprocess.check_output(['/usr/bin/git','-C',str(CANONICAL),*args],input=input)
def runtime_check(expected_head):
 """Future read-only audit: current committed tree AND worktree vs accepted57 bytes/modes."""
 old=read(references()['accepted_runtime']['path'])
 accepted={r['path']:r for r in old['unchanged_runtime_files']};assert len(accepted)==57
 head=git('rev-parse','HEAD').decode().strip();assert head==expected_head,('Unexpected current HEAD',head,expected_head)
 tree={}
 for item in git('ls-tree','-rz','HEAD').split(b'\0'):
  if not item:continue
  meta,name=item.split(b'\t',1);name=name.decode();mode,kind,oid=meta.decode().split()
  if protected(name):
   assert kind=='blob' and mode in ('100644','100755');tree[name]=(mode,oid)
 assert set(tree)==set(accepted),'Protected committed set differs from accepted57'
 tracked={n for n in git('ls-files','-z').decode().split('\0') if n and protected(n)}
 assert tracked==set(accepted),'Protected tracked set differs from accepted57'
 for name,prior in accepted.items():
  mode,oid=tree[name];path=CANONICAL/name
  assert mode==prior['git_mode'] and oid==prior['git_blob_oid'],name
  assert path.is_file() and not path.is_symlink() and sha(path)==prior['sha256'],name
  assert ('100755' if path.stat().st_mode&0o111 else '100644')==mode,name
 return dict(observed_head=head,runtime_count=57,accepted_receipt_sha256=sha(references()['accepted_runtime']['path']),
  all57_current_committed_and_worktree_bytes_modes_exact=True,protected_tracked_set_exact=True,read_only_Git=True)
def source_files():
 excluded={'SOURCE-FROZEN.json','FROZEN-BEFORE.json','ROOT-SOURCE-GO.json','ROOT-GO.json','ROOT-BUILD-GO.json'}
 result={}
 for path in sorted(OUT.rglob('*')):
  if not path.is_file() or path.is_symlink():continue
  rel=path.relative_to(OUT)
  if rel.parts[0]=='renders' or path.name in excluded or path.suffix in ('.dylib','.pyc') or '__pycache__' in rel.parts:continue
  if path.name.startswith(('COMPILE-','compile-','BASELINE-ADOPTION','REFACTOR-PARITY','REFACTOR-OUTPUTS','CANDIDATE-OUTPUTS','RAW-RESULTS')) or path.name.endswith('-FAILURE.json'):continue
  result[str(path)]=sha(path)
 return result

def check_source_freeze():
 f=read(OUT/'SOURCE-FROZEN.json');verify(f['files'])
 assert f['canonical_raw_sha256']==RAW_SHA and f['one_physical_graph_only'] is True
 assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==RAW_SHA
 runtime_check(f['canonical_head']);python_check()
 return f

def python_check():
 item=references()['python_runtime'];assert sha(item['path'])==item['sha256']
 r=read(item['path']);verify(r['files'])
 identity=dict(executable=str(Path(sys.executable).resolve()),version=sys.version,machine=platform.machine(),
  pointer_bits=struct.calcsize('P')*8,numpy_version=importlib.metadata.version('numpy'),scipy_version=importlib.metadata.version('scipy'))
 assert identity==r['identity'] and not sys.flags.optimize
 for folder,expected in r['package_file_sets'].items():
  actual=sorted(str(q.resolve())for q in Path(folder).rglob('*')if q.is_file()and'__pycache__'not in q.parts and q.suffix!='.pyc')
  assert actual==expected

def freeze():
 assert not(OUT/'SOURCE-FROZEN.json').exists()and not(OUT/'renders').exists()
 assert not list(OUT.glob('*/render.dylib'))
 assert not(Path(references()['prefix_packet']['path'])/'renders/reference').exists()
 go=read(OUT/'ROOT-SOURCE-GO.json')
 assert go['source_preparation_sha256']==sha(OUT/'SOURCE-PREPARATION.json')
 assert go['independent_source_review_passed']is True and go['freeze_only_no_build_or_audio']is True
 review=go['independent_source_review'];assert sha(review['path'])==review['sha256']
 prepared=read(OUT/'SOURCE-PREPARATION.json');verify(prepared['prepared_files'])
 refs=references();verify(refs['source_metadata_files'])
 for name in('RECORDS.json','EXPECTED-INPUTS.json','COHORTS.json'):assert sha(data(name))==EXPECTED[name]
 assert sha(V15/'BASELINE-PARITY.json')==EXPECTED['BASELINE-PARITY.json']
 assert sha(OLD/'render.dylib')==NATIVE_SHA and sha(OLD/'bridge.cpp')==BRIDGE_SHA
 runtime=runtime_check(go['canonical_head']);python_check();verify(read(refs['toolchain']['path'])['files'])
 files=source_files();files[review['path']]=review['sha256'];files[str(OUT/'ROOT-SOURCE-GO.json')]=sha(OUT/'ROOT-SOURCE-GO.json')
 files.update(refs['source_metadata_files']);files.update(read(refs['toolchain']['path'])['files'])
 for path in(V15/'BASELINE-PARITY.json',OLD/'render.dylib',OLD/'bridge.cpp',CANONICAL/'plugins/Fatstack/src/Fatstack.cpp'):files[str(path)]=sha(path)
 dump(OUT/'SOURCE-FROZEN.json',dict(files=files,canonical_raw_sha256=RAW_SHA,canonical_head=go['canonical_head'],
  runtime_audit=runtime,one_physical_graph_only=True,independent_review=review,root_source_GO_sha256=sha(OUT/'ROOT-SOURCE-GO.json'),
  no_new_prefix_reference_at_sourcefreeze=True))
 dump(OUT/'FROZEN-BEFORE.json',dict(source_freeze_sha256=sha(OUT/'SOURCE-FROZEN.json'),records=930,
  raw_stereo_words=TOTAL_WORDS,data_pins_sha256=sha(data('DATA-PINS.json')),protocol_sha256=sha(OUT/'PROTOCOL.json'),
  no_output_or_DSP_execution=True,root_GO_required_before_build_each_runner_stage=True))
 print(sha(OUT/'SOURCE-FROZEN.json'),sha(OUT/'FROZEN-BEFORE.json'))

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('freeze',));args=parser.parse_args();freeze()
