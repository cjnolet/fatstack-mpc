import sys,ctypes,tempfile,subprocess,json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'tools'));sys.path.insert(0,str(Path(__file__).resolve().parent))
# Import source only; importing the prior check would execute its measurements.
source_text=(Path(__file__).resolve().parent/'stereo_link_check.py').read_text();CPP=source_text.split("CPP=r'''")[1].split("'''",1)[0]
CPP=CPP.replace('const double *linear,const double *fat','const double *linear,const double *detector,const double *fat').replace('std::abs(linear[2*i]*inGain),r=std::abs(linear[2*i+1]*inGain)','std::abs(detector[2*i]*inGain),r=std::abs(detector[2*i+1]*inGain)')
from research_sample_gain import metrics
OUT=Path(__file__).resolve().parent;SUITE=ROOT/'measurements/sample-accuracy-2026-12-14/automation/suite';BASE=ROOT/'measurements/sample-accuracy-2026-12-14/gain'
rows=[]
def unlimit(y):
 C=.9885520935058594;T=.9*C;S=.1*C;a=abs(y);return np.ascontiguousarray(np.where(a>T,np.sign(y)*(T+S*np.arctanh(np.clip((a-T)/S,0,1-1e-7))),y))
with tempfile.TemporaryDirectory(prefix='colordetector-') as td:
 td=Path(td);source=td/'det.cpp';source.write_text(CPP);libpath=td/'libdet.dylib';header=ROOT/'plugins/Fatstack/src'
 subprocess.run(['clang++','-std=c++17','-O3','-ffp-contract=off','-fno-fast-math','-shared','-dynamiclib','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(header),str(source),'-o',str(libpath)],check=True)
 api=ctypes.CDLL(str(libpath)).predict;array=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');api.argtypes=[ctypes.c_size_t,array,array,array,array,array,ctypes.c_double,ctypes.c_int]
 for rate in [44100,96000]:
  case=next(c for c in json.loads((SUITE/f'plan-reference-{rate}.json').read_text())['cases'] if c['name']=='gain')
  for name in ['noise.wav','stereo_tones.wav']:
   baseline=unlimit(wavfile.read(BASE/f'baseline-{rate}/F0_C50_G0'/name)[1].astype(float));detector=unlimit(wavfile.read(OUT/f'suite-baseline-c0-{rate}/F0_C0_G0'/name)[1].astype(float));target=wavfile.read(SUITE/f'reference-{rate}/gain'/name)[1].astype(float);fat=np.full(len(baseline),.5);gain=np.zeros(len(baseline))
   for e in case['events']:gain[e['frame']:]=72*(e['parameters']['2']-.5)
   for label,det in [('after_color',baseline),('before_color',detector)]:
    out=np.empty_like(baseline);api(len(baseline),baseline,det,fat,gain,out,float(rate),0)
    for i,e in enumerate(case['events']):
     sl=slice(e['frame'],e['frame']+int(.2*rate));rows.append({'rate':rate,'probe':name,'detector':label,'event':i,**metrics(out[sl],target[sl])})
(OUT/'color-detector-validation.json').write_text(json.dumps(rows,indent=2)+'\n')
for label in ['after_color','before_color']:
 for name in ['noise.wav','stereo_tones.wav']:
  rr=[r for r in rows if r['detector']==label and r['probe']==name];print(label,name,'max',max(r['max_abs_error'] for r in rr),'meanRMS',np.mean([r['rmse'] for r in rr]))
