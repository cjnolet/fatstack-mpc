from pathlib import Path
import json,hashlib,gzip
import numpy as np
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parent
def readarray(p):
    p=Path(p)
    if p.suffix=='.npz':
        with np.load(p,allow_pickle=False) as z:return z['audio'] if 'audio' in z else z[z.files[0]]
    if p.suffix=='.gz':
        with gzip.open(p,'rb') as f:return np.load(f,allow_pickle=False)
    return np.load(p,allow_pickle=False)
rows=[]
for result in sorted(ROOT.glob('*/**/RESULTS.json')):
    doc=json.loads(result.read_text())
    if not isinstance(doc,dict) or 'rows' not in doc: continue
    records_path=result.parent/'RECORDS.json'
    if not records_path.exists(): records_path=result.parent/'trial'/'RECORDS.json'
    if not records_path.exists(): continue
    records=json.loads(records_path.read_text())
    if not records or 'reference' not in records[0]: continue
    checked=0; discrepancies=[];changed=0
    for idx,(r,score) in enumerate(zip(records,doc['rows'])):
        direct='models' in score and 'full' not in score['models']['H0']
        _,ref=wavfile.read(r.get('actual_reference',r['reference']) if direct else r['reference'])
        ys=[]
        for model in ['H0','H1']:
            p=result.parent/'audio'/model/f"{score.get('index',idx):03d}.npy"
            if not p.exists():
                candidates=[p.with_suffix('.npy.gz'),p.with_suffix('.npz'),result.parent/'trial'/'audio'/model/f"{score.get('index',idx):03d}.npz",result.parent/'native'/model/f"{score.get('index',idx):03d}.npy.gz",result.parent/'predictions'/'audio'/model/f"{score.get('index',idx):03d}.npy.gz"]
                p=next((q for q in candidates if q.exists()),p)
            if not p.exists(): break
            y=readarray(p);ys.append(y)
            assert y.shape==ref.shape and np.isfinite(y).all(),str(p)
            e=y.astype(np.float64)-ref.astype(np.float64)
            actual={'peak_FS':float(np.max(abs(e))),'rms_FS':float(np.sqrt(np.mean(e*e)))}
            expected=score['models'][model].get('full',score['models'][model]) if 'models' in score else score['metrics'][model]
            for k,v in actual.items():
                ek='max_FS' if k=='peak_FS' and 'max_FS' in expected else k
                if v!=expected[ek]: discrepancies.append([score['id'],model,k,v,expected[ek]])
            if model=='H0' and r.get('golden'):
                gp=Path(r['golden']);g=readarray(gp) if gp.suffix in ['.npy','.npz','.gz'] else wavfile.read(gp)[1]
                assert y.tobytes()==g.tobytes(),str(p)
        if len(ys)==2: checked+=1;changed+=ys[0].tobytes()!=ys[1].tobytes()
    rows.append({'result':str(result.relative_to(ROOT)),'records':checked,'changed_audio':changed,'score_discrepancies':discrepancies})
(ROOT/'AUDIT.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,indent=2))
