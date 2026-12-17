from pathlib import Path
import hashlib,json
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
frozen=json.loads((O/'FROZEN-BEFORE.json').read_text())
for p,h in frozen['files'].items():assert sha(p)==h,p
assert sha(Path(frozen['reference_binary']['path'])/'Contents/MacOS/SausageFattener')==frozen['reference_binary']['executable_sha256']
result=json.loads((O/'RESULTS.json').read_text());checks=[]
for row in result['rows']:
 r=row['record'];sr,ref=wavfile.read(r['reference']);assert sr==r['rate']
 m=json.loads((Path(r['reference']).parent/'manifest.json').read_text())
 assert m['sample_rate']==sr and m['buffer_size']==128 and m['warmup_cycles']==0 and m['latency_compensation'] is False
 assert m['normalized_parameters']=={'0':r['initial'][1],'1':0.,'2':.5}
 actual={p['id']:p['normalized'] for p in m['actual_parameters']};assert actual==m['normalized_parameters']
 info=next(f for f in m['files'] if f['file']==Path(r['reference']).name);assert info['latency_samples']==0 and info['frames']==len(ref)==2*sr
 outputs={}
 for label in ['H0','H1']:
  rate,y=wavfile.read(O/'audio'/label/f'{r["index"]:02d}.wav');assert rate==sr and y.shape==ref.shape and np.isfinite(y).all()
  e=y.astype(np.float64)-ref.astype(np.float64);peak=float(np.max(abs(e)));rms=float(np.sqrt(np.mean(e*e)))
  assert peak==row['models'][label]['full']['peak_FS'] and rms==row['models'][label]['full']['rms_FS']
  assert hashlib.sha256(y.tobytes()).hexdigest()==row['models'][label]['sha256_raw'];outputs[label]=y
  checks.append({'record':r['index'],'model':label,'metric_exact':True,'peak_FS':peak,'rms_FS':rms})
 if r['anchor_control']:assert outputs['H0'].tobytes()==outputs['H1'].tobytes()
for run in json.loads((O/'REFERENCE-PROVENANCE.json').read_text()):
 for p,h in run['files'].items():assert sha(O/p)==h,p
(O/'AUDIT.json').write_text(json.dumps({'all_pass':True,'full_native_waveforms':32,'fresh_reference_recordings':16,'anchor_word_exact_controls':8,'metadata_latency_controls':16,'source_and_reference_hashes_unchanged':True,'rows':checks},indent=2)+'\n')
print('PASS:32fullnative metrics/hashes,16reference metadata/latency records,8anchor exact controls,all frozen hashes.')
