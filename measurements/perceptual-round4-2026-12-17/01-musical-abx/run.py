from pathlib import Path
import sys,json,hashlib,shutil,ctypes,subprocess,gzip
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;S=O.parent/'shared';sys.path.insert(0,str(S));import runner_store as R
HOST=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/build-mac/FatstackRender_artefacts/Release/FatstackRender');PLUGIN=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
def freeze(p,files,**kw):R.dump(p,dict(files={str(x):R.sha(x) for x in files},**kw))
def check(p):
 for x,h in json.loads(p.read_text())['files'].items():assert R.sha(x)==h,x
def load(p):
 p=Path(p)
 if p.exists():return np.load(p) if p.suffix=='.npy' else wavfile.read(p)[1]
 with gzip.open(str(p)+'.gz','rb') as f:return np.load(f)
def run():
 assert not (O/'FROZEN-BEFORE.json').exists()
 seed=202612170101;records=[];cases=[{'name':f'F{f}C{c}','parameters':{'0':f/100,'1':c/100,'2':.5}} for f,c in [(0,25),(50,25),(50,100)]]
 for rate in [48000,96000]:
  n=3*rate;t=np.arange(n)/rate;rng=np.random.default_rng(seed+rate)
  bass=np.zeros((n,2));chord=np.zeros((n,2))
  # Fixed D2 A1 C2 G1 eighth-note bass, kicks, snares and hats; no fitted output gain.
  for j,midi in enumerate([38,38,33,33,36,36,31,31]):
   u=t-(.06+j*.343);a=np.maximum(u,0);env=(1-np.exp(-a/.003))*np.exp(-a/.16)*(u>=0)
   f=440*2**((midi-69)/12)
   for c in range(2):bass[:,c]+=.19*env*(np.sin(2*np.pi*f*a)+.22*np.sin(4*np.pi*f*a+c*.15))
  noise=rng.standard_normal((n,2))
  for j in range(8):
   u=t-(.06+j*.343);a=np.maximum(u,0);gate=u>=0
   bass+=((.24*np.exp(-a/0.06)*np.sin(2*np.pi*(48*a+2*(1-np.exp(-a/.018))))*gate)[:,None] if j%2==0 else noise*.065*(np.exp(-a/.045)*gate)[:,None])
   bass+=noise*.022*(np.exp(-a/.013)*gate)[:,None]
  for start,notes in [(0.06,[50,57,62,65]),(1.43,[48,55,60,64])]:
   u=t-start;a=np.maximum(u,0);env=(1-np.exp(-a/.025))*np.exp(-a/.8)*(u>=0)
   for k,midi in enumerate(notes):
    f=440*2**((midi-69)/12)
    for c in range(2):chord[:,c]+=.057*env*(np.sin(2*np.pi*f*a+c*.12*k)+.25*np.sin(4*np.pi*f*a+c*.2))
  for start in [.06,.745,1.43,2.115]:
   a=np.maximum(t-start,0);chord+=noise*.06*(np.exp(-a/.018)*(t>=start))[:,None]
  fade=np.clip((3-t)/.12,0,1)
  for name,x in [('bass-percussion',bass),('chords-transients',chord)]:
   x*=fade[:,None];p=O/'inputs'/str(rate)/(name+'.wav');p.parent.mkdir(parents=True,exist_ok=True);wavfile.write(p,rate,x.astype(np.float32))
   for c in cases:records.append({'index':len(records),'id':f'{rate}/{name}/{c["name"]}','rate':rate,'block':128,'input':str(p),'reference':str(O/'reference'/str(rate)/c['name']/(name+'.wav')),'cohort':'fresh_musical','case':{'name':c['name'],'parameters':{'Output':.8,'Fatness':c['parameters']['0'],'Color':c['parameters']['1'],'Gain':.5}}})
  R.dump(O/f'PLAN-{rate}.json',{'cases':cases})
 R.dump(O/'RECORDS.json',records)
 R.dump(O/'PROTOCOL.json',{'seed':seed,'duration_seconds':3,'rates':[48000,96000],'conditions':['F0C25','F50C25','F50C100'],'gain_db':0,'block':128,'notes':'Bass MIDI 38,38,33,33,36,36,31,31 at .06+j*.343s; chord MIDI50/57/62/65 at.06s then48/55/60/64 at1.43s. Exact amplitudes/envelopes in frozen run.py.','hypothesis':'Characterize practical unchanged c655 musical discrepancy and provide prospective blinded listening; no candidate change, no optimization, no audibility inference from metrics.','primary':'Complete raw stereo, no trim, normalization, lag alignment or per-record fit. All native H0/H1 predictions frozen before reference.','ABX':'24 comparisons: 12 baseline/reference and12 baseline/3dB low-shelf control; random A/B and X each trial, no response until user chooses, reveal only after explicit action. No invented responses.','prior':'Three prior20-worker rounds retained strict failures; round3 lograte/offrate fresh failures. New diagnostic does not reverse them.'})
 for label in ['H0','H1']:
  d=O/'build'/label;d.mkdir(parents=True)
  for src,dest in [(S/'baseline.cpp',d/'model.cpp'),(S/'bridge.cpp',d/'bridge.cpp'),(S/'FastApproxMath.h',d/'FastApproxMath.h')]:shutil.copyfile(src,dest)
 freeze(O/'FROZEN-BEFORE.json',[p for p in O.rglob('*') if p.is_file() and 'attempt1-event-harness-failure' not in str(p)]+[HOST,S/'runner_store.py']+[R.SDK/p for p in ['mpc_plugin.h','mpc_vst2_abi.h','mpc_resources.h']],before_native_and_reference=True)
 arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');libs={};builds={}
 def render(lib,r):
  sr,x=wavfile.read(r['input']);x=np.ascontiguousarray(x,np.float32);y=np.empty_like(x);p=r['case']['parameters'];initial=np.array([p[k] for k in ['Output','Fatness','Color','Gain']],np.float32);frames=[];values=[];p=p.copy()
  for ev in r['case'].get('events',[]):
   p.update(ev['parameters']);frames.append(ev['frame']);values.extend(p[k] for k in ['Output','Fatness','Color','Gain'])
  assert lib.render_schedule(len(x),x,y,initial,len(frames),np.array(frames,np.int32),np.array(values,np.float32),r['block'],float(sr))==0;assert np.isfinite(y).all();return y
 for label in ['H0','H1']:
  d=O/'build'/label;cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(R.SDK),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')];q=subprocess.run(cmd,capture_output=True,text=True);(d/'compile.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
  lib=ctypes.CDLL(str(d/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];libs[label]=lib;builds[label]={'command':cmd,'sha256':R.sha(d/'render.dylib')}
  for r in records:
   y=render(lib,r);p=O/'native'/label/f'{r["index"]:03d}.npy.gz';p.parent.mkdir(parents=True,exist_ok=True)
   with gzip.open(p,'wb') as f:np.save(f,y)
 # All159 current baseline golden parity; source identical H1 also independently compiled.
 goldens=[]
 for i,r in enumerate(R.datasets()):
  y=render(libs['H0'],r);z=load(r['golden']);assert y.tobytes()==z.tobytes(),r['id'];goldens.append({'id':r['id'],'exact':True,'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest()})
 R.dump(O/'GOLDENS.json',goldens);R.dump(O/'BUILD.json',builds);check(O/'FROZEN-BEFORE.json')
 freeze(O/'PREDICTIONS-BEFORE-REFERENCE.json',[*list((O/'native').rglob('*.gz')),*list((O/'build').rglob('render.dylib')),O/'BUILD.json',O/'GOLDENS.json',O/'FROZEN-BEFORE.json'],before_reference=True,exact159_goldens=True)
 print('ALL PREDICTIONS FROZEN; capturing licensed reference now',flush=True)
 for rate in [48000,96000]:
  check(O/'PREDICTIONS-BEFORE-REFERENCE.json');cmd=[str(HOST),'--plugin',str(PLUGIN),'--input',str(O/'inputs'/str(rate)),'--output',str(O/'reference'/str(rate)),'--plan',str(O/f'PLAN-{rate}.json'),'--sample-rate',str(rate),'--block-size','128'];q=subprocess.run(cmd,capture_output=True,text=True);(O/f'reference-{rate}.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;print('reference',rate,flush=True)
 freeze(O/'REFERENCE-PROVENANCE.json',[p for p in (O/'reference').rglob('*') if p.is_file()])
 rows=[]
 for r in records:
  ref=wavfile.read(r['reference'])[1];ys={}
  for label in ['H0','H1']:
   with gzip.open(O/'native'/label/f'{r["index"]:03d}.npy.gz','rb') as f:ys[label]=np.load(f)
  assert ys['H0'].tobytes()==ys['H1'].tobytes();rows.append({'index':r['index'],'id':r['id'],'models':{k:R.metric(v,ref) for k,v in ys.items()},'native_exact':True})
 R.dump(O/'RESULTS.json',{'records':12,'all_finite':True,'goldens_exact':159,'rms_regressed':0,'peak_regressed':0,'improved':0,'rows':rows});check(O/'FROZEN-BEFORE.json');check(O/'PREDICTIONS-BEFORE-REFERENCE.json')
if __name__=='__main__':run()
