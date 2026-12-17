from pathlib import Path
import ctypes,hashlib,json,shutil,subprocess,sys
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
S=O.parent/'shared'
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/framework')
D=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
HOST=D/'build-mac/FatstackRender_artefacts/Release/FatstackRender'
PLUGIN=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
blocks=[31,64,96,127,128,129]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def check(name):
 for p,h in json.loads((O/name).read_text())['files'].items():assert sha(p)==h,p
def prepare():
 assert not (O/'FROZEN-BEFORE.json').exists()
 (O/'build').mkdir();(O/'input').mkdir()
 for a,b in [('baseline.cpp','model.cpp'),('bridge.cpp','bridge.cpp'),('FastApproxMath.h','FastApproxMath.h')]:shutil.copyfile(S/a,O/'build'/b)
 assert sha(O/'build/model.cpp')=='c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6'
 rate=96000;n=rate+173;t=np.arange(n)/rate;rng=np.random.default_rng(202612170920)
 phases=rng.uniform(-np.pi,np.pi,(2,7));freq=[29,71,193,613,1747,6197,13831]
 x=np.stack([sum(np.sin(2*np.pi*f*t+phases[c,k]) for k,f in enumerate(freq))*.018 for c in range(2)],axis=1)
 x+=rng.normal(0,.006,x.shape)
 for c in range(2):
  for j,start in enumerate([.014+c*.003,.147+c*.007,.319+c*.009,.571+c*.013,.843+c*.017]):
   tt=t-start;mask=(tt>=0)&(tt<.12);x[mask,c]+=.47*np.exp(-tt[mask]*34)*np.sin(2*np.pi*(47+j*19+c*11)*tt[mask]+.19)
 x*=np.where(t<.43,1.,np.where(t<.71,.17,1.8))[:,None]
 wavfile.write(O/'input/fresh.wav',rate,x.astype(np.float32))
 cases=[{'name':'fixed_F50_C25','parameters':{'0':.5,'1':.25,'2':.5}},
 {'name':'fat_auto_C25','parameters':{'0':0.,'1':.25,'2':.5},'events':[{'frame':4097,'parameters':{'0':.5}},{'frame':30017,'parameters':{'0':1.}},{'frame':68333,'parameters':{'0':.25}}]},
 {'name':'color_auto_F50','parameters':{'0':.5,'1':0.,'2':.5},'events':[{'frame':4097,'parameters':{'1':.25}},{'frame':30017,'parameters':{'1':.75}},{'frame':68333,'parameters':{'1':.25}}]}]
 dump(O/'PLAN.json',{'cases':cases});records=[]
 for block in blocks:
  for c in cases:
   current=[.8,c['parameters']['0'],c['parameters']['1'],.5];initial=current.copy();events=[]
   for e in c.get('events',[]):
    for k,v in e['parameters'].items():current[int(k)+1]=v
    events.append({'frame':e['frame'],'values':current.copy()})
   records.append({'index':len(records),'id':f"b{block}/{c['name']}",'rate':rate,'block':block,'case':c['name'],'initial':initial,'events':events,'input':str(O/'input/fresh.wav'),'frames':n})
 dump(O/'RECORDS.json',records)
 dump(O/'PROTOCOL.json',{'purpose':'Diagnostic actual licensed reference full-waveform callback dependence at96k Color25, not coefficient fitting.','source':'Unchanged c655 current main, no candidate DSP modification.','seed':202612170920,'waveform':'fresh independent stereo multisine+seeded noise+asymmetric decaying transients; 96173 frames; no initial silence; three amplitude regions','blocks':blocks,'cases':cases,'repeats':2,'primary':'All complete raw stereo samples; no lag/gain fitting, alignment, normalization, trimming.','prospective_interpretation':'Compare all reference callbacks to b128 in same case/repeat and repeat1 to repeat0. Report any bit changes; callback materially explains large errors only if reference cross-block RMS spread is comparable to native/reference RMS, rather than merely tiny rounding. Keep full metrics even if results vary.','freeze':'source/input/protocol locked before native predictions, all18 predictions locked before first reference acquisition.','automation_schedule':'public host and native bridge split at exact event frame, then resume block-size chunks from event frame. Color automated case includes C0/C75 portions; separate constant C25 and Fatness automated C25 cases isolate quarter setting.'})
 files=[p for p in O.rglob('*') if p.is_file()]+[HOST,D/'desktop/OfflineRender.cpp',PLUGIN/'Contents/MacOS/SausageFattener']+[SDK/p for p in ['mpc_plugin.h','mpc_vst2_abi.h','mpc_resources.h']]
 dump(O/'FROZEN-BEFORE.json',{'before_native_or_reference':True,'files':{str(p):sha(p) for p in files}})
