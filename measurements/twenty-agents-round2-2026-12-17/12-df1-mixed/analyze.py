from pathlib import Path
import json, hashlib
import numpy as np
H=Path(__file__).resolve().parent
T=H/'trial-frozen'
r=json.loads((T/'RESULTS.json').read_text())
fail=[];lost=[];changed=0;maxdiff=0
for row in r['rows']:
 i=row['index'];b=row['models']['H0']['full'];c=row['models']['H1']['full']
 x=np.load(T/'audio/H0'/f'{i:03d}.npy');y=np.load(T/'audio/H1'/f'{i:03d}.npy')
 changed+=int(x.tobytes()!=y.tobytes());maxdiff=max(maxdiff,float(np.max(abs(x.astype(float)-y.astype(float)))))
 if not row['nonregression']:fail.append(row)
 if b['pass_1e_6'] and not c['pass_1e_6']:lost.append(row['id'])
(T/'FAILURES.json').write_text(json.dumps(fail,indent=2)+'\n')
agg={'failed_records':len(fail),'lost_passes':lost,'changed_arrays':changed,'maximum_candidate_baseline_difference_FS':maxdiff,'goldens_exact':r['baseline_goldens_exact'],'worst_rms_regression':max(r['rows'],key=lambda q:q['models']['H1']['full']['rms_FS']-q['models']['H0']['full']['rms_FS']),'worst_peak_regression':max(r['rows'],key=lambda q:q['models']['H1']['full']['peak_FS']-q['models']['H0']['full']['peak_FS'])}
(T/'ANALYSIS.json').write_text(json.dumps(agg,indent=2)+'\n')
print(json.dumps(agg,indent=2))
