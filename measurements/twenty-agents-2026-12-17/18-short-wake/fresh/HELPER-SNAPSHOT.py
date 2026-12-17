from pathlib import Path
import ctypes,hashlib,json,shutil,subprocess,sys
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
P=O.parents[1]/'main-core/minimal-wake'
D=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
S=D/'measurements/refinement-v19-2026-12-16/sleep-target-snap/source209'
HOST=D/'build-mac/FatstackRender_artefacts/Release/FatstackRender'
PLUGIN=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def prepare():
 assert not (O/'FROZEN-BEFORE.json').exists()
 files=[Path(__file__),P/'H0.cpp',P/'H1.cpp',P/'PROTOCOL.json',P/'H1.patch',HOST,PLUGIN/'Contents/MacOS/SausageFattener']
 for label in ['H0','H1']:
  p=O/'build'/label;p.mkdir(parents=True)
  for a,b in [(P/(label+'.cpp'),p/'model.cpp'),(P/'build'/label/'FastApproxMath.h',p/'FastApproxMath.h'),(P/'build'/label/'bridge.cpp',p/'bridge.cpp')]:shutil.copyfile(a,b)
  files.extend(f for f in p.iterdir() if f.is_file())
 records=[]
 for rate in [44100,48000,96000]:
  n=rate*5//2;wake=rate*5//4;t=np.arange(n,dtype=float)/rate
  rng=np.random.default_rng(202612170513)
  phases=rng.uniform(-np.pi,np.pi,(2,5));freq=[43,97,227,683,2521]
  x=np.stack([sum(np.sin(2*np.pi*f*t+phases[ch,k]) for k,f in enumerate(freq))*.007 for ch in [0,1]],axis=1)
  # Fresh deterministic kick-like decays repeat at asymmetric channel times.
  for ch in [0,1]:
   for j,start in enumerate([.03+.019*ch,.27+.013*ch,.63+.017*ch,1.31+.011*ch,1.67+.021*ch,2.11+.007*ch]):
    tt=t-start;mask=(tt>=0)&(tt<.14);x[mask,ch]+=.052*np.exp(-tt[mask]*31)*np.sin(2*np.pi*(71+11*ch)*tt[mask]+.7)
  x=x.astype(np.float32);prefix=x.copy();prefix[:wake]=0
  inp=O/f'input-{rate}';inp.mkdir()
  for role,signal in [('continuous',x),('expired_wake',prefix)]:wavfile.write(inp/(role+'.wav'),rate,signal);files.append(inp/(role+'.wav'))
  cases=[]
  for fat,before in [(50,1),(100,65)]:
   name=f'F{fat}_before{before}';frame=wake-before
   cases.append({'name':name,'parameters':{'0':0.,'1':0.,'2':.5},'events':[{'frame':frame,'parameters':{'0':fat/100}}]})
   for role in ['continuous','expired_wake']:
    i=len(records);records.append({'index':i,'id':f'r{rate}/{name}/{role}','rate':rate,'block':128,'role':role,'input':str(inp/(role+'.wav')),'reference':str(O/f'reference-{rate}'/name/(role+'.wav')),'initial':[.8,0.,0.,.5],'events':[{'frame':frame,'values':[.8,fat/100,0.,.5]}],'wake_frame':wake,'frames':n,'fatness':fat,'event_lead_frames':before})
  path=O/f'plan-reference-{rate}.json';dump(path,{'cases':cases});files.append(path)
 dump(O/'RECORDS.json',records);files.append(O/'RECORDS.json')
 dump(O/'PROTOCOL.json',{'candidate_source_sha256':sha(P/'H1.cpp'),'baseline_source_sha256':sha(P/'H0.cpp'),'frozen_candidate':'Exact existing main-core/minimal-wake H1, no source edits. Earlier114known selection remains separate.','validation':'12 genuine new conditions across44.1/48/96k; deterministic fresh seed202612170513 multisine plus kicklike transients,2.5sec stereo each. Exact-zero1.25sec prefix or continuous negative-control. Fatness0→50 at1samplebeforewake or0→100 at65samplesbeforewake; C0/G0dB/Output0dB/B128. No reserved/old suffix data.','independence':'Inputs and gates frozen before any candidate or reference output. All24 native predictions hash-locked before first reference capture. No fitting/retuning after data.','gate':'All outputs finite; strict complete raw peak/RMS nonregression in every condition and no numeric-passloss; each expired-wake target improves BOTH full peak/RMS by>1%; all6continuous negativecontrols H1/H0 words exact. Any failure remains failed and blocks general acceptance.','primary':'Complete raw stereo, no trimming/alignment/fittedgain/normalization. Declaredlatency and first above1e-6 significant frame are descriptive; significant-frame movement can follow gain and is not fitted transportdelay.','scope':'Native raw-source validation vs actual licensed reference, no actual candidateVST3build/wrapper/CPU/device validation.'});files.append(O/'PROTOCOL.json')
 dump(O/'FROZEN-BEFORE.json',{'before_build_native_or_reference_output':True,'files':{str(p):sha(p) for p in files}})
