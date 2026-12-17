from pathlib import Path
import json,hashlib
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
rs=json.loads((O/'RESULTS.json').read_text())['rows'];recs=json.loads((O/'RECORDS.json').read_text());groups=[];channels=[]
for i,(r,rec) in enumerate(zip(rs,recs)):
 _,ref=wavfile.read(rec['reference']);item={'index':i,'id':r['id'],'models':{}}
 for label in ['H0','H1']:
  y=np.load(O/'audio'/label/f'{i:03d}.npy');e=y.astype(np.float64)-ref.astype(np.float64)
  item['models'][label]={'rms_FS_LR':np.sqrt(np.mean(e*e,axis=0)).tolist(),'max_FS_LR':np.max(abs(e),axis=0).tolist(),'passes_1e_6_LR':(np.max(abs(e),axis=0)<=1e-6).tolist()}
 channels.append(item)
for cohort in sorted({r['cohort'] for r in rs}):
 for rate in sorted({r['rate'] for r in rs if r['cohort']==cohort}):
  subset=[r for r in rs if r['cohort']==cohort and r['rate']==rate]
  groups.append(dict(cohort=cohort,rate=rate,records=len(subset),models={l:dict(mean_rms_FS=float(np.mean([r['metrics'][l]['rms_FS'] for r in subset])),worst_max_FS=max(r['metrics'][l]['max_FS'] for r in subset),passes_1e_6=sum(r['metrics'][l]['pass_1e_6'] for r in subset)) for l in ['H0','H1']},rms_regressed=sum(r['metrics']['H1']['rms_FS']>r['metrics']['H0']['rms_FS'] for r in subset),peak_regressed=sum(r['metrics']['H1']['max_FS']>r['metrics']['H0']['max_FS'] for r in subset),failed_nonregression=sum(not r['nonregression'] for r in subset)))
(O/'CHANNEL-METRICS.json').write_text(json.dumps(channels,indent=2)+'\n');(O/'COHORT-SUMMARY.json').write_text(json.dumps(groups,indent=2)+'\n')
(O/'REGRESSIONS.json').write_text(json.dumps([r for r in rs if not r['nonregression']],indent=2)+'\n')
print(json.dumps(groups,indent=2))