def predict():
 check('FROZEN-BEFORE.json')
 cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK),str(O/'build/bridge.cpp'),'-o',str(O/'build/render.dylib')]
 q=subprocess.run(cmd,capture_output=True,text=True);(O/'build/compile.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 dump(O/'BUILD.json',{'command':cmd,'library_sha256':sha(O/'build/render.dylib')})
 a=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');i=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');lib=ctypes.CDLL(str(O/'build/render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,a,a,a,ctypes.c_int,i,a,ctypes.c_int,ctypes.c_double]
 rate,x=wavfile.read(O/'input/fresh.wav');x=np.ascontiguousarray(x);(O/'native').mkdir()
 for r in json.loads((O/'RECORDS.json').read_text()):
  y=np.empty_like(x);e=r['events'];assert lib.render_schedule(len(x),x,y,np.array(r['initial'],np.float32),len(e),np.array([v['frame'] for v in e],np.int32),np.array([v['values'] for v in e],np.float32).ravel(),r['block'],float(rate))==0
  assert np.isfinite(y).all();np.save(O/'native'/f"{r['index']:02d}.npy",y)
 check('FROZEN-BEFORE.json');files=[*list((O/'native').glob('*.npy')),O/'build/render.dylib',O/'BUILD.json',O/'FROZEN-BEFORE.json']
 dump(O/'PREDICTIONS-BEFORE-REFERENCE.json',{'all18_native_predictions_finite':True,'before_reference':True,'files':{str(p):sha(p) for p in files}})
def reference():
 check('FROZEN-BEFORE.json');check('PREDICTIONS-BEFORE-REFERENCE.json');runs=[]
 for repeat in range(2):
  for block in blocks:
   dest=O/f'reference-r{repeat}-b{block}'
   cmd=[str(HOST),'--plugin',str(PLUGIN),'--input',str(O/'input'),'--output',str(dest),'--plan',str(O/'PLAN.json'),'--sample-rate','96000','--block-size',str(block)]
   q=subprocess.run(cmd,text=True,capture_output=True);(O/f'reference-r{repeat}-b{block}.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   runs.append({'command':cmd,'returncode':q.returncode,'files':{str(p):sha(p) for p in dest.rglob('*') if p.is_file()}})
   dump(O/'REFERENCE-PROVENANCE.json',runs);print('captured',repeat,block,flush=True)
def metric(a,b):
 e=a.astype(float)-b.astype(float);return {'peak_FS':float(abs(e).max()),'rms_FS':float(np.sqrt(np.mean(e*e))),'words_exact':a.tobytes()==b.tobytes(),'different_samples':int(np.count_nonzero(a!=b)),'pass_1e_6':bool(abs(e).max()<=1e-6)}
def evaluate():
 check('FROZEN-BEFORE.json');check('PREDICTIONS-BEFORE-REFERENCE.json');rows=[]
 for r in json.loads((O/'RECORDS.json').read_text()):
  def ref(rep,block):
   folder=O/f'reference-r{rep}-b{block}'/r['case'];sr,y=wavfile.read(folder/'fresh.wav');m=json.loads((folder/'manifest.json').read_text());assert sr==96000 and len(y)==r['frames'] and m['warmup_cycles']==0 and m['latency_compensation'] is False and np.isfinite(y).all();return y
  y=np.load(O/'native'/f"{r['index']:02d}.npy");ys=[ref(rep,r['block']) for rep in range(2)];native128=np.load(O/'native'/f"{next(s['index'] for s in json.loads((O/'RECORDS.json').read_text()) if s['block']==128 and s['case']==r['case']):02d}.npy")
  rows.append({'id':r['id'],'native_reference':[metric(y,z) for z in ys],'repeat':metric(*ys),'reference_vs_b128':[metric(z,ref(rep,128)) for rep,z in enumerate(ys)],'native_vs_b128':metric(y,native128)})
 dump(O/'RESULTS.json',{'finite':True,'rows':rows});print(json.dumps(rows,indent=2))
if __name__=='__main__':globals()[sys.argv[1]]()
