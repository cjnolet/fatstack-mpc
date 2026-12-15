import sys,ctypes,tempfile,subprocess,json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'tools'))
import research_sample_gain as gain
from research_sample_startup import measured_linear
CPP=gain.CPP+r'''
extern "C" void curve(size_t n,const double *target,double *out,double rate,int conversion){
 float state=0,decay=rate==44100?.99773406982421875f:.99896240234375f;
 for(size_t i=0;i<n;i++){
  state=smooth(state,float(target[i]),decay);
  out[i]=conversion?fatstackMath::decibels(state):std::pow(10.,double(state)/20.);
 }
}
'''
rows=[]
with tempfile.TemporaryDirectory(prefix='gain-placement-') as td:
 td=Path(td);source=td/'gain.cpp';source.write_text(CPP);library=td/'libgain.dylib';header=ROOT/'plugins/Fatstack/src'
 subprocess.run(['clang++','-std=c++17','-O2','-ffp-contract=off','-fno-fast-math','-shared','-dynamiclib','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(header),str(source),'-o',str(library)],check=True)
 lib=ctypes.CDLL(str(library));array=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');predict=lib.predict;predict.argtypes=[ctypes.c_size_t,array,array,array,array,ctypes.c_double,ctypes.c_int];curve=lib.curve;curve.argtypes=[ctypes.c_size_t,array,array,ctypes.c_double,ctypes.c_int]
 for rate in [44100,96000]:
  case=next(c for c in json.loads((gain.SUITE/f'plan-reference-{rate}.json').read_text())['cases'] if c['name']=='gain')
  for name in ['quiet_noise.wav','noise.wav','stereo_tones.wav']:
   baseline=wavfile.read(gain.OUT/f'baseline-{rate}/F0_C50_G0'/name)[1].astype(float);target=wavfile.read(gain.SUITE/f'reference-{rate}/gain'/name)[1].astype(float);raw=wavfile.read(gain.SUITE/f'input-{rate}'/name)[1].astype(float);fat=np.full(len(raw),.5);g=np.zeros(len(raw));zero=np.zeros(len(raw));amp=np.empty(len(raw))
   for e in case['events']:g[e['frame']:]=72*(e['parameters']['2']-.5)
   for conversion in [0,1]:
    curve(len(raw),g,amp,float(rate),conversion)
    for placement in ['post_filter','pre_filter']:
     if placement=='post_filter':linear=baseline*amp[:,None]
     else:linear=baseline+measured_linear(raw*(amp[:,None]-1),rate,.5)
     linear=np.ascontiguousarray(linear);out=np.empty_like(linear);predict(len(raw),linear,fat,zero,out,float(rate),0)
     for i,e in enumerate(case['events']):
      sl=slice(e['frame'],e['frame']+int(.2*rate));rows.append({'rate':rate,'probe':name,'event':i,'conversion':'fast_db' if conversion else 'std_db','placement':placement,**gain.metrics(out[sl],target[sl])})
(gain.OUT/'placement-validation.json').write_text(json.dumps(rows,indent=2)+'\n')
for placement in ['post_filter','pre_filter']:
 for conversion in ['std_db','fast_db']:
  for name in ['quiet_noise.wav','noise.wav','stereo_tones.wav']:
   rr=[r for r in rows if r['placement']==placement and r['conversion']==conversion and r['probe']==name];print(placement,conversion,name,'max',max(r['max_abs_error'] for r in rr),'meanRMS',np.mean([r['rmse'] for r in rr]))
