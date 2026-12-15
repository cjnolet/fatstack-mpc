import numpy as np,json,sys
from scipy.io import wavfile
from scipy.optimize import least_squares
from pathlib import Path
sys.path.insert(0,'tools');import research_sample_linear as m
rows=[]
for sr in [44100,48000,96000]:
 data=Path('measurements/model-v2-2026-12-14/spectrum')
 for c in [50,100]:
  src=wavfile.read(data/f'reference-{sr}/F0_C0_G0/quiet_fullband_noise.wav')[1].astype(float);target=wavfile.read(data/f'reference-{sr}/F0_C{c}_G0/quiet_fullband_noise.wav')[1].astype(float)
  xf=np.fft.rfft(src,axis=0);yf=np.fft.rfft(target,axis=0);f=np.fft.rfftfreq(len(src),1/sr)
  ids=(f>100)&(f<min(20000,sr*.49));z=np.exp(-2j*np.pi*f[ids]/sr)
  weight=(np.sum(abs(xf[ids])**2,axis=1))**.5
  targeth=np.sum(xf[ids].conj()*yf[ids],axis=1)/np.sum(abs(xf[ids])**2,axis=1)
  def h(p):
   fc,bw,db,dc=p;w=2*np.pi*fc/sr;A=10**(db/40);alpha=np.sin(w)*np.sinh(np.log(2)/2*bw*w/np.sin(w));a0=1+alpha/A
   b=np.array([1+alpha*A,-2*np.cos(w)+dc*1e-6,1-alpha*A])/a0;a=np.array([1,-2*np.cos(w)/a0,(1-alpha/A)/a0]);return m.transfer(b,a,z)
  def res(p):
   e=(h(p)-targeth)*weight;return np.r_[e.real,e.imag]
  p=[40+6680*(c/100)**3.219,1.893,8*c/100,0]
  r=least_squares(res,p,diff_step=1e-4,x_scale='jac',max_nfev=1000,ftol=1e-13,xtol=1e-13,gtol=1e-13)
  row={'sr':sr,'color':c,'params':r.x.tolist(),'cost':r.cost};rows.append(row)
print(json.dumps(rows,indent=2));(m.ROOT/'color-multirate-noise-fit.json').write_text(json.dumps(rows,indent=2)+'\n')
