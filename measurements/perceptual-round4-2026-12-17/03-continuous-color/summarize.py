from pathlib import Path
import json,csv,gzip,hashlib
import numpy as np
H=Path(__file__).resolve().parent;T=H/'trial'
r=json.loads((T/'RESULTS.json').read_text());rows=r['rows']
fields=['index','id','rms_H0','rms_H1','peak_H0','peak_H1','delta_rms','delta_peak','strict_nonregression']
a=[]
for x in rows:
 b,c=[x['models'][m]['full'] for m in ['H0','H1']]
 a.append(dict(zip(fields,[x['index'],x['id'],b['rms_FS'],c['rms_FS'],b['peak_FS'],c['peak_FS'],c['rms_FS']-b['rms_FS'],c['peak_FS']-b['peak_FS'],x['nonregression']])))
with (H/'ALL-RECORDS.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(a)
(H/'FAILURES.json').write_text(json.dumps([x for x in rows if not x['nonregression']],indent=2)+'\n')
audit={'arrays':0,'finite':True,'hashes_verified':True,'freeze_files':0,'exact_H0_H1':0,'worst_rms_increase':max(a,key=lambda x:x['delta_rms']),'worst_peak_increase':max(a,key=lambda x:x['delta_peak']),'strict_failures':sum(not x['nonregression'] for x in rows)}
for x in rows:
 for m in ['H0','H1']:
  with gzip.open(T/'audio'/m/f"{x['index']:03d}.npy.gz",'rb') as f:y=np.load(f,allow_pickle=False)
  assert np.isfinite(y).all();assert hashlib.sha256(y.tobytes()).hexdigest()==x['models'][m]['raw_sha256'];audit['arrays']+=1
 audit['exact_H0_H1']+=x['models']['H0']['raw_sha256']==x['models']['H1']['raw_sha256']
for frozen in [T/'FROZEN-BEFORE.json',H/'PRE-OUTPUT-FREEZE.json']:
 for p,h in json.loads(frozen.read_text())['files'].items():
  assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p;audit['freeze_files']+=1
(H/'AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))