def check():
 for p,h in json.loads((O/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p
def build():
 check();builds=[]
 for label in ['H0','H1']:
  p=O/'build'/label
  cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(S),'-I',str(S/'framework'),str(p/'bridge.cpp'),'-o',str(p/'render.dylib')]
  r=subprocess.run(cmd,text=True,capture_output=True);(p/'compile.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr;builds.append({'model':label,'command':cmd,'library_sha256':sha(p/'render.dylib')})
 dump(O/'BUILD.json',builds)
def predict():
 check();assert not (O/'PREDICTIONS-BEFORE-REFERENCE.json').exists();libs={};arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
 for label in ['H0','H1']:
  lib=ctypes.CDLL(str(O/'build'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
 files={}
 for r in json.loads((O/'RECORDS.json').read_text()):
  rate,x=wavfile.read(r['input']);assert rate==r['rate'];x=np.ascontiguousarray(x,np.float32);outputs={}
  for label in ['H0','H1']:
   y=np.empty_like(x);events=r['events'];frames=np.array([e['frame'] for e in events],np.int32);values=np.array([e['values'] for e in events],np.float32).ravel()
   assert libs[label].render_schedule(len(x),x,y,np.array(r['initial'],np.float32),len(events),frames,values,r['block'],float(rate))==0
   assert np.isfinite(y).all();p=O/'audio'/label;p.mkdir(parents=True,exist_ok=True);f=p/f'{r["index"]:02d}.wav';wavfile.write(f,rate,y);files[str(f)]=sha(f);outputs[label]=y
  if r['role']=='continuous':assert outputs['H0'].tobytes()==outputs['H1'].tobytes(),r['id']
 check();dump(O/'PREDICTIONS-BEFORE-REFERENCE.json',{'all24_predictions_finite':True,'all6_continuous_native_wordexact':True,'before_any_reference_capture':True,'source_freeze_sha256':sha(O/'FROZEN-BEFORE.json'),'files':files})
def reference():
 check();pin=json.loads((O/'PREDICTIONS-BEFORE-REFERENCE.json').read_text());runs=[]
 for p,h in pin['files'].items():assert sha(p)==h,p
 for rate in [44100,48000,96000]:
  cmd=[str(HOST),'--plugin',str(PLUGIN),'--input',str(O/f'input-{rate}'),'--output',str(O/f'reference-{rate}'),'--plan',str(O/f'plan-reference-{rate}.json'),'--sample-rate',str(rate),'--block-size','128']
  p=subprocess.run(cmd,text=True,capture_output=True);(O/f'reference-{rate}.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
  runs.append({'command':cmd,'files':{str(f.relative_to(O)):sha(f) for f in (O/f'reference-{rate}').rglob('*') if f.is_file()}})
 dump(O/'REFERENCE-PROVENANCE.json',runs)
def metric(y,r):
 e=y.astype(float)-r.astype(float);peak=float(np.max(abs(e)));return {'max_FS':peak,'rms_FS':float(np.sqrt(np.mean(e*e))),'pass_1e_6':peak<=1e-6}
def onset(x):
 v=np.flatnonzero(np.max(np.abs(x),axis=1)>1e-6);return int(v[0]) if len(v) else None
def evaluate():
 check();rows=[]
 for r in json.loads((O/'RECORDS.json').read_text()):
  rate,ref=wavfile.read(r['reference']);sr,x=wavfile.read(r['input']);assert rate==sr==r['rate']
  m=json.loads((Path(r['reference']).parent/'manifest.json').read_text());assert m['sample_rate']==rate and m['buffer_size']==128 and m['warmup_cycles']==0 and m['latency_compensation'] is False
  f=next(q for q in m['files'] if q['file']==Path(r['input']).name);assert f['latency_samples']==0 and f['frames']==len(x)==r['frames']
  outputs={label:wavfile.read(O/'audio'/label/f'{r["index"]:02d}.wav')[1] for label in ['H0','H1']}
  metrics={label:metric(y,ref) for label,y in outputs.items()};a,b=metrics['H0'],metrics['H1']
  row={'record':r,'metrics':metrics,'H1_H0_words_exact':outputs['H0'].tobytes()==outputs['H1'].tobytes(),'nonregression_gate':all(b[k]<=a[k] for k in ['max_FS','rms_FS']) and (not a['pass_1e_6'] or b['pass_1e_6']),'target_gate':r['role']!='expired_wake' or all(b[k]<.99*a[k] for k in ['max_FS','rms_FS']),'negativecontrol_gate':r['role']!='continuous' or outputs['H0'].tobytes()==outputs['H1'].tobytes(),'improvement_percent':{k:100*(1-b[k]/a[k]) if a[k] else 0 for k in ['max_FS','rms_FS']},'onset_above_1e_6':{'input':onset(x),'reference':onset(ref),**{label:onset(y) for label,y in outputs.items()}},'reported_reference_latency':0,'sha256_raw':{label:hashlib.sha256(y.tobytes()).hexdigest() for label,y in outputs.items()}}
  rows.append(row)
 for p,h in json.loads((O/'PREDICTIONS-BEFORE-REFERENCE.json').read_text())['files'].items():assert sha(p)==h,p
 passed=all(r['nonregression_gate'] and r['target_gate'] and r['negativecontrol_gate'] for r in rows)
 check();dump(O/'RESULTS.json',{'decision':'PASS_FRESH_RAW_NATIVE_VALIDATION' if passed else 'FAIL_FRESH_VALIDATION_NO_PROMOTION','all24_outputs_finite':True,'all6_negativecontrols_exact':all(r['negativecontrol_gate'] for r in rows),'failed_ids':[r['record']['id'] for r in rows if not all(r[k] for k in ['nonregression_gate','target_gate','negativecontrol_gate'])],'rows':rows});print(json.dumps({'decision':passed,'rows':[{'id':r['record']['id'],'baseline':r['metrics']['H0'],'candidate':r['metrics']['H1'],'improvement':r['improvement_percent'],'gates':[r[k] for k in ['nonregression_gate','target_gate','negativecontrol_gate']]} for r in rows]},indent=2))
if __name__=='__main__':{'prepare':prepare,'build':build,'predict':predict,'reference':reference,'evaluate':evaluate}[sys.argv[1]]()
