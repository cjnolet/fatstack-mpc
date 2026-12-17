from pathlib import Path
import json,hashlib,shutil,subprocess,ctypes,difflib
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
R=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
D=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
V=D/'measurements/refinement-v21-2026-12-16/control-wake-catchup'
E=V/'executor'
SDK=D/'measurements/refinement-v19-2026-12-16/sleep-target-snap/source209'
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare():
 assert not (O/'AUDIO-FROZEN-BEFORE.json').exists()
 assert json.loads((O/'HELPER-RESULTS.json').read_text())['all_exact']
 records=[r for r in json.loads((E/'KNOWN-994-v2.json').read_text())['records'] if r['panel']=='prefix48' and r['row']['repeat']=='A']
 assert len(records)==24
 for q in records:q['H3_cache']=str((E/'renders/known'/q['key']).with_suffix('.returned.npy'))
 dump(O/'AUDIO-RECORDS.json',records)
 h2=(R/'plugins/Fatstack/src/Fatstack.cpp').read_text();h3=(V/'h3/model.cpp').read_text()
 old=(V/'HELPER.cpp.txt').read_text().strip();assert h3.count(old)==1
 h4=h3.replace('#include "mpc_plugin.h"','#include "accelerator.h"\n#include "mpc_plugin.h"').replace(old,'float smoothFloatSteps(float seed,float target,float decay,uint64_t steps) { return replayPlateaus(seed,target,decay,steps); }')
 (O/'H4.patch').write_text(''.join(difflib.unified_diff(h3.splitlines(True),h4.splitlines(True),fromfile='prior H3 exact scalar replay',tofile='private H4 exact ULP plateau replay')))
 paths=[O/'run_audio.py',O/'accelerator.h',O/'AUDIO-RECORDS.json',O/'H4.patch',O/'HELPER-RESULTS.json',R/'plugins/Fatstack/src/Fatstack.cpp',V/'h3/model.cpp']
 for label,s in [('H2',h2),('H3',h3),('H4',h4)]:
  folder=O/'build'/label;folder.mkdir(parents=True)
  (folder/'model.cpp').write_text(s)
  for name in ['FastApproxMath.h','FloatGainMapping.h']:shutil.copyfile(R/'plugins/Fatstack/src'/name,folder/name)
  shutil.copyfile(V/'h3/bridge.cpp',folder/'bridge.cpp');shutil.copyfile(O/'accelerator.h',folder/'accelerator.h')
  paths.extend(p for p in folder.iterdir() if p.is_file())
 for q in records:
  for k in ['input','reference','h2']:paths.append(Path(q[k]['path']))
  paths.append(Path(q['H3_cache']))
 dump(O/'AUDIO-FROZEN-BEFORE.json',{'files':{str(p):sha(p) for p in paths},'before_audio_build_or_PCM_reads':True,'scope':'24 previously known prefix48 records, repeatA, all3arms, all8prefixes; raw full recordings. H4 must match H3 exactly, H2/H3 must match retained caches. No new reference or unseen validation.'})
def check():
 for p,h in json.loads((O/'AUDIO-FROZEN-BEFORE.json').read_text())['files'].items():assert sha(Path(p))==h,p
def build():
 check();commands=[]
 for label in ['H2','H3','H4']:
  p=O/'build'/label
  cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(SDK),'-I',str(SDK/'framework'),str(p/'bridge.cpp'),'-o',str(p/'render.dylib')]
  r=subprocess.run(cmd,text=True,capture_output=True);(p/'compile.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr;commands.append({'model':label,'command':cmd,'library_sha256':sha(p/'render.dylib')})
 dump(O/'AUDIO-BUILDS.json',commands)
def metric(a,b):
 e=a.astype(np.float64)-b.astype(np.float64)
 return {'peak_FS':float(np.max(abs(e))),'rms_FS':float(np.sqrt(np.mean(e*e))),'pass_1e_6':bool(np.max(abs(e))<=1e-6)}
def run():
 check();libs={};arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
 for label in ['H2','H3','H4']:
  lib=ctypes.CDLL(str(O/'build'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
 rows=[]
 for i,q in enumerate(json.loads((O/'AUDIO-RECORDS.json').read_text())):
  r=q['row'];rate,x=wavfile.read(q['input']['path']);rs,ref=wavfile.read(q['reference']['path']);_,h2=wavfile.read(q['h2']['path']);h3=np.load(q['H3_cache']);assert x.shape==ref.shape==h2.shape==h3.shape
  xs=np.ascontiguousarray(x,np.float32);init=np.array(r['initial'],np.float32);events=r['events'];frames=np.array([e['frame'] for e in events],np.int32);vals=np.array([e['values'] for e in events],np.float32).ravel()
  row={'index':i,'key':q['key'],'rate':rate,'prefix':r['prefix'],'kind':r['kind'],'models':{}}
  out={}
  for label in ['H2','H3','H4']:
   y=np.empty_like(xs);status=libs[label].render_schedule(len(xs),xs,y,init,len(events),frames,vals,r['block'],float(rate));assert status==0 and np.isfinite(y).all()
   if label=='H2':assert y.tobytes()==h2.tobytes()
   if label=='H3':assert y.tobytes()==h3.tobytes()
   if label=='H4':assert y.tobytes()==out['H3'].tobytes()
   dest=O/'audio'/label;dest.mkdir(parents=True,exist_ok=True);wavfile.write(dest/f'{i:02d}.wav',rate,y)
   row['models'][label]={'full':metric(y,ref),'sha256_raw':hashlib.sha256(y.tobytes()).hexdigest()};out[label]=y
  row['H4_H3_words_exact']=out['H4'].tobytes()==out['H3'].tobytes();row['H3_H2_changed_words']=int(np.count_nonzero(out['H3'].view(np.uint32)!=out['H2'].view(np.uint32)))
  rows.append(row);print(i,q['key'],row['H4_H3_words_exact'],flush=True)
 check();dump(O/'AUDIO-RESULTS.json',{'rows':rows,'all_H2_H3_cached_words_exact':True,'all24_H4_H3_complete_words_exact':all(r['H4_H3_words_exact'] for r in rows),'all_finite':True,'H3_audio_improvement_preexisting_not_attributable_to_accelerator':True,'promotion':False,'no_callback_budget_claim':True})
if __name__=='__main__':
 import sys
 {'prepare':prepare,'build':build,'run':run}[sys.argv[1]]()
