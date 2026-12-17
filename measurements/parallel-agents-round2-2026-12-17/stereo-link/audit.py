from pathlib import Path
import json,hashlib
import numpy as np
from scipy.io import wavfile
P=Path(__file__).resolve().parent
rows=json.loads((P/'RECORDS.json').read_text());result=json.loads((P/'RESULTS.json').read_text())['rows']
assert len(rows)==len(result)==163
for i,(r,q) in enumerate(zip(rows,result,strict=True)):
 assert r['id']==q['id']
 sr,y=wavfile.read(r['reference']);assert sr==r['rate']
 for label in ['H0','H1']:
  z=np.load(P/'native'/f'{i:03d}-{label}.npy',allow_pickle=False);assert y.shape==z.shape
  assert hashlib.sha256(z.tobytes()).hexdigest()==q['output_sha256'][label]
  e=z.astype(float)-y.astype(float)
  assert float(np.max(abs(e)))==q['metrics'][label]['max_abs_error']
  assert float(np.sqrt(np.mean(e*e)))==q['metrics'][label]['rmse']
for p,h in json.loads((P/'FROZEN-BEFORE.json').read_text())['files'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
(P/'NUMERIC-RECHECK.json').write_text(json.dumps({'all326_output_metrics_and_hashes_exact':True,'all_frozen_files_unchanged':True,'records':len(rows),'waveforms':len(rows)*2,'scope':'Separate saved-output reload with NumPy; no new renders or reference access.'},indent=2)+'\n')
print('All326 saved output metrics/hashes exact; frozen dependencies unchanged.')
