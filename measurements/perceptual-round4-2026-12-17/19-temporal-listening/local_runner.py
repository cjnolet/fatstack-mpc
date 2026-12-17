"""Reusable strict owned-DSP experiment runner. Does not mutate shared sources."""
from pathlib import Path
import ctypes,difflib,hashlib,json,shutil,subprocess,gzip,io,os
import numpy as np
from scipy.io import wavfile
HERE=Path(__file__).resolve().parent.parent/'shared'
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/framework')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def datasets():return json.loads((HERE/'DATASETS.json').read_text())
def metric(y,ref):
 e=y.astype(np.float64)-ref.astype(np.float64)
 return {'peak_FS':float(np.max(abs(e))),'rms_FS':float(np.sqrt(np.mean(e*e))),'pass_1e_6':bool(np.max(abs(e))<=1e-6),'exact':y.tobytes()==ref.tobytes()}
def trial(out,candidate,protocol,records=None,extra_headers=None):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 assert not (out/'FROZEN-BEFORE.json').exists(),'Use a fresh folder; never overwrite a frozen trial.'
 records=datasets() if records is None else records
 base=(HERE/'baseline.cpp').read_text();(out/'H0.cpp').write_text(base);(out/'H1.cpp').write_text(candidate)
 (out/'H1.patch').write_text(''.join(difflib.unified_diff(base.splitlines(True),candidate.splitlines(True),fromfile='current main H0',tofile='private candidate H1')))
 dump(out/'PROTOCOL.json',protocol);dump(out/'RECORDS.json',records)
 for label in ['H0','H1']:
  d=out/'build'/label;d.mkdir(parents=True)
  shutil.copyfile(out/(label+'.cpp'),d/'model.cpp');shutil.copyfile(HERE/'bridge.cpp',d/'bridge.cpp');shutil.copyfile(HERE/'FastApproxMath.h',d/'FastApproxMath.h')
  for name,content in (extra_headers or {}).items():(d/name).write_text(content)
 files=[Path(__file__).resolve(),HERE/'runner.py',HERE/'DATASETS.json',HERE/'baseline.cpp',HERE/'bridge.cpp',HERE/'FastApproxMath.h']+[p for p in out.rglob('*') if p.is_file()]
 for name in ['mpc_plugin.h','mpc_vst2_abi.h','mpc_resources.h']:files.append(SDK/name)
 for r in records:
  files.extend(Path(r[k]) for k in ['input','reference','golden'] if r.get(k))
 dump(out/'FROZEN-BEFORE.json',{'before_build_or_candidate_output':True,'files':{str(p):sha(p) for p in files},'strict_gate':'Every fullraw peak/RMS nonregression, no lost1e-6pass, finite, exact main114 H0 golden words. Any regression rejects automatic promotion; selection is not independent validation.'})
 libs={};builds={}
 arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
 for label in ['H0','H1']:
  d=out/'build'/label;cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
  run=subprocess.run(cmd,capture_output=True,text=True);(d/'compile.log').write_text(run.stdout+run.stderr);assert run.returncode==0,run.stderr
  builds[label]={'command':cmd,'library_sha256':sha(d/'render.dylib')};lib=ctypes.CDLL(str(d/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
 dump(out/'BUILD.json',builds);rows=[]
 for i,r in enumerate(records):
  sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);assert sr==rr==r['rate'];x=np.ascontiguousarray(x,np.float32);case=r['case'];p=case['parameters'];order=['Output','Fatness','Color','Gain'];current={k:p[k] for k in order};initial=np.array([current[k] for k in order],np.float32);ef=[];ev=[]
  for event in case.get('events',[]):
   current.update(event['parameters']);ef.append(event['frame']);ev.extend(current[k] for k in order)
  frames=np.array(ef,np.int32);values=np.array(ev,np.float32);row={'index':i,'id':r['id'],'cohort':r['cohort'],'rate':sr,'silence':not bool(np.any(x)),'models':{}}
  for label in ['H0','H1']:
   y=np.empty_like(x);status=libs[label].render_schedule(len(x),x,y,initial,len(ef),frames,values,r['block'],float(sr));assert status==0 and np.isfinite(y).all()
   if label=='H0' and r.get('golden'):
    gp=Path(r['golden']);g=np.load(gp,allow_pickle=False) if gp.suffix=='.npy' else wavfile.read(gp)[1];assert y.tobytes()==g.tobytes(),r['id']
   dest=out/'audio'/label;dest.mkdir(parents=True,exist_ok=True);
   
   payload=io.BytesIO();np.save(payload,y);raw=payload.getvalue();key=hashlib.sha256(raw).hexdigest()
   cache=out/'blobs';cache.mkdir(exist_ok=True);blob=cache/(key+'.npy.gz')
   if not blob.exists():
    temp=cache/(key+'.'+str(os.getpid())+'.tmp')
    with gzip.open(temp,'wb',compresslevel=3) as stream:stream.write(raw)
    try:os.link(temp,blob)
    except FileExistsError:pass
    temp.unlink()
   with gzip.open(blob,'rb') as stream:assert hashlib.sha256(stream.read()).hexdigest()==key
   os.link(blob,dest/f'{i:03d}.npy.gz')
   row['models'][label]={'full':metric(y,ref),'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest()}
  b,c=[row['models'][label]['full'] for label in ['H0','H1']];row['nonregression']=c['peak_FS']<=b['peak_FS'] and c['rms_FS']<=b['rms_FS'] and (not b['pass_1e_6'] or c['pass_1e_6']);rows.append(row)
 for p,h in json.loads((out/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p
 result={'decision':'PROMISING_SELECTION_ONLY' if all(r['nonregression'] for r in rows) and any(r['models']['H1']['full']['rms_FS']<r['models']['H0']['full']['rms_FS'] for r in rows) else 'REJECT_OR_NO_BENEFIT','records':len(rows),'baseline_goldens_exact':sum(bool(r.get('golden')) for r in records),'all_finite':True,'rows':rows}
 dump(out/'RESULTS.json',result)
 summary={'decision':result['decision'],'records':len(rows),'rms_improved':sum(r['models']['H1']['full']['rms_FS']<r['models']['H0']['full']['rms_FS'] for r in rows),'rms_regressed':sum(r['models']['H1']['full']['rms_FS']>r['models']['H0']['full']['rms_FS'] for r in rows),'peak_regressed':sum(r['models']['H1']['full']['peak_FS']>r['models']['H0']['full']['peak_FS'] for r in rows),'baseline_passes':sum(r['models']['H0']['full']['pass_1e_6'] for r in rows),'candidate_passes':sum(r['models']['H1']['full']['pass_1e_6'] for r in rows)}
 dump(out/'SUMMARY.json',summary);print(json.dumps(summary),flush=True);return result
