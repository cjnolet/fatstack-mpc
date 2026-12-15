import json,sys,numpy as np
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import lfilter
sys.path.insert(0,'tools');import research_sample_linear as m
coefs=json.loads((m.ROOT/'color-rational-noise-coefficients.json').read_text());rows=[]
gain=1.1219635009765625
for row in coefs:
 rate=row['sr'];color=row['color'];p=np.array(row['measured'],np.float32)
 for probe in ('quiet_logchirp.wav','moderate_logchirp.wav'):
  path=Path('measurements/model-v2-2026-12-14/spectrum')/f'reference-{rate}'
  source=wavfile.read(path/'F0_C0_G0'/probe)[1].astype(float);target=wavfile.read(path/f'F0_C{color}_G0'/probe)[1].astype(float)
  for scale in (1.,gain):
   reconstructed=(source/scale).astype(np.float32).astype(float);extended=np.concatenate([reconstructed,reconstructed])
   for mode in range(4):
    if mode==3:
     output=lfilter(p[:3].astype(float),np.r_[1.,p[3:].astype(float)],extended,axis=0)[len(source):]
    else:
     b=np.array([p[:3],[1,0,0]],np.float32);a=np.array([np.r_[1.,p[3:]],[1,0,0]],np.float32)
     output=m.simulate(extended,b,a,1.,mode,0)[len(source):]
    predicted=(output*scale).astype(np.float32).astype(float)
    rows.append({'sample_rate':rate,'color':color,'probe':probe,'gain_reconstruction':scale,'realization':['DF1','DF2T','DF2','double_state'][mode],**m.metrics(predicted,target),'middle_500_trimmed':m.metrics(predicted[500:-500],target[500:-500])})
(m.ROOT/'color-reconstructed-realizations.json').write_text(json.dumps(rows,indent=2)+'\n')
for rate in [44100,48000,96000]:
 print(rate)
 for color in [50,100]:
  rs=[r for r in rows if r['sample_rate']==rate and r['color']==color and r['probe']=='moderate_logchirp.wav'];rs.sort(key=lambda r:r['middle_500_trimmed']['rms_error'])
  for r in rs: print(color,r['gain_reconstruction'],r['realization'],r['middle_500_trimmed']['rms_error'],r['middle_500_trimmed']['maximum_absolute_sample_error'])
