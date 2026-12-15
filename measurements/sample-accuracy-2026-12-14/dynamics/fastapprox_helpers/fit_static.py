import ctypes,json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
P=Path(__file__).resolve().parent
libs={name:ctypes.CDLL(str(P/f'libfastapprox_{name}.dylib')) for name in ('strict','contract','fast')}
for lib in libs.values():
 for name,n in [('fa_db_exp2',1),('fa_db_exp',1),('fa_db_pow',1),('fa_pow',2),('fa_exp2',1),('fa_log2',1),('fa_exp',1),('fa_log',1)]:
  f=getattr(lib,name);f.argtypes=[ctypes.c_float]*n;f.restype=ctypes.c_float
rows=json.loads((P.parent/'static-gain.json').read_text())['rows'];report=[]
for fat in (25,50,75,100):
 data=[r for r in rows if r['fatness']==fat];x=np.array([r['linear_detector_level'] for r in data]);y=np.array([r['measured_total_gain'] for r in data]);g=libs['fast'].fa_db_exp2(1+39*fat/100)/libs['fast'].fa_db_exp2(1.)
 for flags,lib in libs.items():
  for domain in ('libm','pow_negative','pow_reciprocal','exp2','exp'):
   def predict(p):
    z=x*p[0]
    if domain=='libm':return g*np.maximum(z,1)**(-.9)
    if domain=='pow_negative':return g*np.array([1. if v<=1 else lib.fa_pow(v,-.9) for v in z])
    if domain=='pow_reciprocal':return g*np.array([1. if v<=1 else lib.fa_pow(1/v,.9) for v in z])
    if domain=='exp2':return g*np.array([1. if v<=1 else lib.fa_exp2(-.9*lib.fa_log2(v)) for v in z])
    if domain=='exp':return g*np.array([1. if v<=1 else lib.fa_exp(-.9*lib.fa_log(v)) for v in z])
   p0=[10**(34*fat/100/20)]
   # Float32 functions are piecewise constant, requiring a sufficiently broad derivative probe.
   fit=least_squares(lambda p:np.log(predict(p)/y),p0,diff_step=1e-3,ftol=1e-13,xtol=1e-13,gtol=1e-13,max_nfev=100)
   err=predict(fit.x)/y-1
   report.append({'fatness':fat,'flags':flags,'domain':domain,'scale':float(fit.x[0]),'max_relative_error':float(max(abs(err))),'rms_relative_error':float(np.sqrt(np.mean(err*err)))})
report.sort(key=lambda r:(r['fatness'],r['rms_relative_error']))
(P.parent/'static-fastapprox-fit.json').write_text(json.dumps(report,indent=2)+'\n')
for fat in (25,50,75,100):
 for r in [r for r in report if r['fatness']==fat][:8]:print(r)
