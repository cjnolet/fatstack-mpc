import numpy as np,json
from scipy.optimize import least_squares
from scipy.io import wavfile
import sys
sys.path.insert(0,'tools');import research_sample_linear as m
rate=44100;freq=m.FREQUENCIES;ids=np.rint(freq*4).astype(int)
def coeff(f,q,bw=False):
 w=2*np.pi*f/rate;c=np.cos(w);alpha=np.sin(w)*np.sinh(np.log(2)/2*q*w/np.sin(w)) if bw else np.sin(w)/(2*q);a0=1+alpha
 return np.array([(1+c)/2/a0,-(1+c)/a0,(1+c)/2/a0,-2*c/a0,(1-alpha)/a0])
def interp(initial,target,mode,n=32):
 a=initial.astype(np.float32);b=target.astype(np.float32)
 if mode==0:
  delta=np.array((b-a)/np.float32(32),np.float32)
  for i in range(n):a=np.array(a+delta,np.float32)
 elif mode==1:
  for i in range(100000):a=np.array(a+(b-a)*np.float32(1/32),np.float32)
 elif mode==2:
  delta=np.array((target-initial)/32,np.float32)
  for i in range(n):a=np.array(a+delta,np.float32)
 return a
x=wavfile.read(m.ROOT/'input-44100/periodic_multitone_0.2.wav')[1].astype(float);y=wavfile.read(m.ROOT/'reference-44100/F0_C0_G0/periodic_multitone_0.2.wav')[1].astype(float)
xf=np.fft.rfft(x,axis=0)[ids];yf=np.fft.rfft(y,axis=0)[ids];target=np.sum(xf.conj()*yf,axis=1)/np.sum(abs(xf)**2,axis=1);z=np.exp(-2j*np.pi*freq/rate)
rows=[]
for initf in [rate/2,rate/2-100,rate/2-100.392365]:
 initial=coeff(initf,2/3)
 for bw in [False,True]:
  for q in ([2/3,.667,.6666667,.67275813] if not bw else [2.,1.99998]):
   for mode in [0,1,2]:
    b=[];a=[]
    for f in [20,30]:
     c=interp(initial,coeff(f,q,bw),mode);b.append(c[:3]);a.append(np.r_[1,c[3:]])
    h=m.transfer(b[0],a[0],z)*m.transfer(b[1],a[1],z)
    gain=np.real(np.vdot(h,target))/np.vdot(h,h).real
    err=(h*gain-target)/np.maximum(abs(target),.025)
    rows.append({'initial_f':initf,'q_or_bw':q,'bw':bw,'mode':mode,'b':np.array(b).tolist(),'a':np.array(a).tolist(),'gain':gain,'rms':float(np.sqrt(np.mean(abs(err)**2)))})
rows.sort(key=lambda r:r['rms']);print(json.dumps(rows[:10],indent=2));(m.ROOT/'nominal-interpolated-hp-44100.json').write_text(json.dumps(rows,indent=2)+'\n')
