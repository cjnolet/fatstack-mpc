import sys,json
sys.path.insert(0,'tools')
import research_sample_linear as m
import numpy as np
from scipy.optimize import least_squares
from scipy.io import wavfile
from pathlib import Path
rate=44100
freq=m.FREQUENCIES;ids=np.rint(freq*4).astype(int);delta=1-np.exp(-2j*np.pi*freq/rate);z=1-delta
responses=[]
for peak in (.02,.2):
 name=f'periodic_multitone_{peak:g}.wav'
 x=wavfile.read(m.ROOT/f'input-{rate}'/name)[1].astype(float);y=wavfile.read(m.ROOT/f'reference-{rate}/F0_C0_G0'/name)[1].astype(float)
 xf=np.fft.rfft(x,axis=0)[ids];yf=np.fft.rfft(y,axis=0)[ids]
 responses.append(np.sum(xf.conj()*yf,axis=1)/np.sum(abs(xf)**2,axis=1))
target=np.mean(responses,axis=0)
p=np.array(json.loads((m.ROOT/'fit-44100.json').read_text())['parameters']+[0,0,0,0])
def response(p,fr):
 zz=np.exp(-2j*np.pi*fr/rate);dd=1-zz;out=p[4]*np.ones(len(fr),complex)
 for i, (d,dc) in enumerate(((p[0]/1000,p[1]/1e6),(p[2]/1000,p[3]/1e6))):
  b0=1-d/2-dc/4
  out*=(b0*dd*dd+p[5+2*i]*1e-6*zz*dd+p[6+2*i]*1e-6*zz)/(dd*dd+d*zz*dd+dc*zz)
 return out
w=1/np.maximum(abs(target),.01)
def residual(p):
 e=(response(p,freq)-target)*w
 return np.r_[e.real,e.imag]
rows=[]
for free in [1,2,3]:
 # free=1 dc numerator only, free=2 antisymmetric only, free=3 both
 idsfree=np.r_[np.arange(5),[6,8] if free==1 else [5,7] if free==2 else [5,6,7,8]]
 def res(p2):
  pp=p.copy();pp[idsfree]=p2;return residual(pp)
 r=least_squares(res,p[idsfree],x_scale='jac',max_nfev=2000,diff_step=1e-4,ftol=1e-14,xtol=1e-14,gtol=1e-14)
 pp=p.copy();pp[idsfree]=r.x
 row={'free':free,'p':pp.tolist(),'cost':r.cost,'complex_max':float(np.max(abs(response(pp,freq)-target))),'validation':[]}
 data=Path('measurements/model-v2-2026-12-14/spectrum')
 for name in ('quiet_fullband_noise.wav','quiet_logchirp.wav','moderate_logchirp.wav'):
  x=wavfile.read(data/f'input-{rate}'/name)[1].astype(float);t=wavfile.read(data/f'reference-{rate}/F0_C0_G0'/name)[1].astype(float)
  f=np.fft.rfftfreq(len(x),1/rate);pred=np.fft.irfft(np.fft.rfft(x,axis=0)*response(pp,f)[:,None],n=len(x),axis=0)
  row['validation'].append({'probe':name,**m.metrics(pred,t)})
 print(json.dumps(row),flush=True);rows.append(row)
(m.ROOT/'free-hp-fit-44100.json').write_text(json.dumps(rows,indent=2)+'\n')
print('amplitude response diff',np.max(abs(responses[0]-responses[1])))
