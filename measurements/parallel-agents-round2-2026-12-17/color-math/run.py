"""Isolate Float32 Color trigonometric nodes, known selection data only."""
from pathlib import Path
import ctypes,difflib,hashlib,json,shutil,subprocess,sys
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
REPO=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
DATA=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
PREV=DATA/'measurements/refinement-v22-2026-12-16/color-raw-six-double-normalization'
SDK=DATA/'measurements/refinement-v19-2026-12-16/sleep-target-snap/source209'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def prepare():
 assert not (OUT/'FROZEN-BEFORE.json').exists()
 source=(REPO/'plugins/Fatstack/src/Fatstack.cpp').read_text()
 assert sha(REPO/'plugins/Fatstack/src/Fatstack.cpp')=='677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6'
 point='    const double w = 2 * pi * std::min(frequency, rate * .45) / rate, sine = std::sin(w), cosine = std::cos(w);'
 replacement='''    const double w = 2 * pi * std::min(frequency, rate * .45) / rate;
    // Private node-isolation study: Float32 trig, inherited Double remainder.
    const float trigArgument = static_cast<float>(w);
    const double sine = std::sin(trigArgument), cosine = std::cos(trigArgument);'''
 assert source.count(point)==1
 candidate=source.replace(point,replacement)
 (OUT/'H0.cpp').write_text(source);(OUT/'H1.cpp').write_text(candidate)
 (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),candidate.splitlines(True),fromfile='accepted H2 Double trig',tofile='private Float32 trig nodes')))
 records=json.loads((PREV/'RECORDS.json').read_text())['records'];assert len(records)==6
 dump(OUT/'RECORDS.json',records)
 dump(OUT/'PROTOCOL.json',{'hypothesis':'Round only the Color angular trigonometric input to Float32, evaluate std::sin(float)/std::cos(float), promote those outputs to Double; retain Double w for bandwidth argument and all downstream Double amplitude/sinh/normalization, interpolation and audio kernel. One fixed node-isolation hypothesis, no fitted constants.', 'motivation':'Low-frequency normalized pole/zero sensitivity may originate in trigonometric-node precision rather than full-target Float storage or joint all-Float arithmetic. This separates those previously rejected hypotheses.', 'prior_review':'All-Float target/state graphs and separate Float amplitude/final normalized target storage tested previously and rejected. Bounded tools/report search found no exact isolated trig-node test; no claim to exhaustive proof of novelty.', 'selection':'Six existing V22 records,96kHz,C25/C100,Fatness0/50/100,Gain normalized1,block128. Known selection data, not fresh validation.', 'primary':'Full raw stereo recordings without alignment, gain fitting, normalization, compensation or trim. Post100ms retained as labeled diagnostic.', 'gates':['Every freshly compiled H0 sample word must match accepted cached H2 before any H1 output.','All H1 outputs finite.','Every C25 full peak and RMS must improve >=1%.','No strict full peak/RMS regression or lost1e-6 pass on any of six cases.','Failure rejects without another variant or relaxed gate.'],'unchanged':'Control math, targets except trig node precision, frequency law, first wake, coefficient update phase/interpolation, audio filter state, HPs, compressor, gains, limiter, IDs and latency. No product or device change.'})
 paths=[Path(__file__),OUT/'H0.cpp',OUT/'H1.cpp',OUT/'H1.patch',OUT/'PROTOCOL.json',OUT/'RECORDS.json',PREV/'RECORDS.json',REPO/'plugins/Fatstack/src/Fatstack.cpp']
 for model in ['H0','H1']:
  folder=OUT/'build'/model;folder.mkdir(parents=True)
  shutil.copyfile(OUT/(model+'.cpp'),folder/'model.cpp');shutil.copyfile(PREV/'models/baseline/bridge.cpp',folder/'bridge.cpp')
  for n in ['FastApproxMath.h','FloatGainMapping.h']:shutil.copyfile(REPO/'plugins/Fatstack/src'/n,folder/n)
  paths.extend(f for f in folder.iterdir() if f.is_file())
 for r in records:
  paths.extend(Path(r['record'][k]) for k in ['input','reference']);paths.append(Path(r['accepted_H2_cache']['path']))
 dump(OUT/'FROZEN-BEFORE.json',{'before_build_or_audio':True,'source_checkpoint':subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip(),'files':{str(f):sha(f) for f in paths},'python':sys.executable,'compiler':subprocess.check_output(['clang++','--version'],text=True)})
