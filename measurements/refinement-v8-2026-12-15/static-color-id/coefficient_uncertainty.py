#!/usr/bin/env python3
"""Effective-coefficient uncertainty and frozen arithmetic comparison, not a LUT."""
import hashlib,importlib.util,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('fixed_transfer_analysis',HERE/'existing_transfer.py');fitmod=importlib.util.module_from_spec(spec);spec.loader.exec_module(fitmod)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def word(x):return int(np.float32(x).view(np.uint32))
def vector(theta):
 *_,b,a=fitmod.coefficients(theta,False);return np.r_[b,a[1:]]
def transfer(c,f=fitmod.FREQ):
 z=np.exp(-2j*np.pi*np.asarray(f)/96000);return (c[0]+c[1]*z+c[2]*z*z)/(1+c[3]*z+c[4]*z*z)
def pole_info(c):
 d0=1+c[3]+c[4];d2=1-c[3]+c[4];zeta=(1-c[4])/np.sqrt(d0*d2)
 return {'DC_denominator':float(d0),'DC_numerator':float(sum(c[:3])),'DC_gain_db':float(20*np.log10(abs(sum(c[:3])/d0))),
  'denominator_natural_frequency_hz':float(96000/np.pi*np.arctan(np.sqrt(d0/d2))),'denominator_Q':float(1/(2*zeta)),'max_pole_radius':float(max(abs(np.roots([1.,c[3],c[4]]))))}
