from pathlib import Path
import sys,json,subprocess,ctypes,gzip,hashlib,importlib.util
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;W=O.parents[1];SDK=W/'FATSTACK-build/mpc-plugin-builder-sdk/framework'
spec=importlib.util.spec_from_file_location('proxy',O.parent/'shared/perceptual.py');proxy=importlib.util.module_from_spec(spec);spec.loader.exec_module(proxy)
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
dump(O/'NATIVE-SCRIPT-FREEZE.json',{'sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'before_native_compile_and_audio':True})
arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');libs={};builds=[]
for label in ['H0','H1']:
 d=O/'native'/label;cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')];q=subprocess.run(cmd,capture_output=True,text=True);(d/'compile.log').write_text(q.stdout+q.stderr);builds.append({'command':cmd,'returncode':q.returncode});dump(O/'NATIVE-BUILD.json',builds);assert q.returncode==0
 lib=ctypes.CDLL(str(d/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,ints,arr,ctypes.c_int,ctypes.c_double];libs[label]=lib
rows=json.loads((O/'RECORDS.json').read_text());results=[];keys=['Output','Fatness','Color','Gain'];goldens=0
for i,r in enumerate(rows):
 sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);assert sr==rr==r['rate'];x=np.ascontiguousarray(x,np.float32);ys={};metrics={}
 for label,lib in libs.items():
  c=r[label+'_case'];cur=dict(c['parameters']);initial=np.array([cur[k] for k in keys],np.float32);ef=[];ev=[]
  for e in c.get('events',[]):cur.update(e['parameters']);ef.append(e['frame']);ev.extend(cur[k] for k in keys)
  y=np.empty_like(x);assert lib.render_schedule(len(x),x,y,initial,len(ef),np.array(ef,np.int32),np.array(ev,np.float32),r['block'],float(sr))==0;assert np.isfinite(y).all()
  if label=='H0' and r.get('golden'):assert y.tobytes()==proxy.load_array(r['golden']).tobytes(),r['id'];goldens+=1
  d=O/'audio'/label;d.mkdir(exist_ok=True,parents=True)
  with gzip.open(d/f'{i:03d}.npy.gz','wb',compresslevel=3) as f:np.save(f,y)
  ys[label]=y;e=y.astype(float)-ref;metrics[label]={'peak_FS':float(np.max(abs(e))),'rms_FS':float(np.sqrt(np.mean(e*e))),'pass_1e_6':bool(np.max(abs(e))<=1e-6)}
 results.append({'id':r['id'],'cohort':r['cohort'],'models':metrics,'exact_H0_H1':ys['H0'].tobytes()==ys['H1'].tobytes()})
 dump(O/'NATIVE-PROGRESS.json',{'completed':i+1,'goldens_exact':goldens})
dump(O/'RESULTS.json',{'rows':results,'goldens_exact':goldens,'all_finite':True})
r=proxy.trial_scores(O);print(json.dumps({k:v for k,v in r.items() if k!='rows'}))
