from pathlib import Path
import hashlib,json
import numpy as np
P=Path(__file__).resolve().parent
r=json.loads((P/'LONG-IDLE-RESULTS.json').read_text())
rows=[]
for case in r['rows']:
 arrays={}
 for kind,f in case['files'].items():
  p=Path(f['path']);assert hashlib.sha256(p.read_bytes()).hexdigest()==f['sha256'];a=np.fromfile(p,np.float32).reshape(-1,2);assert a.shape==(case['frames'],2) and np.isfinite(a).all();arrays[kind]=a
 expected=np.zeros_like(arrays['raw']);expected[32:]=arrays['raw'][:-32]
 e=arrays['wrapper'].astype(np.float64)-expected.astype(np.float64)
 maximum=float(np.max(abs(e)));rms=float(np.sqrt(np.mean(e*e)));different=int(np.count_nonzero(arrays['wrapper'].view(np.uint32)!=expected.view(np.uint32)))
 assert maximum==case['max_abs_error']==0 and rms==case['rms_error']==0 and different==case['different_words']==0
 assert not np.any(arrays['input'][:case['prefix']])
 rows.append({'id':case['id'],'frames':case['frames'],'compared_words':case['compared_words'],'max_abs_error':maximum,'rms_error':rms,'different_words':different,'complete_arrays_hashed':True})
for fn in ['FROZEN-BEFORE.json','LONG-IDLE-FROZEN-BEFORE.json']:
 for p,h in json.loads((P/fn).read_text())['files'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
out={'status':'PASS','scope':'SeparateNumPyreload ofall36complete arrays andhashes;fullwrappercompared againstraw delayedbydeclared32frameswithfirst32expectedzero,no fitting;allfrozenproject/sourcehashesunchanged. No reference alignment or reference-scoreclaim.','rows':rows}
(P/'LONG-IDLE-NUMPY-AUDIT.json').write_text(json.dumps(out,indent=2)+'\n');print('PASS12cases,36full arrays,',sum(x['compared_words'] for x in rows),'wordchecks,allsourcehashesunchanged.')
