import ctypes,json,time
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.optimize import least_squares
P=Path(__file__).resolve().parent;OUT=P.parent
lib=ctypes.CDLL(str(P/'libmodel.dylib'));ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');model=lib.model_predict;model.argtypes=[ctypes.c_size_t,ptr,ptr,ptr,ptr,ctypes.c_int,ctypes.c_int];model.restype=None
reports=[]
for fat in (50,100):
 datasets=[]
 for name,folder in [('plateaus','reference'),('heldout_steps','reference'),('nyquist_steps','static-reference')]:
  base=wavfile.read(OUT/f'{folder}/F0_C0_G0/{name}.wav')[1].astype(float)
  y=wavfile.read(OUT/f'{folder}/F{fat}_C0_G0/{name}.wav')[1].astype(float)[:,1].copy()
  datasets.append((name,np.ascontiguousarray(base[:,1]),np.ascontiguousarray(np.max(abs(base),axis=1)),y))
 p0=np.array(json.loads((OUT/f'joint-static-fit-F{fat}.json').read_text())['params'])
 for gm in range(6):
  for sm in (0,1,3,4,5):
   residuals=[]
   for name,meas,det,y in datasets:
    out=np.empty(len(meas));model(len(meas),meas,det,out,p0,gm,sm);d=out-y
    residuals.append({'name':name,'max':float(max(abs(d))),'rmse':float(np.sqrt(np.mean(d*d)))})
   reports.append({'fatness':fat,'gain_mode':gm,'state_mode':sm,'parameters':p0.tolist(),'rows':residuals})
reports.sort(key=lambda r:(r['fatness'],sum(v['rmse'] for v in r['rows'])))
(OUT/'fastapprox-dynamic-comparison.json').write_text(json.dumps(reports,indent=2)+'\n')
for fat in (50,100):
 for r in [r for r in reports if r['fatness']==fat][:8]:print(r,flush=True)
