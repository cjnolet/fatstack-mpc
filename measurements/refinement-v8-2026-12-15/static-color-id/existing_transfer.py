#!/usr/bin/env python3
"""Read-only transfer identification diagnostics on already frozen v7 audio."""
import hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.optimize import least_squares
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
OLD=ROOT/'measurements/refinement-v7-2026-12-15/settled-controls'
RATE=96000;FREQ=np.array([20,40,80,160,320,640,1280,2560,5120,6720,10240,15360,20000],float)
STARTS={2:576000,10:1344000,20:2304000};COLORS=[0.,.04,.11,1.]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def value(z):return {'real':float(z.real),'imag':float(z.imag),'amplitude_db':float(20*np.log10(abs(z))),'phase_degrees':float(np.angle(z,deg=True))}
def coefficients(theta,restricted=False):
 fp,zeta=np.exp(theta[:2]);rho=np.tan(np.pi*fp/RATE);n0,n1=theta[2:4];n2=1+rho*rho*(n0-1) if restricted else theta[4]
 d0=1/rho**2+2*zeta/rho+1
 b=np.array([n2/rho**2+n1/rho+n0,-2*n2/rho**2+2*n0,n2/rho**2-n1/rho+n0])/d0
 a=np.array([1.,(-2/rho**2+2)/d0,(1/rho**2-2*zeta/rho+1)/d0])
 return fp,zeta,n0,n1,n2,b,a
def response(theta,f=FREQ,restricted=False):
 fp,zeta,n0,n1,n2,_,_=coefficients(theta,restricted);u=1j*np.tan(np.pi*np.asarray(f)/RATE)/np.tan(np.pi*fp/RATE)
 return (n2*u*u+n1*u+n0)/(u*u+2*zeta*u+1)
def fit(color,target,restricted):
 # One fixed, well-scaled continuous stable denominator parameterization; no grid.
 fp=40+6680*color**3.219;A=10**((8*color)/40);w=2*np.pi*fp/RATE;zeta=np.sinh(np.log(2)/2*1.893*w/np.sin(w))/A
 initial=np.array([np.log(fp),np.log(zeta),1.,2*zeta*A*A]+([] if restricted else [1.]))
 def residual(t):
  e=response(t,restricted=restricted)-target;return np.r_[e.real,e.imag]
 lower=[np.log(10),np.log(.05),-2.,-20.]+([] if restricted else [.5]);upper=[np.log(200),np.log(5),4.,20.]+([] if restricted else [1.5])
 result=least_squares(residual,initial,bounds=(lower,upper),x_scale='jac',max_nfev=2000,ftol=1e-13,xtol=1e-13,gtol=1e-13)
 fp,zeta,n0,n1,n2,b,a=coefficients(result.x,restricted);poles=np.roots(a);singular=np.linalg.svd(result.jac,compute_uv=False)
 grid=np.geomspace(.001,20000,30000);magnitudes=abs(response(result.x,grid,restricted));peak=int(np.argmax(magnitudes))
 return result.x,{'hypothesis':'b1=a1 imposed only here' if restricted else 'Free numerator, stable generic real biquad; b1=a1 not assumed',
  'success':bool(result.success),'evaluations':result.nfev,'training_complex_rms':float(np.sqrt(np.mean(abs(residual(result.x)[:len(FREQ)]+1j*residual(result.x)[len(FREQ):])**2))),
  'denominator_natural_frequency_hz':float(fp),'denominator_Q':float(1/(2*zeta)),'extrapolated_DC_gain':float(n0),'extrapolated_DC_gain_db':None if n0<=0 else float(20*np.log10(n0)),
  'Nyquist_gain':float(n2),'numerator_u_coefficient':float(n1),'b':b.tolist(),'a':a.tolist(),'b1_minus_a1':float(b[1]-a[1]),'max_pole_radius':float(max(abs(poles))),
  'model_peak_frequency_hz':float(grid[peak]),'model_peak_db':float(20*np.log10(magnitudes[peak])),'Jacobian_singular_values':singular.tolist(),'Jacobian_condition_number':float(singular[0]/singular[-1]),
  'fit_parameter_bounds':{'frequency_hz':[10,200],'zeta':[.05,5],'n0':[-2,4],'n1':[-20,20],'n2':None if restricted else [.5,1.5]},'bound_active':result.active_mask.tolist(),
  'scope':'Exploratory effective steady LTI diagnostic on existing reused13tones, not a target-generation law or productionlookup. DC is extrapolated; HPzeros prevent directDCmeasurement. No scoring gain/time adjustment.'}
