from pathlib import Path
import json, hashlib
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
checks=[]
for name in ['color-targets','color-scheduling','limiter-shaping']:
 p=OUT/name
 results=json.loads((p/'RESULTS.json').read_text())
 frozen=json.loads((p/'FROZEN-BEFORE.json').read_text())
 bad=[f for f,h in frozen['files'].items() if hashlib.sha256(Path(f).read_bytes()).hexdigest()!=h]
 assert not bad,bad
 records=json.loads((p/'RECORDS.json').read_text()) if name!='color-scheduling' else None
 for i,row in enumerate(results['rows']):
  r=records[i]['record'] if records is not None else row['source_record']
  rate,ref=wavfile.read(r['reference'])
  for model in ['H0','H1']:
   audio=p/'audio'/model/(f'{i}.wav' if name!='color-scheduling' else r['case']+'/probe.wav')
   sr,y=wavfile.read(audio)
   assert sr==rate==r['rate'] and y.shape==ref.shape and np.isfinite(y).all()
   e=y.astype(np.float64)-ref.astype(np.float64)
   rms=float(np.sqrt(np.mean(e*e))); peak=float(np.max(np.abs(e)))
   reported=row['models'][model]['full'] if name!='color-scheduling' else row['metrics'][model]
   assert rms==reported['rms_FS'],(name,i,model,rms,reported)
   assert peak==reported['peak_FS' if name!='color-scheduling' else 'max_FS']
   checks.append({'experiment':name,'record':r['key'],'model':model,'frames':len(y),'peak_FS':peak,'rms_FS':rms,'metric_exact':True})
result={'scope':'Coordinator separately recomputed full raw stereo metrics from saved native WAVs and existing reference WAVs; no worker metric function imported. Frozen hashes checked. No independent listening or fresh-reference validation claimed.','all_pass':True,'waveforms':len(checks),'rows':checks}
(OUT/'COLOR-METRIC-AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
