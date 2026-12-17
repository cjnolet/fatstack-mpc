from pathlib import Path
import sys,json,ctypes,hashlib
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;sys.path.insert(0,str(O.parent/'shared'))
import runner
T=O/'trial';records=json.loads((T/'RECORDS.json').read_text())
frozen=json.loads((T/'FROZEN-BEFORE.json').read_text())
for p,h in frozen['files'].items():assert runner.sha(p)==h,p
build=json.loads((T/'BUILD.json').read_text())
runner.dump(O/'RECOVERY-FROZEN-BEFORE.json',{'storage_only':True,'script_sha256':runner.sha(__file__),'original_freeze_sha256':runner.sha(T/'FROZEN-BEFORE.json'),'protocol_sha256':runner.sha(T/'PROTOCOL.json'),'libraries':build,'failure':'Original np.save H0 index115 failed disk write; header-only115.npy preserved. Completed000-114 losslessly compressed and byte-verified; no candidate tuning.','negative_control_correction':'Original protocol prose erroneously suggested Color0 changes: 1.f-.1f equals .9f exactly. Add stronger exact H0/H1 check for histories with Color constantly0. This corrects interpretation after partial outputs, not source or thresholds.'})
arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
libs={}
for label in ['H0','H1']:
 p=T/'build'/label/'render.dylib';assert runner.sha(p)==build[label]['library_sha256']
 lib=ctypes.CDLL(str(p));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
rows=[];controls=[]
for i,r in enumerate(records):
 sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);assert sr==rr==r['rate'];x=np.ascontiguousarray(x,np.float32)
 p=r['case']['parameters'];order=['Output','Fatness','Color','Gain'];current={k:p[k] for k in order};initial=np.array([current[k] for k in order],np.float32);ef=[];ev=[]
 control=p['Color']==0
 for event in r['case'].get('events',[]):
  current.update(event['parameters']);ef.append(event['frame']);ev.extend(current[k] for k in order);control=control and current['Color']==0
 frames=np.array(ef,np.int32);values=np.array(ev,np.float32)
 row={'index':i,'id':r['id'],'cohort':r['cohort'],'rate':sr,'silence':not bool(np.any(x)),'models':{}};audio={}
 for label in ['H0','H1']:
  dest=T/'audio'/label/f'{i:03d}.npz'
  if dest.exists():y=np.load(dest,allow_pickle=False)['audio']
  else:
   y=np.empty_like(x);status=libs[label].render_schedule(len(x),x,y,initial,len(ef),frames,values,r['block'],float(sr));assert status==0
   np.savez_compressed(dest,audio=y)
   assert np.load(dest,allow_pickle=False)['audio'].tobytes()==y.tobytes()
  assert y.shape==x.shape and np.isfinite(y).all()
  if label=='H0' and r.get('golden'):
   gp=Path(r['golden']);g=np.load(gp,allow_pickle=False) if gp.suffix=='.npy' else wavfile.read(gp)[1];assert y.tobytes()==g.tobytes(),r['id']
  audio[label]=y
  row['models'][label]={'full':runner.metric(y,ref),'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest(),'audio':str(dest)}
 b,c=[row['models'][s]['full'] for s in ['H0','H1']]
 row['delta']={k:c[k]-b[k] for k in ['rms_FS','peak_FS']};row['nonregression']=c['peak_FS']<=b['peak_FS'] and c['rms_FS']<=b['rms_FS'] and (not b['pass_1e_6'] or c['pass_1e_6'])
 if control:controls.append({'id':r['id'],'exact':audio['H0'].tobytes()==audio['H1'].tobytes()})
 rows.append(row)
for p,h in frozen['files'].items():assert runner.sha(p)==h,p
fail=[r for r in rows if not r['nonregression']];engfail=[r for r in rows if max(r['delta'].values())>1e-6 or (r['models']['H0']['full']['pass_1e_6'] and not r['models']['H1']['full']['pass_1e_6'])]
meaningful=[r['id'] for r in rows if not r['silence'] and r['models']['H0']['full']['rms_FS']>1e-5 and all(r['models']['H1']['full'][k]<=.99*r['models']['H0']['full'][k] for k in ['rms_FS','peak_FS'])]
summary={'records':len(rows),'baseline_goldens_exact':sum(bool(r.get('golden')) for r in records),'all_finite':True,'rms_improved':sum(r['delta']['rms_FS']<0 for r in rows),'rms_regressed':sum(r['delta']['rms_FS']>0 for r in rows),'peak_regressed':sum(r['delta']['peak_FS']>0 for r in rows),'baseline_passes':sum(r['models']['H0']['full']['pass_1e_6'] for r in rows),'candidate_passes':sum(r['models']['H1']['full']['pass_1e_6'] for r in rows),'strict_pass':not fail and any(r['delta']['rms_FS']<0 for r in rows),'engineering_pass':not engfail and bool(meaningful) and all(c['exact'] for c in controls),'strict_failure_count':len(fail),'engineering_failure_count':len(engfail),'meaningful_improvement_ids':meaningful,'maximum_error_increases':{k:max(r['delta'][k] for r in rows) for k in ['rms_FS','peak_FS']},'negative_controls':controls,'lost_pass_ids':[r['id'] for r in rows if r['models']['H0']['full']['pass_1e_6'] and not r['models']['H1']['full']['pass_1e_6']]}
runner.dump(O/'RESULTS.json',{'summary':summary,'rows':rows});runner.dump(O/'GATES.json',summary);runner.dump(O/'ALL-REGRESSIONS.json',fail);runner.dump(O/'ENGINEERING-REGRESSIONS.json',engfail)
print(json.dumps(summary),flush=True)
