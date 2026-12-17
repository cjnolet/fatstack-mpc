from pathlib import Path
import sys,json,gzip,hashlib
import numpy as np
from scipy.io import wavfile
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner_store as runner
out=HERE/'trial';res=json.loads((out/'RESULTS.json').read_text());records=json.loads((out/'RECORDS.json').read_text())
for folder in [HERE/'fresh-h0',out]:
 for p,h in json.loads((folder/'FROZEN-BEFORE.json').read_text())['files'].items():assert runner.sha(p)==h,p
for p,h in json.loads((HERE/'PRE-OUTPUT-FREEZE.json').read_text())['files'].items():assert runner.sha(p)==h,p
index=[];regress=[];meaningful=[];unchanged=[];limited=[];max_rms_inc=0.;max_peak_inc=0.
for row,r in zip(res['rows'],records):
 arrays={}
 for label in ['H0','H1']:
  p=out/'audio'/label/f"{row['index']:03d}.npy.gz"
  with gzip.open(p,'rb') as f:y=np.load(f,allow_pickle=False)
  arrays[label]=y
  assert np.isfinite(y).all()
  assert hashlib.sha256(y.tobytes()).hexdigest()==row['models'][label]['raw_sha256']
  assert runner.metric(y,wavfile.read(r['reference'])[1])==row['models'][label]['full']
 if r.get('golden'):assert arrays['H0'].tobytes()==np.load(r['golden']).tobytes()
 b,c=[row['models'][k]['full'] for k in ['H0','H1']]
 eq=arrays['H0'].tobytes()==arrays['H1'].tobytes()
 if eq:unchanged.append(row['index'])
 if not row['nonregression']:regress.append(row)
 di=c['rms_FS']-b['rms_FS'];dp=c['peak_FS']-b['peak_FS']
 max_rms_inc=max(max_rms_inc,di);max_peak_inc=max(max_peak_inc,dp)
 if di>1e-6 or dp>1e-6:limited.append(row['index'])
 if not row['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:meaningful.append(row['index'])
 index.append({'index':row['index'],'id':row['id'],'shape':list(arrays['H0'].shape),'dtype':str(arrays['H0'].dtype),'H0':str(out/'audio'/'H0'/f"{row['index']:03d}.npy.gz"),'H1':str(out/'audio'/'H1'/f"{row['index']:03d}.npy.gz"),'changed_words':int(np.count_nonzero(arrays['H0'].view(np.uint32)!=arrays['H1'].view(np.uint32)))})
controls=[r['index'] for r in res['rows'] if r['cohort']!='known_sample_rates_offanchor']
assert all(i in unchanged for i in controls)
lost=[r['index'] for r in res['rows'] if r['models']['H0']['full']['pass_1e_6'] and not r['models']['H1']['full']['pass_1e_6']]
audit={'all_frozen_hashes_reverified':True,'all_saved_arrays_reloaded_scored_finite':True,'goldens_exact':175,'strict_gate':not regress and not lost,'engineering_screen':not limited and bool(meaningful) and not lost,'negative_controls_exact':len(controls),'unchanged_records':len(unchanged),'lost_passes':lost,'meaningful_improvement_indices':meaningful,'engineering_increase_failures':limited,'max_rms_increase_FS':max_rms_inc,'max_peak_increase_FS':max_peak_inc}
runner.dump(out/'AUDIT.json',audit);runner.dump(out/'ARRAY-INDEX.json',index);runner.dump(out/'ALL-REGRESSIONS.json',regress)
print(json.dumps(audit,indent=2))
for row in res['rows']:
 if row['cohort']=='known_sample_rates_offanchor':print(row['index'],row['id'],row['models']['H0']['full'],row['models']['H1']['full'])
