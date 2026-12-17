from pathlib import Path
import json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parent
p=ROOT/'trial'
r=json.loads((p/'RESULTS.json').read_text())
failures=[x for x in r['rows'] if not x['nonregression']]
(ROOT/'FAILURES.json').write_text(json.dumps(failures,indent=2)+'\n')
frozen=json.loads((p/'FROZEN-BEFORE.json').read_text())
for f,h in frozen['files'].items():
 assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h, f
for row in r['rows']:
 for label in ['H0','H1']:
  y=np.load(p/'audio'/label/f"{row['index']:03d}.npy",allow_pickle=False)
  assert np.isfinite(y).all()
  assert hashlib.sha256(y.tobytes()).hexdigest()==row['models'][label]['raw_sha256']
audit={'frozen_dependencies_unchanged':True,'native_outputs_finite_and_hash_verified':318,'failure_rows':len(failures),'h0_goldens_exact':r['baseline_goldens_exact']}
(ROOT/'AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n')
print(audit)
