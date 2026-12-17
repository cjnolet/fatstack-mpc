from pathlib import Path
import hashlib,json
import numpy as np
from scipy.io import wavfile
P=Path(__file__).resolve().parent
records=json.loads((P/'RECORDS.json').read_text());results=json.loads((P/'RESULTS.json').read_text())['rows']
checks=[]
for i,(r,row) in enumerate(zip(records,results,strict=True)):
 _,reference=wavfile.read(r['reference']);assert r['id']==row['id']
 for label in ['H0','H1']:
  y=np.load(P/'native'/f'{i:03d}-{label}.npy',allow_pickle=False)
  assert np.isfinite(y).all() and y.shape==reference.shape
  assert hashlib.sha256(y.tobytes()).hexdigest()==row['output_sha256'][label]
  e=y.astype(np.float64)-reference.astype(np.float64)
  assert float(np.max(np.abs(e)))==row['metrics'][label]['max_abs_error']
  assert float(np.sqrt(np.mean(e*e)))==row['metrics'][label]['rmse']
  checks.append({'id':r['id'],'model':label,'exact_metrics':True})
(P/'METRIC-RECHECK.json').write_text(json.dumps({'all_pass':True,'full_stereo_outputs':len(checks),'scope':'Reload of saved arrays and original reference WAVs, separately recomputed full RMS/max without importing run.py. Same worker verification, not independent-agent validation.','rows':checks},indent=2)+'\n')
print('214 complete array metric/hash checks pass.')
