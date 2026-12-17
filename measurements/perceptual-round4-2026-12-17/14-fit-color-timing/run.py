from pathlib import Path
import sys,json,hashlib,ctypes,subprocess,shutil,itertools
import numpy as np
from scipy.io import wavfile
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared';sys.path.insert(0,str(SHARED))
import runner_store as runner
import perceptual

def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
records=runner.datasets()
train=[r for r in records if r['rate']==48000 and r['case'].get('events') and np.any(wavfile.read(r['input'])[1])]
trainids={r['id'] for r in train}
validation=[r for r in records if r['id'] not in trainids]
points=[(1.,1.)]+[p for p in itertools.product([.9,1.,1.1],repeat=2) if p!=(1.,1.)]
protocol={'experiment':'14 independent Color frequency and gain time-decay multipliers','law':'dFreq=float(pow(double(controlDecay),mF)); dGain=float(pow(double(controlDecay),mG)); original smoothFloat FMA unchanged. Explicit multiplier==1 bypass preserves original float exactly.','bounds':{'mF':[.9,1.1],'mG':[.9,1.1]},'budget_evaluations':9,'points':points,'objective':'equal weight mean shared perceptual loss on active training records only','selection':'minimum training mean; exact ties retain baseline then declared order; baseline allowed','train_ids':[r['id'] for r in train],'known_validation_ids':[r['id'] for r in validation],'validation':'remaining known159 only after constant source selected and frozen; no retuning','preserve':'all other controls, targets, coefficient ramps and gain/comp shortwake helpers; no gain/alignment/normalization fit or per-setting tables','historical':'Prior power/log Color smoothing, sleep-clock and knob-before-Hz mechanisms failed historical strict gates. This prospective physical time-decay fit is distinct; prior failures unchanged.','screen':'PERCEPTUAL-PROTOCOL.md heuristic, not audibility evidence'}
dump(HERE/'PROTOCOL.json',protocol);dump(HERE/'TRAIN.json',train);dump(HERE/'KNOWN-VALIDATION.json',validation)
base=(SHARED/'baseline.cpp').read_text()
needle='        const double targetFrequency=colorFrequency(color), targetColorGain=8*color;'
freq='colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),controlDecay);'
gain='colorGainState=smoothFloat(colorGainState,static_cast<float>(targetColorGain),controlDecay);'
assert all(base.count(s)==1 for s in [needle,freq,gain])
def source(mf,mg):
 if mf=='1.' and mg=='1.':return base
 insert=needle+'\n        const float decayFreq = ('+mf+' == 1.) ? controlDecay : static_cast<float>(std::pow(double(controlDecay), '+mf+'));\n        const float decayGain = ('+mg+' == 1.) ? controlDecay : static_cast<float>(std::pow(double(controlDecay), '+mg+'));'
 return base.replace(needle,insert).replace(freq,freq.replace(',controlDecay)',',decayFreq)')).replace(gain,gain.replace(',controlDecay)',',decayGain)'))
adjustable='double fitFreq=1.,fitGain=1.;\n'+source('fitFreq','fitGain')
build=HERE/'fit-build';build.mkdir()
(build/'model.cpp').write_text(adjustable)
(build/'bridge.cpp').write_text((SHARED/'bridge.cpp').read_text()+'\nextern "C" __attribute__((visibility("default"))) void set_fit(double f,double g) { fitFreq=f; fitGain=g; }\n')
shutil.copyfile(SHARED/'FastApproxMath.h',build/'FastApproxMath.h')
files=[Path(__file__),HERE/'PROTOCOL.json',HERE/'TRAIN.json',HERE/'KNOWN-VALIDATION.json',SHARED/'baseline.cpp',SHARED/'runner_store.py',SHARED/'runner.py',SHARED/'perceptual.py',SHARED/'bridge.cpp',SHARED/'FastApproxMath.h',HERE.parent/'COMMON.md',HERE.parent/'PERCEPTUAL-PROTOCOL.md']+list(build.iterdir())
for r in records:files.extend(Path(r[k]) for k in ['input','reference','golden'] if r.get(k))
for name in ['mpc_plugin.h','mpc_vst2_abi.h','mpc_resources.h']:files.append(runner.SDK/name)
freeze={str(p):sha(p) for p in files}
dump(HERE/'FROZEN-BEFORE-FIT.json',{'before_native_predictions_or_training_loss':True,'files':freeze,'frozen_rule':protocol})
cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(runner.SDK),str(build/'bridge.cpp'),'-o',str(build/'render.dylib')]
p=subprocess.run(cmd,capture_output=True,text=True);(build/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
dump(build/'BUILD.json',{'command':cmd,'library_sha256':sha(build/'render.dylib')})
lib=ctypes.CDLL(str(build/'render.dylib'));arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int
lib.set_fit.argtypes=[ctypes.c_double,ctypes.c_double]
prepared=[]
for r in train:
 sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);assert sr==rr==48000
 order=['Output','Fatness','Color','Gain'];current=dict(r['case']['parameters']);initial=np.array([current[k] for k in order],np.float32);ef=[];ev=[]
 for event in r['case']['events']:
  current.update(event['parameters']);ef.append(event['frame']);ev.extend(current[k] for k in order)
 prepared.append((r,np.ascontiguousarray(x,np.float32),ref,initial,np.array(ef,np.int32),np.array(ev,np.float32)))
evals=[]
for n,(mf,mg) in enumerate(points):
 lib.set_fit(mf,mg);rows=[]
 for r,x,ref,initial,frames,values in prepared:
  y=np.empty_like(x);assert lib.render_schedule(len(x),x,y,initial,len(frames),frames,values,r['block'],48000.)==0
  assert np.isfinite(y).all()
  if n==0 and r.get('golden'):assert y.tobytes()==perceptual.load_array(r['golden']).tobytes(),r['id']
  rows.append({'id':r['id'],'features':perceptual.features(y,ref,48000)})
 loss=float(np.mean([r['features']['loss_dB_heuristic'] for r in rows if r['features']['active']]))
 evals.append({'mF':mf,'mG':mg,'loss':loss,'rows':rows});dump(HERE/'FIT-EVALUATIONS.json',evals);print('FIT',n,mf,mg,loss,flush=True)
best=min(range(len(evals)),key=lambda i:evals[i]['loss']);mf,mg=points[best]
candidate=source(f'{mf:.1f}',f'{mg:.1f}') if best else base
(HERE/'SELECTED.cpp').write_text(candidate)
dump(HERE/'SELECTED-BEFORE-VALIDATION.json',{'index':best,'mF':mf,'mG':mg,'baseline_loss':evals[0]['loss'],'selected_loss':evals[best]['loss'],'source_sha256':sha(HERE/'SELECTED.cpp'),'no_validation_outputs_examined':True,'selected_constant_source':True})
for p,h in freeze.items():assert sha(Path(p))==h,p
result=runner.trial(HERE/'trial',candidate,protocol,records=records)
scores=perceptual.trial_scores(HERE/'trial');print('PROXY',scores['status'],scores['baseline_mean_loss_dB'],scores['candidate_mean_loss_dB'],flush=True)
for p,h in freeze.items():assert sha(Path(p))==h,p
assert sha(HERE/'SELECTED.cpp')==json.loads((HERE/'SELECTED-BEFORE-VALIDATION.json').read_text())['source_sha256']
dump(HERE/'VERIFIED-FREEZES.json',{'all_input_source_protocol_script_hashes_unchanged':True,'selected_source_unchanged':True})
