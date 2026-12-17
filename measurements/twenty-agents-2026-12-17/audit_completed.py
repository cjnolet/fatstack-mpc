"""Coordinator independent fullraw metric reload. No producer metric function imported."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
wanted=set(sys.argv[1:]);summary=[];checked=[]
for folder in sorted(O.iterdir()):
 if not folder.is_dir() or not folder.name[:2].isdigit() or wanted and folder.name not in wanted:continue
 if not (folder/'REPORT.md').exists():continue
 choices=sorted(folder.rglob('RESULTS.json'),key=lambda p:(len(p.parts),str(p)))
 chosen=None
 for rp in choices:
  p=rp.parent
  if (p/'RECORDS.json').exists() and (p/'audio/H0/000.npy').exists():chosen=rp;break
 if chosen is None:
  summary.append({'experiment':folder.name,'audited':False,'reason':'No completed standard full-output packet found yet.'});continue
 p=chosen.parent;data=json.loads(chosen.read_text());rows=data['rows'];records=json.loads((p/'RECORDS.json').read_text());records=records.get('records',records) if isinstance(records,dict) else records
 assert len(rows)==len(records),(folder,len(rows),len(records))
 for i,(r,row) in enumerate(zip(records,rows,strict=True)):
  r=r.get('record',r);refpath=r['reference'];refpath=refpath['path'] if isinstance(refpath,dict) else refpath
  rate,ref=wavfile.read(refpath)
  for label in ['H0','H1']:
   y=np.load(p/'audio'/label/f'{i:03d}.npy',allow_pickle=False);assert y.shape==ref.shape and np.isfinite(y).all()
   e=y.astype(np.float64)-ref.astype(np.float64);rms=float(np.sqrt(np.mean(e*e)));peak=float(np.max(np.abs(e)))
   m=row.get('models',row.get('metrics'))[label];m=m.get('full',m)
   rk='rms_FS' if 'rms_FS' in m else 'rmse';pk=next(k for k in ['peak_FS','max_FS','max_abs_error'] if k in m)
   assert rms==m[rk] and peak==m[pk],(folder,i,label,rms,m)
   checked.append({'experiment':folder.name,'record':i,'model':label,'rms_FS':rms,'peak_FS':peak,'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest()})
 summary.append({'experiment':folder.name,'audited':True,'records':len(rows),'outputs':2*len(rows),'packet':str(p)})
result={'all_audited_metrics_exact':True,'scope':'Coordinator independently reloaded every saved H0/H1 array in the listed completed primary packets and reference WAVs; recomputed fullraw stereo RMS/max, finite/shape checks and raw hashes. No fitting, alignment or producer metric function. Followup packets/CPU/wrapper scopes are separate.','experiments':summary,'outputs':len(checked),'rows':checked}
(O/'COORDINATOR-METRIC-AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
