#!/usr/bin/env python3
"""Recheck fixed first-wake evidence without rendering or fitting."""
import csv,hashlib,json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
for f,h in read(P/'FROZEN-BEFORE.json')['files'].items():assert sha(Path(f))==h,f
for f,h in read(P/'PREDICTIONS-LOCK.json')['files'].items():assert sha(P/f)==h,f
for role in ['reference','fatstack']:
 for f,h in read(P/f'RENDER-PROVENANCE-{role}.json')['files'].items():assert sha(P/f)==h,f
for r in read(P/'NATIVE-PREDICTIONS.json')['records']:
 assert sha(P/r['file'])==r['wav_sha256']
 rate,x=wavfile.read(P/r['file']);assert rate==r['rate'] and hashlib.sha256(x.tobytes()).hexdigest()==r['raw_audio_sha256']
line='                if(newActivation && n==0)\n                    colorStart=colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);\n'
assert (P/'H0.cpp').read_text().count(line)==1
assert (P/'H1.cpp').read_text()==(P/'H0.cpp').read_text().replace(line,'')
def audio(role,r):return wavfile.read(P/f'{role}-{r["rate"]}'/('C'+str(r['color']).replace('.','p'))/(r['probe']+'.wav'))[1]
result=read(P/'RESULTS.json');count=0;parity=0
for r in result['rows']:
 target=audio('reference',r)
 h0=audio('native-H0',r);actual=audio('fatstack',r);assert h0.tobytes()==actual.tobytes();parity+=1
 for model in ['H0','H1']:
  z=audio('native-'+model,r)
  for window,part in [('firstframe',slice(0,1)),('first64',slice(0,64)),('complete',slice(None))]:
   a,b=z[part],target[part];e=a.astype(np.float64)-b.astype(np.float64);m=r['models'][model][window]
   assert float(abs(e).max())==m['max_abs_error']
   assert float(np.sqrt(np.square(e).sum()/e.size))==m['rmse']
   assert (a.tobytes()==b.tobytes())==m['audio_bytes_equal']
   count+=1
report={'all_locked_dependencies_and_rendered_hashes_unchanged':True,'H1_exact_two_line_removal_only':True,
 'actual_H0_native_bitwise_equal_recordings':parity,'independently_recomputed_model_window_metrics':count,
 'reference_gate_failures_retained':sum(g['role']=='reference' and not g['all_pass'] for g in result['gates']),
 'scope':'No new recordings, model/source changes, fits or expanded hypothesis. Failed strict linearity controls prevent exact isolated-coefficient interpretation.',
 'audit_script_sha256':sha(Path(__file__))}
(P/'INDEPENDENT-AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
with (P/'MODEL-COMPARISONS.csv').open('w',newline='') as stream:
 fields=['rate','color','probe','model','window','max_abs_error','rmse','audio_bytes_equal','samples_over_1e_minus6'];w=csv.DictWriter(stream,fieldnames=fields);w.writeheader()
 for r in result['rows']:
  for model,windows in r['models'].items():
   for window,metric in windows.items():w.writerow({**{k:r[k] for k in ['rate','color','probe']},'model':model,'window':window,**metric})
print(json.dumps(report,indent=2))
