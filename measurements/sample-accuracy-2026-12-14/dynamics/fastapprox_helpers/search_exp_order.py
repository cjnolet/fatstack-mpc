import ctypes,itertools,json,struct
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;OUT=P.parent
F=np.float32
libc=ctypes.CDLL(None);fma=libc.fmaf;fma.argtypes=[ctypes.c_float]*3;fma.restype=ctypes.c_float
lib=ctypes.CDLL(str(P/'libportable.dylib'));exp2=lib.portable_exp2;exp2.argtypes=[ctypes.c_float];exp2.restype=ctypes.c_float
bits=lambda x:struct.unpack('I',struct.pack('f',x))[0]
frombits=lambda x:struct.unpack('f',struct.pack('I',x))[0]
obs=[0x3f7f6b80,0x3f7f77c0,0x3f7fbc00]
pvals=[F(F(-1)/F(F(F(.001)*F(10))*F(r)))*F(1.442695040) for r in (44100,48000,96000)]
def terms(p):
 clipp=F(max(-126,float(p)));z=F(F(clipp-F(int(clipp)))+F(1 if p<0 else 0));return [clipp,F(121.2740575),F(F(27.7280233)/F(F(4.84252568)-z)),F(-F(1.49012907)*z)],z

def add(a,b):return F(F(a)+F(b))
def combos(t):
 a,b,c,d=t
 return [add(add(add(a,b),c),d),add(add(a,add(b,c)),d),add(a,add(add(b,c),d)),add(a,add(b,add(c,d))),add(add(a,b),add(c,d))]
rows=[]
for perm in itertools.permutations(range(4)):
 for tree in range(5):
  vals=[]
  for p in pvals:
   ts,z=terms(p);v=combos([ts[k] for k in perm])[tree];vals.append(int(F(v*F(8388608))))
  rows.append({'kind':'sums','perm':perm,'tree':tree,'bits':vals,'ulp_errors':[a-b for a,b in zip(vals,obs)]})
for k in range(3):
 other=[j for j in range(3) if j!=k]
 for perm in itertools.permutations(range(3)):
  for tree in range(2):
   vals=[]
   for p in pvals:
    ts,z=terms(p);v=F(fma(-F(1.49012907),z,ts[k]));vs=[v,ts[other[0]],ts[other[1]]];a,b,c=[vs[j] for j in perm];v=add(add(a,b),c) if tree==0 else add(a,add(b,c));vals.append(int(F(v*F(8388608))))
   rows.append({'kind':'fma','paired':k,'perm':perm,'tree':tree,'bits':vals,'ulp_errors':[a-b for a,b in zip(vals,obs)]})
rows.sort(key=lambda r:sum(abs(v) for v in r['ulp_errors']))
report={'p':list(map(float,pvals)),'observed':obs,'rows':rows};(OUT/'exp-order-candidates.json').write_text(json.dumps(report,indent=2)+'\n')
for r in rows[:20]:print(r)
