import ctypes,json,time
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.optimize import least_squares
P=Path(__file__).resolve().parent;OUT=P.parent
lib=ctypes.CDLL(str(P/'libmodel.dylib'));ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');model=lib.model_predict_scaled;model.argtypes=[ctypes.c_size_t,ptr,ptr,ptr,ptr,ctypes.c_int,ctypes.c_int,ctypes.c_double];model.restype=None
reports=[];prior=json.loads((OUT/'fastapprox-dynamic-fits.json').read_text())
for fat in (50,100):
 datasets=[]
 for name,folder in [('plateaus','reference'),('heldout_steps','reference'),('nyquist_steps','static-reference')]:
  base=wavfile.read(OUT/f'{folder}/F0_C0_G0/{name}.wav')[1].astype(float)
  y=wavfile.read(OUT/f'{folder}/F{fat}_C0_G0/{name}.wav')[1].astype(float)[:,1].copy()
  datasets.append((name,np.ascontiguousarray(base[:,1]),np.ascontiguousarray(np.max(abs(base),axis=1)),y))
 p0=np.array(next(r for r in prior if r['fatness']==fat and r['gain_mode']==2)['parameters']);p0[2]=.9
 for state_scale in (1.,1/1.1219635009765625):
  for sm in range(6):
   def predict(meas,det,p):
    out=np.empty(len(meas));model(len(meas),meas,det,out,p,2,sm,state_scale);return out
   def residual(v):
    p=np.array([v[0],v[1],.9,v[2],p0[4]]);parts=[]
    for name,meas,det,y in (datasets[0],datasets[2]):
     out=predict(meas,det,p);parts.append((out-y)[::8]/(.001*np.sqrt(len(y)/8)))
    return np.concatenate(parts)
   st=time.monotonic();fit=least_squares(residual,p0[[0,1,3]],diff_step=2e-4,x_scale='jac',max_nfev=40,ftol=1e-10,xtol=1e-10,gtol=1e-10)
   p=np.array([fit.x[0],fit.x[1],.9,fit.x[2],p0[4]]);rr=[]
   for name,meas,det,y in datasets:
    d=predict(meas,det,p)-y;rr.append({'name':name,'max':float(max(abs(d))),'rmse':float(np.sqrt(np.mean(d*d)))})
   row={'fatness':fat,'gain_mode':2,'state_mode':sm,'state_scale':state_scale,'parameters':p.tolist(),'nfev':int(fit.nfev),'cost':float(fit.cost),'elapsed':time.monotonic()-st,'rows':rr}
   reports.append(row);(OUT/'fastapprox-state-fits.json').write_text(json.dumps(reports,indent=2)+'\n');print(json.dumps(row),flush=True)
