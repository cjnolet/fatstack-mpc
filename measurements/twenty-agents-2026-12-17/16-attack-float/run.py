from pathlib import Path
import sys,json,hashlib
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner
base=(HERE.parent/'shared/baseline.cpp').read_text()
assert base.count('attack = .00839442;')==1
candidate=base.replace('attack = .00839442;','attack = double(float(.00839442));')
protocol={
 'hypothesis':'Current-main coefficient-storage precision only: round nominal recovered attack .00839442 to binary32, then widen to double. No fit or new identification.',
 'old_attack':.00839442,'new_attack':float(np.float32(.00839442)),
 'changes':['Only attack initialization expression changes; double envelope, update expression, release, threshold, ratio, pow, scalars, audio and all clocks remain unchanged.'],
 'prior_review':{'v8':'Dynamics isolation and temporal separation retained .00839442 and did not establish unique exact attack arithmetic; stage-rounding warned startup localization does not justify attack retune.','v10':'BOUNDS-REPORT and bounded_identification_v2.py compare current literal against 2.69 ms double-decay and float-decay (.008394241333007812); these are distinct from nominal literal float storage. Float-envelope work is also distinct.','duplicate_search':'Searched v8/v10 and retained measurements/current experiment trees for float(.00839442), float32(.00839442), and .00839442f: no exact current-main coefficient-only variant found.'},
 'selection':'All shared141 are known selection records, not unseen validation. Exact current-main114 H0 caches required.',
 'gate':'Reject any fullraw RMS/peak regression or lost 1e-6 pass. Preserve every output, channel/stereo metric, finite check, patch and hashes.',
 'prohibited':'No fitting, gain, alignment, trimming, recording corrections, shared/product/Git/device mutation or additional candidate.',
 'evaluator_sha256':runner.sha(HERE/'run.py')}
result=runner.trial(HERE/'trial',candidate,protocol)
from scipy.io import wavfile
records=json.loads((HERE/'trial/RECORDS.json').read_text());rows=[]
for i,r in enumerate(records):
 ref=wavfile.read(r['reference'])[1].astype(np.float64)
 ys={label:np.load(HERE/f'trial/audio/{label}/{i:03d}.npy') for label in ['H0','H1']}
 row={'index':i,'id':r['id'],'cohort':r['cohort'],'arrays':{label:f'audio/{label}/{i:03d}.npy' for label in ys},'models':{}}
 for label,y in ys.items():
  e=y.astype(np.float64)-ref
  row['models'][label]={'finite':bool(np.isfinite(y).all()),'frames':len(y),'stereo_rms_FS':float(np.sqrt(np.mean(e*e))),'stereo_max_FS':float(np.max(abs(e))),'channel_rms_FS':np.sqrt(np.mean(e*e,axis=0)).tolist(),'channel_max_FS':np.max(abs(e),axis=0).tolist(),'pass_1e_6':bool(np.max(abs(e))<=1e-6),'exact_reference':bool(np.array_equal(y,ref))}
 b,c=[row['models'][k] for k in ['H0','H1']]
 row['delta_rms_FS']=c['stereo_rms_FS']-b['stereo_rms_FS'];row['delta_max_FS']=c['stereo_max_FS']-b['stereo_max_FS'];row['pass_change']=int(c['pass_1e_6'])-int(b['pass_1e_6']);row['changed_samples']=int(np.count_nonzero(ys['H0']!=ys['H1']))
 rows.append(row)
runner.dump(HERE/'trial/FULL-CHANNEL-METRICS.json',rows)
print('COMPLETE channel metrics and finite checks',flush=True)
