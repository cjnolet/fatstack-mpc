import ctypes,json,struct
from pathlib import Path
import numpy as np
from scipy.io import wavfile
P=Path(__file__).resolve().parent;OUT=P.parent;SUITE=OUT.parent/'automation/suite'
lib=ctypes.CDLL(str(P/'libmakeup.dylib'));ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');fun=lib.makeup_db_curve;fun.argtypes=[ctypes.c_size_t,ptr,ptr,ctypes.c_float,ctypes.c_int];fun.restype=None
reports=[]
for rate in (44100,48000,96000):
 if rate==48000:
  base=wavfile.read(OUT/'makeup-automation-48000/F0/quiet_noise.wav')[1].astype(float);y=wavfile.read(OUT/'makeup-automation-48000/steps/quiet_noise.wav')[1].astype(float);case=json.loads((OUT/'makeup-automation-48000-plan.json').read_text())['cases'][1]
 else:
  base=wavfile.read(OUT/f'makeup-automation-baseline-{rate}/F0/quiet_noise.wav')[1].astype(float);y=wavfile.read(SUITE/f'reference-{rate}/fatness/quiet_noise.wav')[1].astype(float);case=next(c for c in json.loads((SUITE/f'plan-reference-{rate}.json').read_text())['cases'] if c['name']=='fatness')
 events=[e['frame'] for e in case['events']];targets=np.zeros(len(y))
 for e in case['events']:targets[e['frame']:]=e['parameters']['0']
 bits=struct.unpack('I',np.float32(np.exp(-1/(.01*rate))).tobytes())[0];rows=[]
 for b in range((bits//64-12)*64,(bits//64+13)*64,64):
  decay=struct.unpack('f',struct.pack('I',b))[0];ratios=np.empty(len(y));fun(len(y),targets,ratios,decay,1);z=base*ratios[:,None];rr=[]
  for event in events:
   d=z[event:event+int(rate*.2)]-y[event:event+int(rate*.2)];rr.append({'frame':event,'max':float(np.max(abs(d))),'rmse':float(np.sqrt(np.mean(d*d)))})
  rows.append({'decay':decay,'bits':hex(b),'rows':rr})
 rows.sort(key=lambda r:sum(v['rmse'] for v in r['rows']));report={'rate':rate,'best':rows[0],'second_best':rows[1]};reports.append(report);print(json.dumps(report),flush=True)
(OUT/'makeup-decay-validation.json').write_text(json.dumps(reports,indent=2)+'\n')
