from pathlib import Path
import json,hashlib
import numpy as np
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parent
rows=[]
for result in sorted(ROOT.glob('*/**/RESULTS.json')):
    doc=json.loads(result.read_text())
    if not isinstance(doc,dict) or 'rows' not in doc: continue
    records_path=result.parent/'RECORDS.json'
    if not records_path.exists(): continue
    records=json.loads(records_path.read_text())
    if not records or 'reference' not in records[0]: continue
    checked=0; discrepancies=[];changed=0
    for idx,(r,score) in enumerate(zip(records,doc['rows'])):
        _,ref=wavfile.read(r['reference'])
        ys=[]
        for model in ['H0','H1']:
            p=result.parent/'audio'/model/f"{score.get('index',idx):03d}.npy"
            if not p.exists(): break
            y=np.load(p,allow_pickle=False);ys.append(y)
            assert y.shape==ref.shape and np.isfinite(y).all(),str(p)
            e=y.astype(np.float64)-ref.astype(np.float64)
            actual={'peak_FS':float(np.max(abs(e))),'rms_FS':float(np.sqrt(np.mean(e*e)))}
            expected=score['models'][model]['full'] if 'models' in score else score['metrics'][model]
            for k,v in actual.items():
                ek='max_FS' if k=='peak_FS' and 'max_FS' in expected else k
                if v!=expected[ek]: discrepancies.append([score['id'],model,k,v,expected[ek]])
            if model=='H0' and r.get('golden'):
                gp=Path(r['golden']);g=np.load(gp,allow_pickle=False) if gp.suffix=='.npy' else wavfile.read(gp)[1]
                assert y.tobytes()==g.tobytes(),str(p)
        if len(ys)==2: checked+=1;changed+=ys[0].tobytes()!=ys[1].tobytes()
    rows.append({'result':str(result.relative_to(ROOT)),'records':checked,'changed_audio':changed,'score_discrepancies':discrepancies})
(ROOT/'AUDIT.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,indent=2))
