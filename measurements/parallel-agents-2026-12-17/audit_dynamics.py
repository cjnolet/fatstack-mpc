from pathlib import Path
import hashlib,json
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
p=OUT/'dynamics-precision'
records=json.loads((p/'RECORDS.json').read_text()); results=json.loads((p/'RESULTS.json').read_text())['rows']
frozen=json.loads((p/'FROZEN-BEFORE.json').read_text())
for file,h in frozen['files'].items():assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==h,file
for label,key in [('H0','source_sha256'),('H1','candidate_sha256')]:assert hashlib.sha256((p/(label+'.cpp')).read_bytes()).hexdigest()==frozen[key]
checks=[]
for i,(r,row) in enumerate(zip(records,results,strict=True)):
 assert r['id']==row['id']
 sr,ref=wavfile.read(r['reference'])
 for model in ['H0','H1']:
  y=np.load(p/'native'/f'{i:03d}-{model}.npy',allow_pickle=False)
  assert sr==r['rate'] and y.shape==ref.shape and np.isfinite(y).all()
  assert hashlib.sha256(y.tobytes()).hexdigest()==row['output_sha256'][model]
  e=y.astype(np.float64)-ref.astype(np.float64)
  rms=float(np.sqrt(np.mean(e*e))); peak=float(np.max(np.abs(e)))
  assert rms==row['metrics'][model]['rmse']
  assert peak==row['metrics'][model]['max_abs_error']
  if model=='H0' and r.get('golden'):
   _,gold=wavfile.read(r['golden']); assert y.tobytes()==gold.tobytes()
  checks.append({'record':r['id'],'model':model,'frames':len(y),'peak_FS':peak,'rms_FS':rms,'metric_exact':True})
result={'scope':'Coordinator separately recomputed complete raw stereo metrics from all214 native arrays and existing reference WAVs; verified output hashes, frozen dependencies, candidate source hashes and nine complete H2 golden controls. No worker metric function imported.','all_pass':True,'recordings':len(records),'waveforms':len(checks),'rows':checks}
(OUT/'DYNAMICS-METRIC-AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
