import sys,ctypes,tempfile,subprocess,json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'tools'))
from research_sample_gain import metrics
OUT=Path(__file__).resolve().parent;SUITE=ROOT/'measurements/sample-accuracy-2026-12-14/automation/suite';BASE=ROOT/'measurements/sample-accuracy-2026-12-14/gain'
CPP=r'''
#include "FastApproxMath.h"
#include <algorithm>
#include <cmath>
#include <cstddef>
float smooth(float state,float target,float decay){float next=std::fma(decay,state-target,target);return next==state?target:next;}
double follower(double state,double input){return state+(input>state?0.0083942916245719722:0.00068897008528276469)*(input-state);}
extern "C" void predict(size_t n,const double *linear,const double *fat,const double *gain,double *out,double rate,int mode){
 float decay=rate==44100?.99773406982421875f:.99896240234375f;
 float makeup=1,threshold=1,fgain=0;double envelope=0,el=0,er=0;
 constexpr double C=.9885520935058594,T=.95*C,S=.05*C;const double g1=fatstackMath::decibels(1.f);
 for(size_t i=0;i<n;i++){
  float f=float(fat[i]),g=float(gain[i]);makeup=smooth(makeup,1.f+39.f*f,decay);fgain=smooth(fgain,g,decay);
  threshold=smooth(threshold,float(0.99997151486596769*std::pow(10.,-34.*double(f)/20.)),decay);
  double inGain=fatstackMath::decibels(fgain),l=std::abs(linear[2*i]*inGain),r=std::abs(linear[2*i+1]*inGain);
  if(mode==0)envelope=follower(envelope,std::max(l,r));
  if(mode==1){el=follower(el,l);er=follower(er,r);envelope=std::max(el,er);}
  if(mode==2){el=follower(el,l);er=follower(er,r);envelope=.5*(el+er);}
  if(mode==3)envelope=follower(envelope,.5*(l+r));
  if(mode==4)envelope=follower(envelope,std::sqrt(.5*(l*l+r*r)));
  double ratio=envelope/threshold,red=ratio<=1?1:fatstackMath::pow(float(ratio),-.9f);
  double makeupGain=double(fatstackMath::decibels(makeup))/g1;
  for(size_t ch=0;ch<2;ch++){
   double v=linear[2*i+ch]*inGain*makeupGain*red,a=std::abs(v);
   if(a>T)v=std::copysign(T+S*std::tanh((a-T)/S),v);
   out[2*i+ch]=v;
  }
 }
}
'''
rows=[]
with tempfile.TemporaryDirectory(prefix='stereolink-') as td:
 td=Path(td);source=td/'link.cpp';source.write_text(CPP);libpath=td/'liblink.dylib';header=ROOT/'plugins/Fatstack/src'
 subprocess.run(['clang++','-std=c++17','-O3','-ffp-contract=off','-fno-fast-math','-shared','-dynamiclib','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(header),str(source),'-o',str(libpath)],check=True)
 lib=ctypes.CDLL(str(libpath));array=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');api=lib.predict;api.argtypes=[ctypes.c_size_t,array,array,array,array,ctypes.c_double,ctypes.c_int]
 for rate in [44100,96000]:
  case=next(c for c in json.loads((SUITE/f'plan-reference-{rate}.json').read_text())['cases'] if c['name']=='gain')
  for name in ['noise.wav','stereo_tones.wav','quiet_noise.wav']:
   baseline=wavfile.read(BASE/f'baseline-{rate}/F0_C50_G0'/name)[1].astype(float);target=wavfile.read(SUITE/f'reference-{rate}/gain'/name)[1].astype(float)
   C=.9885520935058594;T=.9*C;S=.1*C;a=abs(baseline);linear=np.where(a>T,np.sign(baseline)*(T+S*np.arctanh(np.clip((a-T)/S,0,1-1e-7))),baseline);linear=np.ascontiguousarray(linear)
   fat=np.full(len(linear),.5);gain=np.zeros(len(linear))
   for e in case['events']:gain[e['frame']:]=72*(e['parameters']['2']-.5)
   for mode in range(5):
    out=np.empty_like(linear);api(len(linear),linear,fat,gain,out,float(rate),mode)
    for i,e in enumerate(case['events']):
     sl=slice(e['frame'],e['frame']+int(.2*rate));rows.append({'rate':rate,'probe':name,'mode':mode,'event':i,**metrics(out[sl],target[sl])})
(OUT/'calibrated-envelope-gain-validation.json').write_text(json.dumps(rows,indent=2)+'\n')
for mode in range(5):
 for name in ['noise.wav','stereo_tones.wav']:
  rr=[r for r in rows if r['mode']==mode and r['probe']==name];print(mode,name,'max',max(r['max_abs_error'] for r in rr),'meanRMS',np.mean([r['rmse'] for r in rr]))