def main():
 old=json.loads((HERE/'EXISTING-TRANSFER.json').read_text());arithmetic=json.loads((HERE/'arithmetic-comparison/RESULTS.json').read_text());rows=[]
 for color in [.04,.11]:
  estimates=[];fits=[];training=None
  for wait in [2,10,20]:
   for channel in [0,1]:
    rr=sorted([r for r in old['records'] if r['product']=='reference' and r['color']==color and r['scalar']=='full' and r['wait_seconds']==wait and r['channel']==channel],key=lambda r:r['frequency_hz'])
    target=np.array([complex(r['relative_to_C0']['real'],r['relative_to_C0']['imag']) for r in rr]);theta,details=fitmod.fit(color,target,False);coeff=vector(theta)
    estimates.append(coeff);fits.append({'wait_seconds':wait,'channel':channel,'coefficients':coeff.tolist(),**pole_info(coeff)})
    if wait==20 and channel==0:training=(theta,target,coeff)
  theta,target,coeff=training;estimates=np.array(estimates);ulp=abs(np.spacing(coeff.astype(np.float32)).astype(float));nearest=coeff.astype(np.float32).astype(float)
  step=1e-5;columns=[]
  for k in range(5):
   shift=np.zeros(5);shift[k]=step;columns.append((fitmod.response(theta+shift)-fitmod.response(theta-shift))/(2*step))
  derivative=np.array(columns).T;J=np.r_[derivative.real,derivative.imag];error=fitmod.response(theta)-target;variance=float(np.sum(abs(error)**2)/(2*len(target)-5));covtheta=variance*np.linalg.inv(J.T@J)
  cj=np.empty((5,5))
  for k in range(5):
   shifted=theta.astype(np.complex128);shifted[k]+=1j*1e-20;cj[:,k]=np.imag(vector(shifted))/1e-20
  cov=cj@covtheta@cj.T;std=np.sqrt(np.maximum(np.diag(cov),0));correlation=cov/np.maximum(std[:,None]*std[None,:],1e-300)
  empirical_cov=np.cov(estimates,rowvar=False,ddof=1);empirical_std=np.sqrt(np.diag(empirical_cov));weights=np.array([0,0,0,1,1.]);denom_sigma=float(np.sqrt(max(weights@cov@weights,0)))
  models=[]
  for trace in arithmetic['traces']:
   if trace['color']!=color:continue
   held=np.asarray(trace['states'][-1]['held_coefficients']);targetc=np.asarray(trace['states'][-1]['current_target_coefficients']);ratio=transfer(held)/target
   models.append({'model':trace['model'],'held_coefficients':held.tolist(),'current_target_coefficients':targetc.tolist(),'held_minus_target_in_float_ULPs':((held-targetc)/abs(np.spacing(targetc.astype(np.float32)).astype(float))).tolist(),
    'held_minus_effective_fit_in_float_ULPs':((held-coeff)/ulp).tolist(),'held_float_words':held.astype(np.float32).view(np.uint32).tolist(),**pole_info(held),
    '13tone_math_prediction_vs_reference_fit_data':{'complex_rms':float(np.sqrt(np.mean(abs(transfer(held)-target)**2))),'max_amplitude_error_db':float(np.max(abs(20*np.log10(abs(ratio))))),'max_phase_error_degrees':float(np.max(abs(np.angle(ratio,deg=True))))},
    'all_four_trace_snapshots_same_held_coefficients':all(s['held_coefficients']==trace['states'][-1]['held_coefficients'] for s in trace['states'])})
  rows.append({'color':color,'coefficient_order':['b0','b1','b2','a1','a2'],'training_condition':'Reference/full/left/20-second hold, all13 existing tones. Other channels/times diagnose observed variability.',
   'effective_fit_coefficients':coeff.tolist(),'nearest_float_words':coeff.astype(np.float32).view(np.uint32).tolist(),'nearest_float_values':nearest.tolist(),'fit_minus_nearest_float_in_ULPs':((coeff-nearest)/ulp).tolist(),
   'linearized_covariance_5x5':cov.tolist(),'linearized_correlation_5x5':correlation.tolist(),'linearized_one_sigma_float_ULPs':(std/ulp).tolist(),
   'observed_six_fit_covariance_5x5':empirical_cov.tolist(),'observed_six_fit_standard_deviation_float_ULPs':(empirical_std/ulp).tolist(),
   'observed_fit_min_minus_training_float_ULPs':((np.min(estimates,axis=0)-coeff)/ulp).tolist(),'observed_fit_max_minus_training_float_ULPs':((np.max(estimates,axis=0)-coeff)/ulp).tolist(),
   'rounded_float_words_spanned_by_observed_fit_range':[abs(word(hi)-word(lo))+1 for lo,hi in zip(np.min(estimates,axis=0),np.max(estimates,axis=0))],
   'DC_denominator_training':float(1+coeff[3]+coeff[4]),'DC_denominator_linearized_sigma':denom_sigma,'observed_DC_denominator_range':[float(np.min(1+estimates[:,3]+estimates[:,4])),float(np.max(1+estimates[:,3]+estimates[:,4]))],
   'six_fits':fits,'arithmetic_models':models,'unique_float_words_identified':False})
 dump(HERE/'COEFFICIENT-UNCERTAINTY.json',{'scope':'Diagnostic effective LTI coefficients, not original targets, exact float-word recovery, confidence guarantees, quantized production coefficients or a lookup. Linearized covariance assumes residual noise; six-fit variability is correlated time/channel evidence, not independent trials.',
  'models_frozen_before_native_comparison':True,'no_new_reference_audio':True,'rows':rows,'files_sha256':{str(p):sha(p) for p in [Path(__file__),HERE/'existing_transfer.py',HERE/'EXISTING-TRANSFER.json',HERE/'arithmetic-comparison/FROZEN-BEFORE.json',HERE/'arithmetic-comparison/RESULTS.json']}})
 for row in rows:print({'color':row['color'],'nearest_word_offsets_ULPs':row['fit_minus_nearest_float_in_ULPs'],'linearized_sigma_ULPs':row['linearized_one_sigma_float_ULPs'],'observed_sigma_ULPs':row['observed_six_fit_standard_deviation_float_ULPs'],'words_spanned':row['rounded_float_words_spanned_by_observed_fit_range'],'models':[{k:m[k] for k in ['model','denominator_natural_frequency_hz','denominator_Q','DC_gain_db','13tone_math_prediction_vs_reference_fit_data']} for m in row['arithmetic_models']]})
if __name__=='__main__':main()
