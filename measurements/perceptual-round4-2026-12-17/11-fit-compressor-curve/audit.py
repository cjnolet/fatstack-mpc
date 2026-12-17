from pathlib import Path
import sys,json,hashlib,gzip
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'shared'))
import perceptual
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
for f in ['FROZEN-BEFORE-FIT.json','trial/FROZEN-BEFORE.json']:
 for name,h in json.loads((P/f).read_text())['files'].items():assert sha(name)==h,name
selection=json.loads((P/'SELECTED-BEFORE-VALIDATION.json').read_text())
assert sha(P/'SELECTED.cpp')==selection['source_sha256']==sha(P.parent/'shared/baseline.cpp')
results=json.loads((P/'trial/RESULTS.json').read_text())
for i,row in enumerate(results['rows']):
 arrays=[]
 for label in ['H0','H1']:
  a=perceptual.load_array(P/'trial/audio'/label/f'{i:03d}.npy.gz');assert np.isfinite(a).all()
  assert hashlib.sha256(a.tobytes()).hexdigest()==row['models'][label]['raw_sha256']
  arrays.append(a)
 assert arrays[0].tobytes()==arrays[1].tobytes()
failures={'selected_raw_regressions':[r for r in results['rows'] if not r['nonregression']], 'training_rejected_points':[r for r in json.loads((P/'FIT-EVALUATIONS.json').read_text()) if r['loss']>selection['baseline_loss']]}
(P/'REGRESSIONS.json').write_text(json.dumps(failures,indent=2)+'\n')
audit={'frozen_files_unchanged':True,'selected_source_is_baseline':True,'records':len(results['rows']),'compressed_arrays_verified':2*len(results['rows']),'all_finite':True,'all_H0_H1_byte_identical':True,'H0_current_goldens_exact':results['baseline_goldens_exact'],'train_records':2,'known_validation_records':157,'selected_source_sha256':selection['source_sha256']}
(P/'AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n')
print(json.dumps(audit))
