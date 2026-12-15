import numpy as np,json,sys
from pathlib import Path
from scipy.io import wavfile
from scipy.optimize import least_squares
sys.path.insert(0,'tools');import research_sample_linear as m
root=m.ROOT
rows=[]
for amp in (.02,.2,.5):
 y=wavfile.read(root/'impulse-reference-44100/F0_C0_G0'/f'impulse_{amp:g}.wav')[1][22050:].astype(float)
 for ch in (0,1):
  v=y[:,ch]
  for stride in (8,16,32,64):
   t=np.arange(32,4000,stride);target=v[t]
   # fit two damped oscillations directly; unknown amplitudes optimized linearly
   def poles(p):return (p[0]+1j*p[1])/1000,(p[2]+1j*p[3])/1000
   def model(p):
    p1,p2=poles(p);h1=np.exp(p1*t);h2=np.exp(p2*t)
    a=np.c_[h1.real,h1.imag,h2.real,h2.imag]
    return a@np.linalg.lstsq(a,target,rcond=None)[0]
   r=least_squares(lambda p:(model(p)-target)*1000,[-2.1,1.8,-3.2,2.7],diff_step=1e-4,x_scale='jac',ftol=1e-14,xtol=1e-14,gtol=1e-14,max_nfev=1000)
   cs=[]
   for pole in poles(r.x):
    z=np.exp(pole);cs.append([1,-2*z.real,abs(z)**2])
   rows.append({'amp':amp,'ch':ch,'stride':stride,'pole_params':r.x.tolist(),'a':cs,'rms':float(np.sqrt(np.mean((model(r.x)-target)**2))),'max':float(np.max(abs(model(r.x)-target)))})
print(json.dumps(rows,indent=2));(root/'impulse-poles-44100.json').write_text(json.dumps(rows,indent=2)+'\n')
