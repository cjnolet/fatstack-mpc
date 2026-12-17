from pathlib import Path
import hashlib,json
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
checks=[]
p=O/'main-core/minimal-wake';records=json.loads((p/'RECORDS.json').read_text());rows=json.loads((p/'RESULTS.json').read_text())['rows']
for r,row in zip(records,rows,strict=True):
 i=row['index'];sr,ref=wavfile.read(r['reference']);ys={}
 for m in ['H0','H1','Trace']:
  y=np.load(p/'audio'/m/f'{i:03d}.npy',allow_pickle=False);ys[m]=y
  e=y.astype(float)-ref.astype(float);peak=float(np.max(abs(e)));rms=float(np.sqrt(np.mean(e*e)))
  assert peak==row['metrics'][m]['max_FS'] and rms==row['metrics'][m]['rms_FS']
  assert hashlib.sha256(y.tobytes()).hexdigest()==row['hashes'][m]
  checks.append({'suite':'minimal-wake-known','index':i,'model':m,'peak_FS':peak,'rms_FS':rms})
 assert ys['Trace'].tobytes()==ys['H1'].tobytes()
 if not any(row['expired_stage_resets'].values()):assert ys['H0'].tobytes()==ys['H1'].tobytes()
 assert row['nonregression_gate'] and row['target_improvement_gate']
p=O/'sample-rates/minimal-wake-fresh';records=json.loads((p/'RECORDS.json').read_text());rows=json.loads((p/'RESULTS.json').read_text())['rows']
for r,row in zip(records,rows,strict=True):
 i=r['index'];sr,ref=wavfile.read(r['reference']);ys={}
 for m in ['H0','H1']:
  rate,y=wavfile.read(p/'audio'/m/f'{i:02d}.wav');ys[m]=y;assert rate==sr and y.shape==ref.shape
  e=y.astype(float)-ref.astype(float);peak=float(np.max(abs(e)));rms=float(np.sqrt(np.mean(e*e)))
  reported=row['metrics'][m];assert peak==reported['max_FS'] and rms==reported['rms_FS']
  checks.append({'suite':'minimal-wake-fresh','index':i,'model':m,'peak_FS':peak,'rms_FS':rms})
 if r['role']=='continuous':assert ys['H0'].tobytes()==ys['H1'].tobytes()
p=O/'integration';rows=json.loads((p/'ACTUAL-CONTINUATION-RESULTS.json').read_text())['rows']
for row in rows:
 r=row['record'];sr,ref=wavfile.read(r['reference']);ys={}
 for m in ['H0','H1']:
  t=row['models'][m];rate,y=wavfile.read(t['path']);ys[m]=y
  assert sr==rate and y.shape==ref.shape and np.isfinite(y).all()
  assert hashlib.sha256(y.tobytes()).hexdigest()==t['raw_sha256']
  e=y.astype(float)-ref.astype(float);peak=float(np.max(abs(e)));rms=float(np.sqrt(np.mean(e*e)))
  assert peak==t['peak_FS'] and rms==t['rms_FS']
  checks.append({'suite':'minimal-wake-actual-VST3','index':r['index'],'model':m,'peak_FS':peak,'rms_FS':rms})
 b,c=row['models']['H0'],row['models']['H1'];assert c['peak_FS']<=b['peak_FS'] and c['rms_FS']<=b['rms_FS']
 if r['role']=='continuous':assert ys['H0'].tobytes()==ys['H1'].tobytes()
 else:assert c['peak_FS']<=.99*b['peak_FS'] and c['rms_FS']<=.99*b['rms_FS']
result={'all_pass':True,'outputs':len(checks),'scope':'Coordinator independently reloaded342 known native arrays,24 frozen fresh native WAVs and24 actual VST3 WAVs, recomputed complete raw stereo max/RMS, and verified trace parity/no-reset or continuous preservation. Native/actual agreement is separate and not claimed word-exact.','rows':checks}
(O/'COORDINATOR-WAKE-AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='rows'})
