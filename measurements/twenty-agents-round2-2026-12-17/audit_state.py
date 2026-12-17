from pathlib import Path
import json,numpy as np,hashlib
D=Path(__file__).resolve().parent/'02-gain-state';count=0;exact=0
for fname in ['AUDIO-INDEX.json','FOLLOWUP-AUDIO-INDEX.json']:
 groups={}
 for r in json.loads((D/fname).read_text()):
  p=D/r['path'];a=np.load(p,allow_pickle=False)
  assert np.isfinite(a).all()
  assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
  key=r.get('id',r.get('gain'));groups.setdefault(key,{})[r['model']]=a;count+=1
 for v in groups.values():
  if 'H0' in v and 'H1' in v:
   assert v['H0'].tobytes()==v['H1'].tobytes();exact+=1
out={'arrays_checked':count,'H0_H1_exact_pairs':exact,'all_index_hashes_and_finite':True}
(Path(__file__).resolve().parent/'AUDIT-STATE.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
