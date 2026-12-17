from pathlib import Path
import sys,json,ctypes,shutil,subprocess,hashlib
import numpy as np
from scipy.io import wavfile
D=Path(__file__).resolve().parent;S=D.parent/'shared';sys.path.insert(0,str(S));import runner
base=(S/'baseline.cpp').read_text();records=runner.datasets();train_indices=[41,42,45,46]
protocol={'mechanism':'One global physical RBJ Color bandwidth in octaves; only literal 1.893 changes. No output gain fit.', 'train_indices':train_indices,'train_ids':[records[i]['id'] for i in train_indices], 'known_validation':'All other 155 shared records; all44100/96000, all event histories, 48k Color0,.019,.089,.25,1 held out. Existing known selection/regression data, not independent unseen validation.', 'objective':'Arithmetic mean across four train records of full raw stereo mean squared reference error. No alignment, normalization, trimming, weighting, or output gain.', 'selection':'Evaluate fixed grid [1.890,1.892,1.893,1.894,1.896]. If minimum grid point interior, fit quadratic through its two neighbors and itself; evaluate vertex only if curvature positive and vertex within neighbors and differs from all grid values. Select minimum objective NONBASELINE value from grid/vertex, ties smaller distance to1.893 then smaller value. Baseline retained for comparison and rejection; freeze selected literal before known-validation output. No postvalidation tuning.', 'strict_gate':'Finite; all159 H0 goldens exact; every fullraw peak and RMS nonregression, no lost1e-6FS pass. Any failure rejects.', 'prospective_additional_engineering_gate':'Each record candidate RMS and peak error increase <=1e-6FS and no lost1e-6FS passes. Strict outcome remains explicit.', 'prior_work':'Prior20 experiments04 FMA,06 half-angle,07 residual,11 public sinh changed numerical realization; here preserve all arithmetic and fit scalar bandwidth only. Prior v8 posthoc-high-color-public-nodes/probe.py treated1.893 as coarse model; no prior coefficient or reference-node fit imported.'}
runner.dump(D/'PROTOCOL.json',protocol);runner.dump(D/'RECORDS.json',records)
files=[Path(__file__),D/'PROTOCOL.json',D/'RECORDS.json',S/'runner.py',S/'baseline.cpp',S/'bridge.cpp',S/'FastApproxMath.h',S/'DATASETS.json']
files += [Path(r[k]) for r in records for k in ['input','reference','golden'] if r.get(k)]
runner.dump(D/'FROZEN-BEFORE-FIT.json',{'before_candidate_output':True,'files':{str(p):runner.sha(p) for p in files}})
arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');evaluations=[]
def evaluate(bw):
 n=len(evaluations);out=D/'fit'/f'{n:02d}';out.mkdir(parents=True);src=base.replace('* 1.893 *','* '+repr(float(bw))+' *');assert src!=base or bw==1.893
 (out/'model.cpp').write_text(src)
 for f in ['bridge.cpp','FastApproxMath.h']:shutil.copyfile(S/f,out/f)
 cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(runner.SDK),str(out/'bridge.cpp'),'-o',str(out/'render.dylib')]
 runner.dump(out/'BEFORE.json',{'bandwidth':bw,'source_sha':runner.sha(out/'model.cpp'),'command':cmd});p=subprocess.run(cmd,capture_output=True,text=True);(out/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
 lib=ctypes.CDLL(str(out/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];rows=[]
 for i in train_indices:
  r=records[i];sr,x=wavfile.read(r['input']);_,ref=wavfile.read(r['reference']);x=np.ascontiguousarray(x,np.float32);y=np.empty_like(x);initial=np.array([r['case']['parameters'][k] for k in ['Output','Fatness','Color','Gain']],np.float32)
  assert lib.render_schedule(len(x),x,y,initial,0,np.array([],np.int32),np.array([],np.float32),r['block'],float(sr))==0;assert np.isfinite(y).all();np.save(out/f'{i:03d}.npy',y)
  rows.append({'index':i,'metrics':runner.metric(y,ref),'mse':float(np.mean((y.astype(float)-ref.astype(float))**2))})
 value=float(np.mean([r['mse'] for r in rows]));e={'bandwidth':float(bw),'objective':value,'rows':rows,'output':str(out),'library_sha':runner.sha(out/'render.dylib')};evaluations.append(e);runner.dump(out/'RESULTS.json',e);print('FIT',bw,value,flush=True);return value
xs=[1.890,1.892,1.893,1.894,1.896];ys=[evaluate(x) for x in xs];best=int(np.argmin(ys))
if 0<best<len(xs)-1:
 xx=np.array(xs[best-1:best+2])-1.893;yy=np.array(ys[best-1:best+2]);a,b,c=np.polyfit(xx,yy,2);vertex=float(1.893-b/(2*a))
 if a>0 and xs[best-1]<vertex<xs[best+1] and vertex not in xs:evaluate(vertex)
selected=min([e for e in evaluations if e['bandwidth']!=1.893],key=lambda e:(e['objective'],abs(e['bandwidth']-1.893),e['bandwidth']));runner.dump(D/'FIT-RESULTS.json',{'evaluations':evaluations,'selected':selected})
candidate=base.replace('* 1.893 *','* '+repr(selected['bandwidth'])+' *');(D/'candidate.cpp').write_text(candidate);runner.dump(D/'SELECTION-FROZEN.json',{'selected':selected,'candidate_sha256':runner.sha(D/'candidate.cpp'),'protocol_sha256':runner.sha(D/'PROTOCOL.json'),'before_known_validation_output':True})
result=runner.trial(D/'trial',candidate,protocol,records)
for p,h in json.loads((D/'FROZEN-BEFORE-FIT.json').read_text())['files'].items():assert runner.sha(p)==h,p
rows=result['rows'];deltas=[]
for r in rows:
 b,c=[r['models'][k]['full'] for k in ['H0','H1']];deltas.append({'index':r['index'],'id':r['id'],'split':'train' if r['index'] in train_indices else 'known-validation','rms_delta':c['rms_FS']-b['rms_FS'],'peak_delta':c['peak_FS']-b['peak_FS'],'strict':r['nonregression'],'engineering':c['rms_FS']-b['rms_FS']<=1e-6 and c['peak_FS']-b['peak_FS']<=1e-6 and (not b['pass_1e_6'] or c['pass_1e_6'])})
runner.dump(D/'GATES.json',{'strict_pass':all(x['strict'] for x in deltas),'engineering_pass':all(x['engineering'] for x in deltas),'rows':deltas})
print('DONE',flush=True)
