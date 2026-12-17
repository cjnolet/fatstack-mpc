from pathlib import Path
import json, hashlib, shutil, subprocess, ctypes, difflib
import numpy as np
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent
ROOT=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
PRIOR=ROOT/'measurements/refinement-v20-2026-12-16/control-wake-recovery'
SDK=ROOT/'measurements/refinement-v19-2026-12-16/sleep-target-snap/source209'
RECORDS=ROOT/'measurements/refinement-v22-2026-12-16/color-control-stagnation-audio-screen/RECORDS.json'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(name,x): (OUT/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def metrics(x,y):
 e=x.astype(np.float64)-y.astype(np.float64)
 return {'max_FS':float(np.max(abs(e))), 'rms_FS':float(np.sqrt(np.mean(e*e))), 'passes_1e_6':bool(np.max(abs(e))<=1e-6)}
def main():
 source=(PRIOR/'control-wake-recovery/model.cpp').read_text()
 assert hashlib.sha256(source.encode()).hexdigest()=='677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6'
 moves='''                colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),controlDecay);
                colorGainState=smoothFloat(colorGainState,static_cast<float>(targetColorGain),controlDecay);
'''
 point='                p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);\n'
 assert source.count(moves)==source.count(point)==1
 candidate=source.replace(moves,'').replace(point,point+moves)
 (OUT/'H0.cpp').write_text(source);(OUT/'H1.cpp').write_text(candidate)
 (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),candidate.splitlines(True),fromfile='H2',tofile='previous-smoother-target')))
 records=json.loads(RECORDS.read_text())['records']
 files={str(p):sha(p) for p in [Path(__file__),RECORDS,PRIOR/'control-wake-recovery/model.cpp',PRIOR/'control-wake-recovery/bridge.cpp']}
 for item in records:
  r=item['record']
  for field in ['input','reference']: files[r[field]]=sha(r[field])
  cache=PRIOR/'renders/candidate'/r['key']; files[str(cache)]=sha(cache)
 dump('FROZEN-BEFORE.json',{'hypothesis':'Color targets consume previous smoother sample; smooth state advances after coefficient emission. Global32 epoch/interpolation and all other behavior remain H2. One fixed source, no fitted constants.', 'selection':'Six existing known96k/immediate/Gain1 cases C25/C100 x F0/F50/F100. Not unseen validation.', 'gate':'At least1percent lower full raw RMS AND maximum on every C25; strict no-regression full RMS/max on all six; no exact/numeric pass loss. Reject on any failure.', 'source_sha256':{'H0':sha(OUT/'H0.cpp'),'H1':sha(OUT/'H1.cpp')},'files':files})
 apis={}
 for label in ['H0','H1']:
  build=OUT/label;build.mkdir(exist_ok=True)
  shutil.copyfile(OUT/(label+'.cpp'),build/'model.cpp')
  shutil.copyfile(PRIOR/'control-wake-recovery/bridge.cpp',build/'bridge.cpp')
  for header in ['FastApproxMath.h','FloatGainMapping.h']:shutil.copyfile(SDK/header,build/header)
  shutil.copytree(SDK/'framework',build/'framework',dirs_exist_ok=True)
  cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(build),'-I',str(build/'framework'),str(build/'bridge.cpp'),'-o',str(build/'render.dylib')]
  result=subprocess.run(cmd,capture_output=True,text=True)
  (build/'compile.log').write_text(result.stdout+result.stderr)
  assert result.returncode==0,result.stderr
  dump(label+'/BUILD.json',{'command':cmd,'library_sha256':sha(build/'render.dylib'),'model_sha256':sha(build/'model.cpp')})
  lib=ctypes.CDLL(str(build/'render.dylib')); fn=lib.render_schedule
  fp=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ip=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
  fn.argtypes=[ctypes.c_int,fp,fp,fp,ctypes.c_int,ip,fp,ctypes.c_int,ctypes.c_double];fn.restype=ctypes.c_int
  apis[label]=(lib,fn)
 rows=[]
 for item in records:
  r=item['record']; sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);gr,gold=wavfile.read(PRIOR/'renders/candidate'/r['key'])
  assert sr==rr==gr==r['rate']; assert not r['events']
  arrays={}; row={'key':r['key'],'source_record':r,'metrics':{}}
  for label,(_,fn) in apis.items():
   y=np.empty_like(x);initial=np.asarray(r['initial'],np.float32)
   status=fn(len(x),np.ascontiguousarray(x),y,initial,0,np.empty(0,np.int32),np.empty(0,np.float32),r['block'],float(sr))
   assert status==0; assert np.isfinite(y).all()
   arrays[label]=y;row['metrics'][label]=metrics(y,ref)
   if label=='H0':assert y.tobytes()==gold.tobytes(),r['key']
   dest=OUT/'audio'/label/r['case'];dest.mkdir(parents=True,exist_ok=True);wavfile.write(dest/'probe.wav',sr,y)
  row['baseline_exact_current_H2']=True
  row['candidate_vs_baseline']=metrics(arrays['H1'],arrays['H0'])
  row['relative_improvement']={key:1-row['metrics']['H1'][key]/row['metrics']['H0'][key] for key in ['max_FS','rms_FS']}
  rows.append(row);print(r['key'],row['metrics'],flush=True)
 c25=[r for r in rows if r['source_record']['initial'][2]==.25]
 targeted=all(r['relative_improvement'][key]>=.01 for r in c25 for key in ['max_FS','rms_FS'])
 nonregression=all(r['metrics']['H1'][key]<=r['metrics']['H0'][key] for r in rows for key in ['max_FS','rms_FS'])
 for p,h in files.items():assert sha(p)==h,p
 results={'decision':'PROMISING_SCREEN_ONLY' if targeted and nonregression else 'REJECT_NO_PROMOTION','all_H0_byte_exact':True,'c25_material_improvement':targeted,'all_six_nonregression':nonregression,'rows':rows,'scope':'Known selection data only; complete raw stereo without alignment, trimming, gain fitting or normalization. No new reference capture or product change.'}
 dump('RESULTS.json',results)
 lines=['# Color smoother evaluation order experiment','','Decision: **'+results['decision']+'**. '+results['scope'],'','H0 is accepted H2 raw677. H1 moves only the two Color smoother advances after coefficient emission, preserving target formulas and global32 phase. Its targets therefore use previous-sample control state.','', 'All six H0 recordings reproduce current H2 cached words exactly.','', '| Case | Baseline RMS | Candidate RMS | Baseline max | Candidate max |','|---|---:|---:|---:|---:|']
 for row in rows:
  a,b=row['metrics']['H0'],row['metrics']['H1'];lines.append(f"| {row['source_record']['case']} | {a['rms_FS']:.10g} | {b['rms_FS']:.10g} | {a['max_FS']:.10g} | {b['max_FS']:.10g} |")
 lines+=['','The strict six-record gate requires at least1% improvement in both complete RMS and max for each C25 and no strict regression on any of six. Every failure is retained in RESULTS.json. This is not a listening test or evidence of perceptual equality.','', 'Reproduce using `"/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python" run.py`. Native source, exact patch, compile commands, input hashes and full output WAVs are retained locally.']
 (OUT/'REPORT.md').write_text('\n'.join(lines)+'\n')
 print(results['decision'],flush=True)
if __name__=='__main__':main()
