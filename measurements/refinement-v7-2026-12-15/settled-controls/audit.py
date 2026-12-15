#!/usr/bin/env python3
"""Independent re-read of frozen static-study audio; no new renders or fits."""
import hashlib,json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
for f,h in load(P/'FROZEN-BEFORE.json')['files'].items():assert sha(Path(f))==h,f
audios={};input_checks={};starts={2:576000,10:1344000,20:2304000};N=24000
for label in ['full','half']:
 rate,x=wavfile.read(P/'inputs'/(label+'.wav'));assert rate==96000 and x.shape==(2328000,2)
 assert np.array_equal(x,np.tile(x[:4800],(485,1)))
 assert all(x[a:a+N].tobytes()==x[576000:600000].tobytes() for a in starts.values())
 input_checks[label]={'periodic_words_exact':True,'all_evaluation_input_windows_bitwise_equal':True,'raw_audio_sha256':hashlib.sha256(x.tobytes()).hexdigest()}
 audios['input',label]=x
assert np.array_equal(audios['input','full'],audios['input','half']*np.float32(2))
window_hashes=[];product_summary={};cross=[]
for product in ['reference','fatstack']:
 expected=load(P/f'RESULTS-{product}.json');plan=load(P/f'plan-{product}.json');index={(r['final_color'],r['history'],r['input'],r['wait_seconds']):r for r in expected['history_windows']}
 prefix={'reference':'1','fatstack':'Color'}[product]
 for case in plan['cases']:
  assert [e['frame'] for e in case['events']]==[48000,96000,144000,192000,240000,288000,336000,384000]
  c=float(case['name'].split('_')[0][1:].replace('p','.'))
  assert np.float32(case['events'][-1]['parameters'][prefix]).tobytes()==np.float32(c).tobytes()
  for label in ['full','half']:
   path=P/product/case['name']/(label+'.wav');rate,x=wavfile.read(path);assert rate==96000 and x.shape==(2328000,2) and x.dtype==np.float32
   audios[product,case['name'],label]=x
   for wait,start in starts.items():window_hashes.append({'product':product,'case':case['name'],'input':label,'wait_seconds':wait,'raw_sha256':hashlib.sha256(x[start:start+N].tobytes()).hexdigest()})
 for row in expected['history_windows']:
  case='C'+str(row['final_color']).replace('.','p')+'_'+row['history'];static='C'+str(row['final_color']).replace('.','p')+'_static';a=starts[row['wait_seconds']]
  x=audios[product,case,row['input']][a:a+N].astype(np.float64);y=audios[product,static,row['input']][a:a+N].astype(np.float64)
  delta=x-y;maximum=float(abs(delta).max());rms=float(np.sqrt(np.square(delta).sum()/delta.size))
  assert maximum==row['raw']['max_abs_difference'] and rms==row['raw']['rms_difference']
 controls={}
 for case,static in [('C0p0_fromlow','C0p0_static'),('C1p0_fromhigh','C1p0_static')]:
  for label in ['full','half']:
   controls[case+'_'+label]=audios[product,case,label].tobytes()==audios[product,static,label].tobytes()
 assert all(controls.values())
 product_summary[product]={'all96window_metrics_independently_recomputed':True,'complete_recording_endpoint_duplicate_controls':controls,'activity_headroom_pass':expected['all_activity_headroom_gates_pass'],'exact_full_half_pass':expected['all_exact_power2_gates_pass']}
for case in load(P/'plan-reference.json')['cases']:
 for label in ['full','half']:
  for wait,start in starts.items():
   x=audios['fatstack',case['name'],label][start:start+N].astype(np.float64);y=audios['reference',case['name'],label][start:start+N].astype(np.float64);e=x-y
   cross.append({'case':case['name'],'input':label,'wait_seconds':wait,'max_abs_error':float(abs(e).max()),'rms_error':float(np.sqrt(np.square(e).sum()/e.size)),
    'audio_bits_equal':x.tobytes()==y.tobytes(),'note':'Descriptive cross-product errors at explicitly mapped current settings; no gain fitting, alignment, latency adjustment or perceptual claim.'})
dump(P/'INDEPENDENT-AUDIT.json',{'scope':'No new renders/models/fits. Separately re-read raw audio, independently validate periodic words/phase, final targets/event schedule, endpoint duplicate full recordings and all192 history-window metric rows.',
 'dependencies_unchanged':True,'input_checks':input_checks,'product_checks':product_summary,'window_hashes':window_hashes,'audit_script_sha256':sha(Path(__file__))})
dump(P/'CROSS-PRODUCT-WINDOWS.json',{'scope':'Secondary descriptive analysis of the already frozen two-product audio. Primary study question remains within-product static history invariance. No new fit or render.','rows':cross})
print(json.dumps(product_summary,indent=2))
