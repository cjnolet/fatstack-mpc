from pathlib import Path
import hashlib,json
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;R=O/'18-short-wake';F=R/'final-bundle'
sha=lambda y:hashlib.sha256(y.tobytes()).hexdigest()
reported=json.loads((F/'FULLRAW-RESULTS.json').read_text())['rows'];checks=[];offset=0
for group,n,recpath in [('existing165',165,F/'trial/RECORDS.json'),('fresh18',18,R/'fresh/RECORDS.json'),('broad558',558,R/'validation/RECORDS.json')]:
 records=json.loads(recpath.read_text());assert len(records)==n
 for i,r in enumerate(records):
  rate,ref=wavfile.read(r['reference']);row=reported[offset+i];assert r['id']==row['id']
  if group=='existing165':b=np.load(F/'trial/audio/H0'/f'{i:03d}.npy',allow_pickle=False);y=np.load(F/'trial/audio/H1'/f'{i:03d}.npy',allow_pickle=False);scalar=np.load(R/'trial/audio/H1'/f'{i:03d}.npy',allow_pickle=False)
  elif group=='fresh18':b=wavfile.read(R/'fresh/audio/H0'/f'{i:02d}.wav')[1];y=np.load(F/'fresh18'/f'{i:03d}.npy',allow_pickle=False);scalar=wavfile.read(R/'fresh/audio/H1'/f'{i:02d}.wav')[1]
  else:b=np.load(R/'validation/audio/H0'/f'{i:03d}.npy',allow_pickle=False);y=np.load(F/'broad558'/f'{i:03d}.npy',allow_pickle=False);scalar=np.load(R/'validation/audio/H1'/f'{i:03d}.npy',allow_pickle=False)
  assert y.tobytes()==scalar.tobytes() and b.shape==y.shape==ref.shape and np.isfinite(y).all()
  for label,a in [('H0',b),('H1',y)]:
   e=a.astype(float)-ref.astype(float);peak=float(np.max(abs(e)));rms=float(np.sqrt(np.mean(e*e)));m=row['models'][label]['full'];assert peak==m['peak_FS'] and rms==m['rms_FS']
   checks.append({'suite':group,'index':i,'model':label,'rms_FS':rms,'peak_FS':peak,'raw_sha256':sha(a)})
 offset+=n
A=O/'17-release-expm1/actual-short-wake-integration';actual=json.loads((A/'ACTUAL-RESULTS.json').read_text())['rows']
for row in actual:
 r=row['record'];_,ref=wavfile.read(r['reference']);arrays={}
 for label in ['H0','H1']:
  m=row['models'][label];_,a=wavfile.read(m['path']);arrays[label]=a;e=a.astype(float)-ref.astype(float);peak=float(np.max(abs(e)));rms=float(np.sqrt(np.mean(e*e)));assert peak==m['peak_FS'] and rms==m['rms_FS'];assert sha(a)==m['raw_sha256']
  checks.append({'suite':'actual-VST3','index':r['index'],'model':label,'rms_FS':rms,'peak_FS':peak,'raw_sha256':sha(a)})
 if r['role']=='continuous':assert arrays['H0'].tobytes()==arrays['H1'].tobytes()
 b,c=row['models']['H0'],row['models']['H1'];assert c['peak_FS']<=b['peak_FS'] and c['rms_FS']<=b['rms_FS']
 if r['role']!='continuous':assert c['peak_FS']<=.99*b['peak_FS'] and c['rms_FS']<=.99*b['rms_FS']
C=F/'abi-cpu';cap=json.loads((C/'CAPTURES.json').read_text());cpu=json.loads((C/'RESULTS.json').read_text());raw=np.fromfile(C/'timed-output.f32',np.float32);original=np.load(R/'cpu/audio.npy',allow_pickle=False)
# SDK ABI export stores each callback's L plane then R plane, not interleaved.
# This is storage decoding; no sample/time/gain adjustment is performed.
scalar_runs=json.loads((R/'cpu/RESULTS.json').read_text())['runs']
lookup={(r['rate'],r['prefix'],r['repeat'],r['label']):r['index'] for r in scalar_runs}
samples=[]
for call in cap['calls']:
 assert call['frames']==32
 start=call['output_word_offset'];y=raw[start:start+64].reshape(2,32).T.copy()
 expected=original[lookup[(call['rate'],call['prefix'],call['repeat'],call['model'])]]
 assert y.tobytes()==expected.tobytes() and np.isfinite(y).all()
 samples.append(y)
assert raw.size==cap['timed_output_words']==22400
assert len(cap['calls'])==350
for g in cpu['summary']:
 selected=[r for r in cap['calls'] if r['rate']==g['rate'] and r['prefix']==g['prefix']]
 assert len(selected)==14
 for label in ['H0','H1']:assert max(r['nanoseconds'] for r in selected if r['model']==label)==g['maximum_ns'][label]
 assert g['maximum_ns']['H1']<=32/g['rate']*1e9
result={'all_pass':True,'complete_outputs':len(checks),'scalar_parity_complete_records':741,'actual_plugin_conditions':18,'actual_SDK_ABI_callbacks_scalar_wordexact':350,'actual_SDK_ABI_conditions_nominal_deadlines_pass':25,'scope':'Coordinator independently reloaded all741final baseline/candidate reference comparisons and scalar words, all36actual VST3 WAVs, and350actualSDK timed arrays; recomputed complete raw stereo metrics and25maximum deadline summaries. Reused selection/repeats/controls are not independent audio conditions. No hardware guarantee.','rows':checks}
(O/'COORDINATOR-SHORT-WAKE-AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
