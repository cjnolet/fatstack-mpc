from pathlib import Path
import hashlib,json
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
checks=[]
for name in ['color-math','dynamics-law','main-core','stereo-link','sample-rates']:
 p=OUT/name
 records=json.loads((p/'RECORDS.json').read_text())
 rows=json.loads((p/'RESULTS.json').read_text())['rows']
 for i,(record,row) in enumerate(zip(records,rows,strict=True)):
  r=record['record'] if name=='color-math' else record
  rate,ref=wavfile.read(r['reference'])
  for model in ['H0','H1']:
   if name in ['color-math','sample-rates']:
    filename=f'{i}.wav' if name=='color-math' else f'{i:02d}.wav'
    sr,y=wavfile.read(p/'audio'/model/filename);assert sr==rate
    reported=row['models'][model]['full']; rmskey='rms_FS'; peakkey='peak_FS'
   else:
    path=p/'native'/f'{i:03d}-{model}.npy' if name in ['dynamics-law','stereo-link'] else p/'audio'/model/f'{i:03d}.npy'
    y=np.load(path,allow_pickle=False);reported=row['metrics'][model]
    rmskey='rmse' if name in ['dynamics-law','stereo-link'] else 'rms_FS';peakkey='max_abs_error' if name in ['dynamics-law','stereo-link'] else 'max_FS'
   assert y.shape==ref.shape and np.isfinite(y).all()
   error=y.astype(np.float64)-ref.astype(np.float64)
   rms=float(np.sqrt(np.mean(error*error)));peak=float(np.max(np.abs(error)))
   assert rms==reported[rmskey] and peak==reported[peakkey],(name,i,model)
   checks.append({'experiment':name,'index':i,'model':model,'frames':len(y),'peak_FS':peak,'rms_FS':rms,'metric_exact':True})
result={'all_pass':True,'outputs':len(checks),'scope':'Coordinator independently reloaded saved native arrays/WAVs and references and recomputed complete raw stereo RMS/max; no producer metric function imported. No fresh-plugin, listening or unseen-validation claim.','rows':checks}
(OUT/'COORDINATOR-METRIC-AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
print({k:v for k,v in result.items() if k!='rows'})