def check():
 for f,h in json.loads((OUT/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(f)==h,f
def build():
 check();commands={}
 for model in ['H0','H1']:
  p=OUT/'build'/model
  cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(SDK),'-I',str(SDK/'framework'),str(p/'bridge.cpp'),'-o',str(p/'render.dylib')]
  result=subprocess.run(cmd,text=True,capture_output=True);(p/'compile.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
  commands[model]={'command':cmd,'library_sha256':sha(p/'render.dylib')}
 dump(OUT/'BUILD.json',commands)
def metric(y,r):
 e=y.astype(np.float64)-r.astype(np.float64)
 return {'peak_FS':float(np.max(abs(e))),'rms_FS':float(np.sqrt(np.mean(e*e))),'pass_1e_6':bool(np.max(abs(e))<=1e-6)}
def evaluate():
 check();records=json.loads((OUT/'RECORDS.json').read_text());rows=[]
 for r in records:rows.append({'key':r['record']['key'],'C25_target':r['C25_target'],'models':{}})
 for model in ['H0','H1']:
  lib=ctypes.CDLL(str(OUT/'build'/model/'render.dylib'));arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
  lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,ints,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int
  for i,old in enumerate(records):
   r=old['record'];rate,x=wavfile.read(r['input']);sr,ref=wavfile.read(r['reference']);_,cache=wavfile.read(old['accepted_H2_cache']['path'])
   assert rate==sr==r['rate'] and x.shape==ref.shape==cache.shape and not r['events']
   x=np.ascontiguousarray(x,np.float32);y=np.empty_like(x);init=np.array(r['initial'],np.float32)
   assert lib.render_schedule(len(x),x,y,init,0,np.empty(0,np.int32),np.empty(0,np.float32),r['block'],float(rate))==0
   assert np.isfinite(y).all()
   if model=='H0':assert y.tobytes()==cache.tobytes(),r['key']
   dest=OUT/'audio'/model;dest.mkdir(parents=True,exist_ok=True);wavfile.write(dest/f'{i}.wav',rate,y)
   rows[i]['models'][model]={'full':metric(y,ref),'post100ms':metric(y[rate//10:],ref[rate//10:]),'H2_words_exact':bool(y.tobytes()==cache.tobytes()),'sha256_raw':hashlib.sha256(y.tobytes()).hexdigest()}
  if model=='H0':dump(OUT/'BASELINE-PARITY.json',{'all6_baseline_H2_words_exact':True,'channel_words':6*624000*2})
 for row in rows:
  b=row['models']['H0']['full'];c=row['models']['H1']['full']
  row['rms_improvement_percent']=100*(1-c['rms_FS']/b['rms_FS']);row['peak_improvement_percent']=100*(1-c['peak_FS']/b['peak_FS'])
  row['target_gate']=not row['C25_target'] or (c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS'])
  row['nonregression_gate']=c['rms_FS']<=b['rms_FS'] and c['peak_FS']<=b['peak_FS'] and (not b['pass_1e_6'] or c['pass_1e_6'])
 check();passed=all(r['target_gate'] and r['nonregression_gate'] for r in rows)
 dump(OUT/'RESULTS.json',{'decision':'PASS_SELECTION_REQUIRES_BROADER_VALIDATION' if passed else 'REJECT_NO_PROMOTION','baseline_all_cache_words_exact':True,'all_outputs_finite':True,'selection_only':True,'rows':rows})
 print(json.dumps({'decision':'PASS' if passed else 'REJECT','rows':[{'key':r['key'],'rms_improvement_percent':r['rms_improvement_percent'],'peak_improvement_percent':r['peak_improvement_percent'],'baseline':r['models']['H0']['full'],'candidate':r['models']['H1']['full']} for r in rows]},indent=2))
if __name__=='__main__':{'prepare':prepare,'build':build,'evaluate':evaluate}[sys.argv[1]]()
