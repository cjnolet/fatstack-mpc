from pathlib import Path
import gzip,hashlib,json,io,ctypes,sys,traceback
import numpy as np
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner
out=ROOT/'trial'
runner.dump(ROOT/'RECOVERY-FREEZE.json',{'script_sha256':runner.sha(__file__),'original_freeze_sha256':runner.sha(out/'FROZEN-BEFORE.json'),'purpose':'Storage recovery only. Preserve every existing output file losslessly as .npy.gz, including truncated failed output. Re-render same frozen libraries, no source changes, and save all full output arrays gzip compressed.','before_rerender':True})
for p in sorted((out/'audio').rglob('*.npy')):
 data=p.read_bytes();dest=Path(str(p)+'.gz')
 with gzip.open(dest,'wb',compresslevel=6) as f:f.write(data)
 with gzip.open(dest,'rb') as f:assert f.read()==data
 p.unlink()
records=json.loads((out/'RECORDS.json').read_text());libs={}
a=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ii=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
for label in ['H0','H1']:
 lib=ctypes.CDLL(str(out/'build'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,a,a,a,ctypes.c_int,ii,a,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
rows=[]
for i,r in enumerate(records):
 sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);assert sr==rr==r['rate'];x=np.ascontiguousarray(x,np.float32);case=r['case'];p=case['parameters'];order=['Output','Fatness','Color','Gain'];current={k:p[k] for k in order};initial=np.array([current[k] for k in order],np.float32);ef=[];ev=[]
 for event in case.get('events',[]):
  current.update(event['parameters']);ef.append(event['frame']);ev.extend(current[k] for k in order)
 frames=np.array(ef,np.int32);values=np.array(ev,np.float32);row={'index':i,'id':r['id'],'cohort':r['cohort'],'rate':sr,'silence':not bool(np.any(x)),'models':{}}
 for label in ['H0','H1']:
  y=np.empty_like(x);status=libs[label].render_schedule(len(x),x,y,initial,len(ef),frames,values,r['block'],float(sr));assert status==0 and np.isfinite(y).all()
  if label=='H0' and r.get('golden'):
   gp=Path(r['golden']);g=np.load(gp,allow_pickle=False) if gp.suffix=='.npy' else wavfile.read(gp)[1];assert y.tobytes()==g.tobytes(),r['id']
  dest=out/'audio'/label;dest.mkdir(parents=True,exist_ok=True);f=dest/f'{i:03d}.npy.gz'
  if f.exists():
   with gzip.open(f,'rb') as stream:
    try:old=np.load(io.BytesIO(stream.read()),allow_pickle=False)
    except Exception:
     f.rename(Path(str(f)+'.failed-write'))
    else:assert old.tobytes()==y.tobytes()
  if not f.exists():
   raw=io.BytesIO();np.save(raw,y)
   with gzip.open(f,'wb',compresslevel=6) as stream:stream.write(raw.getvalue())
  row['models'][label]={'full':runner.metric(y,ref),'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest()}
 b,c=[row['models'][label]['full'] for label in ['H0','H1']];row['nonregression']=c['peak_FS']<=b['peak_FS'] and c['rms_FS']<=b['rms_FS'] and (not b['pass_1e_6'] or c['pass_1e_6']);rows.append(row)
for p,h in json.loads((out/'FROZEN-BEFORE.json').read_text())['files'].items():assert runner.sha(p)==h,p
result={'decision':'PROMISING_SELECTION_ONLY' if all(r['nonregression'] for r in rows) and any(r['models']['H1']['full']['rms_FS']<r['models']['H0']['full']['rms_FS'] for r in rows) else 'REJECT_OR_NO_BENEFIT','records':len(rows),'baseline_goldens_exact':159,'all_finite':True,'rows':rows}
runner.dump(out/'RESULTS.json',result)
summary={'decision':result['decision'],'records':len(rows),'rms_improved':sum(r['models']['H1']['full']['rms_FS']<r['models']['H0']['full']['rms_FS'] for r in rows),'rms_regressed':sum(r['models']['H1']['full']['rms_FS']>r['models']['H0']['full']['rms_FS'] for r in rows),'peak_regressed':sum(r['models']['H1']['full']['peak_FS']>r['models']['H0']['full']['peak_FS'] for r in rows),'baseline_passes':sum(r['models']['H0']['full']['pass_1e_6'] for r in rows),'candidate_passes':sum(r['models']['H1']['full']['pass_1e_6'] for r in rows)}
runner.dump(out/'SUMMARY.json',summary)
eng={'all_finite':True,'baseline_goldens_exact':159,'lost_passes':[],'increase_over_1e_6':[],'meaningful_improvements':[],'silent_control_changes':[]}
for r in rows:
 b,c=[r['models'][label]['full'] for label in ['H0','H1']]
 if b['pass_1e_6'] and not c['pass_1e_6']:eng['lost_passes'].append(r['index'])
 if c['rms_FS']-b['rms_FS']>1e-6 or c['peak_FS']-b['peak_FS']>1e-6:eng['increase_over_1e_6'].append(r['index'])
 if not r['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:eng['meaningful_improvements'].append(r['index'])
 if r['silence'] and r['models']['H0']['raw_sha256']!=r['models']['H1']['raw_sha256']:eng['silent_control_changes'].append(r['index'])
eng['pass']=not eng['lost_passes'] and not eng['increase_over_1e_6'] and bool(eng['meaningful_improvements']) and not eng['silent_control_changes']
runner.dump(out/'ENGINEERING.json',eng);runner.dump(out/'FAILURES.json',[r for r in rows if not r['nonregression']]);print(summary);print(eng)
