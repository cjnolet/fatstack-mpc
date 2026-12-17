from pathlib import Path
import sys,json,shutil,subprocess,ctypes,hashlib
import numpy as np
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;sys.path.insert(0,str(O.parent.parent/'shared'));import runner
assert json.loads((O/'PARITY-BEFORE-TIMING.json').read_text())['all_exact']
C=O/'cpu';C.mkdir(exist_ok=True)
append=r'''
#include <chrono>
extern "C" __attribute__((visibility("default"))) double diagnose_wake(int rate,int prefix,float* out){
 mpc::ScopedDenormalsOff denormals;
 Fatstack dsp;float initial[4]={.8f,0.f,0.f,.5f};syncParameters(dsp,initial);dsp.prepare(rate,32);syncParameters(dsp,initial);dsp.reset();
 float l[32]={},r[32]={},ol[32]={},orr[32]={};const float* ins[]={l,r};float* outs[]={ol,orr};
 mpc::ProcessContext context;context.inputs=ins;context.outputs=outs;context.numInputs=context.numOutputs=2;context.numFrames=32;context.sampleRate=rate;
 for(int n=0;n<prefix;n+=32){syncParameters(dsp,initial);dsp.process(context);}
 float target[4]={.8f,1.f,0.f,.75f};syncParameters(dsp,target);for(int n=0;n<32;++n){l[n]=.137f;r[n]=-.193f;}
 auto a=std::chrono::steady_clock::now();dsp.process(context);auto b=std::chrono::steady_clock::now();
 for(int n=0;n<32;++n){out[n*2]=ol[n];out[n*2+1]=orr[n];}
 return std::chrono::duration<double,std::nano>(b-a).count();
}
'''
files=[Path(__file__)];build=[]
for label in ['H0','H1']:
 d=C/label;d.mkdir();
 for name in ['model.cpp','FastApproxMath.h']:shutil.copyfile(O/'trial/build'/label/name,d/name)
 (d/'bridge.cpp').write_text((O/'trial/build'/label/'bridge.cpp').read_text()+append)
 files.extend(d.iterdir())
runner.dump(C/'PLAN.json',{'source_sha256':runner.sha(O/'candidate.cpp'),'rates':[44100,48000,96000,192000,384000],'prefix_seconds':[.005,.02,.08,.25,.75],'block':32,'repeats':7,'late_target':'F0/G0 ->F100/G+12 immediately before firsthot','diagnostic_only':True,'no_MPC_hardware_claim':True,'keep_every_timing_and_audio':True});files.append(C/'PLAN.json')
runner.dump(C/'FROZEN-BEFORE.json',{'files':{str(p):runner.sha(p) for p in files}})
libs={};arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
for label in ['H0','H1']:
 d=C/label;cmd=json.loads((O/'trial/BUILD.json').read_text())[label]['command'];cmd=[str(d/'bridge.cpp') if q.endswith('bridge.cpp') else str(d/'render.dylib') if q.endswith('render.dylib') else q for q in cmd];q=subprocess.run(cmd,text=True,capture_output=True);(d/'compile.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 build.append({'label':label,'command':cmd,'sha256':runner.sha(d/'render.dylib')});l=ctypes.CDLL(str(d/'render.dylib'));l.diagnose_wake.argtypes=[ctypes.c_int,ctypes.c_int,arr];l.diagnose_wake.restype=ctypes.c_double;libs[label]=l
runner.dump(C/'BUILD.json',build);runs=[];summary=[];audio=[]
for rate in [44100,48000,96000,192000,384000]:
 for seconds in [.005,.02,.08,.25,.75]:
  prefix=int(rate*seconds/32)*32;dur={'H0':[],'H1':[]}
  for rep in range(7):
   for label in (['H0','H1'] if rep%2==0 else ['H1','H0']):
    y=np.zeros((32,2),np.float32);ns=libs[label].diagnose_wake(rate,prefix,y);assert np.isfinite(y).all();runs.append({'index':len(audio),'rate':rate,'prefix':prefix,'repeat':rep,'label':label,'ns':ns,'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest()});audio.append(y);dur[label].append(ns)
  summary.append({'rate':rate,'prefix':prefix,'dur':dur})
actual=np.stack(audio);expected=np.load(O.parent/'cpu/audio.npy');assert actual.tobytes()==expected.tobytes(),'Exact scalar callback parity required before any deadline metrics'
runner.dump(C/'CALLBACK-PARITY-BEFORE-METRICS.json',{'arrays':len(audio),'all_wordexact':True,'scalar_audio_file_sha256':runner.sha(O.parent/'cpu/audio.npy'),'actual_raw_sha256':hashlib.sha256(actual.tobytes()).hexdigest()})
summary=[{'rate':r['rate'],'prefix':r['prefix'],'maximum_ns':{k:max(v) for k,v in r['dur'].items()},'deadline_ns':32/r['rate']*1e9,'candidate_deadline_pass':max(r['dur']['H1'])<=32/r['rate']*1e9} for r in summary]
np.save(C/'audio.npy',actual);runner.dump(C/'RESULTS.json',{'runs':runs,'summary':summary,'candidate_deadline_failures':sum(not r['candidate_deadline_pass'] for r in summary),'hardware':'native macOS diagnostic only, no MPC hardware or wrapper guarantee'})
print(json.dumps({'failures':sum(not r['candidate_deadline_pass'] for r in summary),'rows':summary}))