def main():
 OUT.mkdir(parents=True,exist_ok=True);dependencies={};arrays={};tones={};rows=[]
 for product in ['reference','fatstack']:
  for scalar in ['full','half']:
   for color in COLORS:
    p=OLD/product/('C'+str(color).replace('.','p')+'_static')/(scalar+'.wav');dependencies[str(p)]=sha(p);sr,x=wavfile.read(p);assert sr==RATE and x.dtype==np.float32
    arrays[product,scalar,color]=x
    for wait,start in STARTS.items():
     y=x[start:start+24000].astype(np.float64);assert y.shape==(24000,2)
     tones[product,scalar,color,wait]=np.fft.rfft(y.reshape(5,4800,2),axis=1)[:,(FREQ/20).astype(int),:]*2/4800
 for scalar in ['full','half']:
  p=OLD/'inputs'/(scalar+'.wav');dependencies[str(p)]=sha(p);sr,x=wavfile.read(p);assert sr==RATE
  input_tones=np.fft.rfft(x[576000:580800].astype(np.float64),axis=0)[(FREQ/20).astype(int)]*2/4800
  for product in ['reference','fatstack']:
   for color in COLORS:
    for wait in STARTS:
     current=tones[product,scalar,color,wait];neutral=tones[product,scalar,0.,wait]
     for k,f in enumerate(FREQ):
      for ch in [0,1]:
       yy=np.mean(current[:,k,ch]);nn=np.mean(neutral[:,k,ch]);ratio=yy/nn;period_ratios=current[:,k,ch]/neutral[:,k,ch]
       rows.append({'product':product,'scalar':scalar,'color':color,'wait_seconds':wait,'channel':ch,'frequency_hz':int(f),
        'input_complex':value(input_tones[k,ch]),'output_complex':value(yy),'complete_plugin_transfer':value(yy/input_tones[k,ch]),'relative_to_C0':value(ratio),
        'five_period_gain_db_range':float(np.ptp(20*np.log10(abs(period_ratios)))),'five_period_phase_degrees_range':float(np.ptp(np.unwrap(np.angle(period_ratios))*180/np.pi))})
 fits=[]
 for product in ['reference','fatstack']:
  for color in [.04,.11]:
   neutral=np.mean(tones[product,'full',0.,20],axis=0);target=np.mean(tones[product,'full',color,20],axis=0)/neutral
   for restricted in [False,True]:
    theta,model=fit(color,target[:,0],restricted);model.update({'product':product,'color':color,'training':'Left/full20shold13tones only; right/time/half data excluded from fit.'});validations=[]
    for scalar in ['full','half']:
     for wait in [2,10,20]:
      actual=np.mean(tones[product,scalar,color,wait],axis=0)/np.mean(tones[product,scalar,0.,wait],axis=0);predicted=response(theta,restricted=restricted)
      for ch in [0,1]:
       e=predicted-actual[:,ch];validations.append({'scalar':scalar,'wait_seconds':wait,'channel':ch,'training_condition':scalar=='full' and wait==20 and ch==0,
        'complex_rms_difference':float(np.sqrt(np.mean(abs(e)**2))),'max_amplitude_db_difference':float(np.max(abs(20*np.log10(abs(predicted/actual[:,ch]))))),
        'max_phase_degrees_difference':float(np.max(abs(np.angle(predicted/actual[:,ch],deg=True))))})
    model['heldout_existing_channel_time_scalar_diagnostics']=validations;fits.append(model)
 for p,h in dependencies.items():assert sha(Path(p))==h,p
 dump(OUT/'EXISTING-TRANSFER.json',{'scope':'Existingv7staticonly, notnewaudio. Ratio-to-C0 cancelscommonHP/scalarapproximately; it is relative transfer, not absoluteisolatedColor proof. Complete raw source recordings are unchanged. No outputfit/timealignment.',
  'frequencies_hz':FREQ.tolist(),'records':rows,'exploratory_biquad_fits':fits,'dependencies_unchanged':True,'dependencies_sha256':dependencies,'analysis_script_sha256':sha(Path(__file__))})
 for fitrow in fits:print({k:fitrow[k] for k in ['product','color','hypothesis','training_complex_rms','denominator_natural_frequency_hz','denominator_Q','extrapolated_DC_gain_db','model_peak_frequency_hz','model_peak_db','Jacobian_condition_number','bound_active']})
if __name__=='__main__':main()
