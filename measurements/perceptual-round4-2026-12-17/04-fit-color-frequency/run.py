from pathlib import Path
import sys,json,hashlib,ctypes,subprocess,shutil,itertools,time
import numpy as np
from scipy.io import wavfile
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared';sys.path.insert(0,str(SHARED))
import runner_store as runner
import perceptual

def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
records=runner.datasets()
extra_source=HERE.parent.parent/'fatstack-parallel-round2-20261217/sample-rates/RECORDS.json'
extra=[]
for r in json.loads(extra_source.read_text()):
 extra.append({'id':f"sample-rates/{r['index']:02d}/{r['rate']}/{r['case']}/{r['probe']}",'cohort':'known_sample_rates','rate':r['rate'],'block':r['block'],'input':r['input'],'reference':r['reference'],'case':{'name':r['case'],'parameters':dict(zip(['Output','Fatness','Color','Gain'],r['initial']))}})
train=[r for r in records if r['rate']==48000 and r['case']['parameters']['Fatness']==0 and r['case']['parameters']['Color']>0 and not r['case'].get('events')]
trainids={r['id'] for r in train}
validation=[r for r in records+extra if r['id'] not in trainids]
points=[(6680.,3.219)]+list(itertools.product([6400.,6680.,6960.],[3.15,3.22,3.29]))
protocol={'experiment':'04 global Color frequency physical parameter identification','law':'40.f + span(float) * fatstackMath::pow(float(color), exponent(float))','fixed_offset_Hz':40,'bounds':{'span':[6400,6960],'exponent':[3.15,3.29]},'budget_evaluations':10,'search':'fixed 3x3 endpoint/midpoint grid plus explicit original baseline; no optimizer','points':points,'objective':'equal-weight mean shared perceptual loss on active training records only','selection':'lowest training mean; exact ties retain baseline then first declared point; baseline retained if no strict train improvement','train_ids':[r['id'] for r in train],'known_validation_ids':[r['id'] for r in validation],'validation':'all remaining known159 and known extra16; only evaluated after constant source selection; no retuning','no_gain_alignment_normalization_fit':True,'historical':'Prior constant-Q/bandwidth, realization and color smoothing experiments rejected strict gates; failures retained. This experiment changes only global span/exponent physical constants.','screen':'PERCEPTUAL-PROTOCOL.md, pragmatic heuristic only; no inaudibility inference'}
dump(HERE/'PROTOCOL.json',protocol);dump(HERE/'TRAIN.json',train);dump(HERE/'KNOWN-VALIDATION.json',validation)
base=(SHARED/'baseline.cpp').read_text()
needle='6680.f * fatstackMath::pow(static_cast<float>(color), 3.219f)'
assert base.count(needle)==1
adjustable=base.replace('double colorFrequency(double color) {','float fitSpan = 6680.f, fitExponent = 3.219f;\ndouble colorFrequency(double color) {').replace(needle,'fitSpan * fatstackMath::pow(static_cast<float>(color), fitExponent)')
build=HERE/'fit-build';build.mkdir()
(build/'model.cpp').write_text(adjustable)
(build/'bridge.cpp').write_text((SHARED/'bridge.cpp').read_text()+'\nextern "C" __attribute__((visibility("default"))) void set_fit(float s, float e) { fitSpan=s; fitExponent=e; }\n')
shutil.copyfile(SHARED/'FastApproxMath.h',build/'FastApproxMath.h')
files=[extra_source,Path(__file__),HERE/'PROTOCOL.json',HERE/'TRAIN.json',HERE/'KNOWN-VALIDATION.json',SHARED/'baseline.cpp',SHARED/'runner_store.py',SHARED/'runner.py',SHARED/'perceptual.py',SHARED/'bridge.cpp',SHARED/'FastApproxMath.h',HERE.parent/'COMMON.md',HERE.parent/'PERCEPTUAL-PROTOCOL.md']+list(build.iterdir())
for r in records+extra:
 files += [Path(r[k]) for k in ['input','reference','golden'] if r.get(k)]
for name in ['mpc_plugin.h','mpc_vst2_abi.h','mpc_resources.h']:files.append(runner.SDK/name)
freeze={str(p):sha(p) for p in files}
dump(HERE/'FROZEN-BEFORE-FIT.json',{'before_native_predictions_or_training_loss':True,'files':freeze,'frozen_rule':protocol})
cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(runner.SDK),str(build/'bridge.cpp'),'-o',str(build/'render.dylib')]
p=subprocess.run(cmd,capture_output=True,text=True);(build/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
dump(build/'BUILD.json',{'command':cmd,'library_sha256':sha(build/'render.dylib')})
lib=ctypes.CDLL(str(build/'render.dylib'));arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int
lib.set_fit.argtypes=[ctypes.c_float,ctypes.c_float]
prepared=[]
for r in train:
 sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);assert sr==rr==48000
 prepared.append((r,np.ascontiguousarray(x,np.float32),ref,np.array([r['case']['parameters'][k] for k in ['Output','Fatness','Color','Gain']],np.float32)))
evals=[]
for n,(span,exponent) in enumerate(points):
 lib.set_fit(span,exponent);rows=[]
 for r,x,ref,initial in prepared:
  y=np.empty_like(x);assert lib.render_schedule(len(x),x,y,initial,0,np.array([],np.int32),np.array([],np.float32),r['block'],48000.)==0
  assert np.isfinite(y).all()
  if n==0 and r.get('golden'):assert y.tobytes()==perceptual.load_array(r['golden']).tobytes(),r['id']
  feat=perceptual.features(y,ref,48000)
  rows.append({'id':r['id'],'features':feat})
 loss=float(np.mean([r['features']['loss_dB_heuristic'] for r in rows if r['features']['active']]))
 evals.append({'span':span,'exponent':exponent,'loss':loss,'rows':rows});dump(HERE/'FIT-EVALUATIONS.json',evals);print('FIT',n,span,exponent,loss,flush=True)
best=min(range(len(evals)),key=lambda i:evals[i]['loss']);span,exponent=points[best]
candidate=base if best==0 else base.replace(needle,f'{span:.9g}f * fatstackMath::pow(static_cast<float>(color), {exponent:.9g}f)')
# Always valid C++ float literals, including integer span.
if best: candidate=candidate.replace(f'{span:.9g}f *',f'{span:.1f}f *')
(HERE/'SELECTED.cpp').write_text(candidate)
dump(HERE/'SELECTED-BEFORE-VALIDATION.json',{'index':best,'span':span,'exponent':exponent,'baseline_loss':evals[0]['loss'],'selected_loss':evals[best]['loss'],'source_sha256':sha(HERE/'SELECTED.cpp'),'no_validation_outputs_examined':True,'selected_constant_source':True})
for p,h in freeze.items():assert sha(Path(p))==h,p
result=runner.trial(HERE/'trial',candidate,protocol,records=records+extra)
print('START PROXY',flush=True)
scores=perceptual.trial_scores(HERE/'trial');print('PROXY',scores['status'],scores['baseline_mean_loss_dB'],scores['candidate_mean_loss_dB'],flush=True)
for p,h in freeze.items():assert sha(Path(p))==h,p
assert sha(HERE/'SELECTED.cpp')==json.loads((HERE/'SELECTED-BEFORE-VALIDATION.json').read_text())['source_sha256']
dump(HERE/'VERIFIED-FREEZES.json',{'all_input_source_protocol_script_hashes_unchanged':True,'selected_source_unchanged':True})
