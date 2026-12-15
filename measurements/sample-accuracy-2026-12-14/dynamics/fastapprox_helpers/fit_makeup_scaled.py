import ctypes,json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.optimize import minimize_scalar
P=Path(__file__).resolve().parent;OUT=P.parent;SUITE=OUT.parent/'automation/suite'
lib=ctypes.CDLL(str(P/'libmakeup.dylib'));ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');fun=lib.makeup_scaled_curve;fun.argtypes=[ctypes.c_size_t,ptr,ptr,ctypes.c_double,ctypes.c_float,ctypes.c_float,ctypes.c_int,ctypes.c_int,ctypes.c_int];fun.restype=None
reports=[]
for rate in (44100,96000):
 base=wavfile.read(OUT/f'makeup-automation-baseline-{rate}/F0/quiet_noise.wav')[1].astype(float);y=wavfile.read(SUITE/f'reference-{rate}/fatness/quiet_noise.wav')[1].astype(float)
 case=next(c for c in json.loads((SUITE/f'plan-reference-{rate}.json').read_text())['cases'] if c['name']=='fatness');events=[e['frame'] for e in case['events']];targets=np.zeros(len(y))
 for e in case['events']:targets[e['frame']:]=e['parameters']['0']
 train=slice(events[0],events[0]+int(rate*.2));n=train.stop
 for scale,offset in [(1,0),(5,0),(34,0),(39,0),(39,1),(40,0),(100,0)]:
  for sm in range(1,6):
   for cm in (0,1):
    def prediction(tau,count):
     out=np.empty(count);fun(count,targets[:count],out,1-np.exp(-1/(tau*rate)),scale,offset,sm,cm,1);return base[:count]*out[:,None]
    def loss(tau):
     d=prediction(tau,n)[train]-y[train];return np.mean(d*d)
    fit=minimize_scalar(loss,bounds=(.0099,.0101),method='bounded',options={'xatol':1e-12,'maxiter':100})
    z=prediction(fit.x,len(y));rows=[]
    for event in events:
     d=z[event:event+int(rate*.2)]-y[event:event+int(rate*.2)];rows.append({'frame':event,'max':float(np.max(abs(d))),'rmse':float(np.sqrt(np.mean(d*d)))})
    reports.append({'rate':rate,'scale':scale,'offset':offset,'state_mode':sm,'coefficient_mode':cm,'tau':float(fit.x),'train_mse':float(fit.fun),'rows':rows})
 reports.sort(key=lambda r:(r['rate'],r['train_mse']));(OUT/'makeup-scaled-snap-fits.json').write_text(json.dumps(reports,indent=2)+'\n')
 for r in [r for r in reports if r['rate']==rate][:8]:print(json.dumps(r),flush=True)
