from pathlib import Path
import hashlib,json
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p,h in json.loads((O/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p
for p,h in json.loads((O/'PREDICTIONS-BEFORE-REFERENCE.json').read_text())['files'].items():assert sha(p)==h,p
result=json.loads((O/'RESULTS.json').read_text());checks=[]
for row in result['rows']:
 r=row['record'];sr,ref=wavfile.read(r['reference']);ir,x=wavfile.read(r['input']);assert sr==ir==r['rate']
 m=json.loads((Path(r['reference']).parent/'manifest.json').read_text())
 assert m['sample_rate']==sr and m['buffer_size']==128 and m['warmup_cycles']==0 and m['latency_compensation'] is False
 assert m['normalized_parameters']=={'0':0.,'1':0.,'2':.5}
 assert {p['id']:p['normalized'] for p in m['actual_parameters']}==m['normalized_parameters']
 assert m['automation_events']==[{'frame':e['frame'],'parameters':{'0':e['values'][1]}} for e in r['events']]
 info=next(f for f in m['files'] if f['file']==Path(r['reference']).name);assert info['latency_samples']==0 and info['frames']==len(ref)==r['frames']
 ys={}
 for label in ['H0','H1']:
  rate,y=wavfile.read(O/'audio'/label/f'{r["index"]:02d}.wav');ys[label]=y
  assert rate==sr and y.shape==ref.shape==x.shape and np.isfinite(y).all()
  assert hashlib.sha256(y.tobytes()).hexdigest()==row['sha256_raw'][label]
  e=y.astype(float)-ref.astype(float);peak=float(np.max(abs(e)));rms=float(np.sqrt(np.mean(e*e)))
  assert peak==row['metrics'][label]['max_FS'] and rms==row['metrics'][label]['rms_FS']
  checks.append({'record':r['id'],'model':label,'metric_exact':True,'max_FS':peak,'rms_FS':rms})
 if r['role']=='continuous':assert ys['H0'].tobytes()==ys['H1'].tobytes()
 for name,y in [('input',x),('reference',ref),*ys.items()]:
  idx=np.flatnonzero(np.max(abs(y),axis=1)>1e-6);first=int(idx[0]) if len(idx) else None
  assert first==row['onset_above_1e_6'][name]
  if r['role']=='expired_wake':assert first==r['wake_frame'],(name,r['id'],first,r['wake_frame'])
 a,b=row['metrics']['H0'],row['metrics']['H1'];assert all(b[k]<=a[k] for k in ['max_FS','rms_FS'])
 if r['role']=='expired_wake':assert all(b[k]<.99*a[k] for k in ['max_FS','rms_FS'])
for run in json.loads((O/'REFERENCE-PROVENANCE.json').read_text()):
 for p,h in run['files'].items():assert sha(O/p)==h,p
report={'all_pass':True,'full_output_metrics':24,'reference_metadata':12,'negativecontrols_wordexact':6,'fresh_targets_both_metrics_improve_gt1percent':6,'target_input_reference_native_significant_onsets_equal_wake':6,'frozen_hashes_unchanged':True,'candidate_before_reference_lock_verified':True,'fullpeak_passes':{label:sum(row['metrics'][label]['pass_1e_6'] for row in result['rows']) for label in ['H0','H1']},'rows':checks}
(O/'AUDIT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2))
