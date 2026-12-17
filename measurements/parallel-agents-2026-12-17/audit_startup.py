from pathlib import Path
import hashlib,json,statistics
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
p=OUT/'startup-recovery'
records=json.loads((p/'AUDIO-RECORDS.json').read_text()); results=json.loads((p/'AUDIO-RESULTS.json').read_text())['rows']
for fn in ['FROZEN-BEFORE.json','AUDIO-FROZEN-BEFORE.json']:
 frozen=json.loads((p/fn).read_text())
 for file,h in frozen['files'].items():assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==h,file
checks=[]
for i,(r,row) in enumerate(zip(records,results,strict=True)):
 assert r['key']==row['key']
 sr,ref=wavfile.read(r['reference']['path']); arrays={}
 for model in ['H2','H3','H4']:
  rate,y=wavfile.read(p/'audio'/model/f'{i:02d}.wav');arrays[model]=y
  assert rate==sr and y.shape==ref.shape and np.isfinite(y).all()
  assert hashlib.sha256(y.tobytes()).hexdigest()==row['models'][model]['sha256_raw']
  e=y.astype(np.float64)-ref.astype(np.float64)
  rms=float(np.sqrt(np.mean(e*e))); peak=float(np.max(np.abs(e)))
  assert rms==row['models'][model]['full']['rms_FS']
  assert peak==row['models'][model]['full']['peak_FS']
  checks.append({'record':r['key'],'model':model,'frames':len(y),'peak_FS':peak,'rms_FS':rms,'metric_exact':True})
 assert arrays['H3'].tobytes()==arrays['H4'].tobytes()
 _,h2=wavfile.read(r['h2']['path']);h3=np.load(r['H3_cache'],allow_pickle=False)
 assert h2.tobytes()==arrays['H2'].tobytes() and h3.tobytes()==arrays['H3'].tobytes()
helper=json.loads((p/'HELPER-RESULTS.json').read_text()); summary=json.loads((p/'SUMMARY.json').read_text())
assert all(r['pass'] and r['scalar']==r['plateau'] for r in helper['rows'])
assert len(helper['rows'])==helper['construction_checks']==1960
assert helper['random_checks']==2000 and helper['random_failures']==0
for t in summary['timings']:
 scalar=[r for r in helper['benchmarks'] if r['rate']==t['rate'] and r['fatness']==t['fatness'] and r['method']=='scalar']
 plateau=[r for r in helper['benchmarks'] if r['rate']==t['rate'] and r['fatness']==t['fatness'] and r['method']=='plateau']
 assert len(scalar)==len(plateau)==7
 assert statistics.median(r['nanoseconds'] for r in scalar)/1000==t['scalar_median_us']
 assert statistics.median(r['nanoseconds'] for r in plateau)/1000==t['plateau_median_us']
 for a,b in zip(scalar,plateau,strict=True):assert a['repeat']==b['repeat'] and a['words']==b['words']
result={'scope':'Coordinator reloaded all72 saved complete startup WAVs, recomputed every full stereo RMS/max and raw hash, checked24 H4/H3 parity cases and24 H2/H3 old caches; verified frozen dependencies,1960 retained construction rows and140 paired helper timing observations.2000 randomized case outcomes are summarized by producer, not individually retained or independently rerun. Source proof separately reviewed in dynamics-precision/SOURCE-REVIEW.md.','all_pass':True,'recordings':len(records),'waveforms':len(checks),'rows':checks}
(OUT/'STARTUP-METRIC-AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
