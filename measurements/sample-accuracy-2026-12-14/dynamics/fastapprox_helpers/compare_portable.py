import ctypes,json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
P=Path(__file__).resolve().parent
fast=ctypes.CDLL(str(P/'libfastapprox_fast.dylib'))
portable=ctypes.CDLL(str(P/'libportable.dylib'))
def bind(lib,name,n=1):
 f=getattr(lib,name);f.argtypes=[ctypes.c_float]*n;f.restype=ctypes.c_float;return f
functions=[('exp2',bind(fast,'fa_exp2'),bind(portable,'portable_exp2'),np.linspace(-125,125,500001)),('log2',bind(fast,'fa_log2'),bind(portable,'portable_log2'),np.geomspace(.00001,100000,100001)),('pow',bind(fast,'fa_pow',2),bind(portable,'portable_pow',2),np.geomspace(.00001,100000,100001))]
report={'native_comparison':[]}
for name,f,g,x in functions:
 a=np.array([f(v,-.9) if name=='pow' else f(v) for v in x]);b=np.array([g(v,-.9) if name=='pow' else g(v) for v in x])
 report['native_comparison'].append({'name':name,'count':len(x),'mismatches':int(np.sum(a!=b)),'max_absolute_error':float(np.max(abs(a-b)))})
rows=json.loads((P.parent/'dense-gain.json').read_text())['rows'];db=bind(portable,'portable_db')
a=np.array([db(1+39*r['fatness'])/db(1) for r in rows]);b=np.array([r['gain'] for r in rows]);e=a/b-1
report['dense_gain']={'count':len(a),'max_relative_error':float(np.max(abs(e))),'rms_relative_error':float(np.sqrt(np.mean(e*e))),'matches_2e8':int(np.sum(abs(e)<2e-8))}
(P.parent/'portable-fastapprox-comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
