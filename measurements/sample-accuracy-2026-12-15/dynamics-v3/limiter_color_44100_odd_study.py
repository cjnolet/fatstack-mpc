import sys,ctypes,tempfile,subprocess,json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'tools'));from research_sample_gain import metrics
OUT=Path(__file__).resolve().parent;rate=44100;folder=OUT/'color-key-input-44100';folder.mkdir(exist_ok=True);cases=[]
for name in ['noise','stereo_tones']:
 p=folder/f'{name}.wav'
 if not p.exists():
  raw=wavfile.read(ROOT/f'measurements/sample-accuracy-2026-12-14/automation/suite/input-44100/{name}.wav')[1].copy();t=np.arange(len(raw))/rate;raw[:,1]=.0002*np.sin(2*np.pi*2333*t+.7);wavfile.write(p,rate,raw)
for color in [.25,.75,1.]:
 for f in [0,.5]:cases.append({'name':f'C{int(color*100)}_F{int(f*100)}','parameters':{'0':f,'1':color,'2':.5}})
for f in [0,.5]:cases.append({'name':f'dynamic_F{int(f*100)}','parameters':{'0':f,'1':0.,'2':.5},'events':[{'frame':33091,'parameters':{'1':1.}},{'frame':66189,'parameters':{'1':.25}},{'frame':99221,'parameters':{'1':.75}}]})
plan=OUT/'limiter-color-plan-44100-odd.json';plan.write_text(json.dumps({'cases':cases},indent=2)+'\n');dest=OUT/'limiter-color-reference-44100-odd'
if not dest.exists():subprocess.run([str(ROOT/'build-mac/FatstackRender_artefacts/Release/FatstackRender'),'--plugin','/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3','--input',str(folder),'--output',str(dest),'--plan',str(plan),'--sample-rate',str(rate)],check=True)
C=.9885520935058594

def limiter(x,span):
 a=abs(x);knee=C-span;denom=np.maximum(span,1e-30)
 return np.where(a>knee,np.sign(x)*(knee+span*np.tanh((a-knee)/denom)),x)

def derive(base,target,start=0,end=None):
 end=len(base) if end is None else end;base=base[start:end];target=target[start:end];mask=abs(base[:,1])>.00005
 x=base[:,0]*target[:,1]/np.where(abs(base[:,1])>1e-30,base[:,1],1);return x,target[:,0],mask

rows=[]
for color in [.25,.75,1.]:
 for name in ['noise','stereo_tones']:
  base=wavfile.read(dest/f'C{int(color*100)}_F0/{name}.wav')[1].astype(float);target=wavfile.read(dest/f'C{int(color*100)}_F50/{name}.wav')[1].astype(float);x,y,mask=derive(base,target,int(.4*rate));z=limiter(x,.1*C*(1-color));rows.append({'kind':'static','color':color,'probe':name,'span':.1*C*(1-color),**metrics(z[mask],y[mask])})
cpp=r'''
#include <cmath>
#include <cstddef>
float smooth(float s,float t,float d){float n=std::fma(d,s-t,t);return n==s?t:n;}
extern "C" void spans(size_t n,const double *target,double *out){
 constexpr float C=.9885520935058594f,decay=.99773406982421875f;float c=0,g=0,s=.1f*C,sn=.1f,k=.9f*C,kn=.9f;double cd=0;double a=1-std::exp(-1/(.01*44100));
 for(size_t i=0;i<n;i++){
  float t=float(target[i]);c=smooth(c,t,decay);g=smooth(g,8.f*t,decay);s=smooth(s,.1f*C*(1.f-t),decay);sn=smooth(sn,.1f*(1.f-t),decay);k=smooth(k,(.9f+.1f*t)*C,decay);kn=smooth(kn,.9f+.1f*t,decay);cd+=a*(double(t)-cd);
  out[i*8]=.1*double(C)*(1-double(t));out[i*8+1]=.1*double(C)*(1-double(c));out[i*8+2]=.1*double(C)*(1-double(g)/8.);out[i*8+3]=s;out[i*8+4]=double(sn)*C;out[i*8+5]=.1*double(C)*(1-cd);out[i*8+6]=double(C)-k;out[i*8+7]=double(C)*(1-double(kn));
 }
}
'''
with tempfile.TemporaryDirectory(prefix='limitercolor-') as td:
 td=Path(td);src=td/'span.cpp';src.write_text(cpp);lib=td/'libspan.dylib';subprocess.run(['clang++','-std=c++17','-O3','-ffp-contract=off','-fno-fast-math','-shared','-dynamiclib','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',str(src),'-o',str(lib)],check=True);api=ctypes.CDLL(str(lib)).spans;array=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');api.argtypes=[ctypes.c_size_t,array,array]
 for name in ['noise','stereo_tones']:
  base=wavfile.read(dest/f'dynamic_F0/{name}.wav')[1].astype(float);target=wavfile.read(dest/f'dynamic_F50/{name}.wav')[1].astype(float);x,y,mask=derive(base,target);raw=np.zeros(len(x));raw[33091:]=1;raw[66189:]=.25;raw[99221:]=.75;spans=np.empty((len(x),8));api(len(x),raw,spans)
  for mode,label in enumerate(['raw_color','float_normalized_color','float_color_gain_db','float_span_absolute','float_span_normalized','double_nominal10ms_color','float_absolute_knee','float_normalized_knee']):
   z=limiter(x,spans[:,mode])
   for i,event in enumerate([33091,66189,99221]):
    ix=np.arange(event,event+int(.2*rate));ix=ix[mask[ix]];rows.append({'kind':'dynamic','probe':name,'event':i,'mode':label,**metrics(z[ix],y[ix])})
report={'scope':'Pre-limiter Left reconstructed algebraically from SAME Color trajectory F0 baseline and F50 quiet Right; all compressor/filter/control gain cancel. No fitted parameters. Static25/75/100 and newdynamic0->100->25->75 validate C50-derived law.', 'rows':rows}
(OUT/'limiter-color-validation-44100-odd.json').write_text(json.dumps(report,indent=2)+'\n')
for row in rows:
 if row['kind']=='static':print(row)
for label in ['raw_color','float_normalized_color','float_color_gain_db','float_span_absolute','float_span_normalized','double_nominal10ms_color','float_absolute_knee','float_normalized_knee']:
 r=[r for r in rows if r.get('mode')==label];print(label,'max',max(r['max_abs_error'] for r in r),'meanRMS',np.mean([r['rmse'] for r in r]))
