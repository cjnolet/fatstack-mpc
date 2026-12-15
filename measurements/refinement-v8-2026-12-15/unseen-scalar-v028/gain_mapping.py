import ctypes
import numpy as np
lib=ctypes.CDLL('/usr/lib/libSystem.B.dylib')
lib.fmaf.argtypes=[ctypes.c_float]*3
lib.fmaf.restype=ctypes.c_float
def fma(a,b,c):return float(lib.fmaf(a,b,c))

def bits(x):return int(np.float32(x).view(np.uint32))

def word(x):return np.asarray(x,np.uint32).view(np.float32).item()

def gain_pair(g):
 ref={};matches=[]
 for d in range(-16,17):
  n=word(bits(.5+g/72)+d);v=fma(72,n,-36);ref.setdefault(bits(v),[]).append((d,n,v))
 for d in range(-16,17):
  n=word(bits(.5+g/48)+d);plain=fma(48,n,-24);roundtrip=np.float32(np.float32(np.float32(plain)+np.float32(24))/np.float32(48)).item();v=fma(48,roundtrip,-24)
  for dr,nr,vr in ref.get(bits(v),[]):matches.append((abs(vr-g),abs(d)+abs(dr),d,dr,n,nr,v,plain,roundtrip))
 if not matches:raise ValueError('No fixed16ULPformula-match for requestedGain '+str(g))
 _,_,d,dr,n,nr,v,plain,roundtrip=min(matches)
 return {'nominal_db':g,'matched_under_stated_linear_float_mapping_formula':v,'matched_plain_bits':bits(v),'reference_normalized':nr,'reference_normalized_bits':bits(nr),'reference_offset_ulp':dr,
  'fatstack_normalized':n,'fatstack_normalized_bits':bits(n),'fatstack_offset_ulp':d,'fatstack_JUCE_plain':plain,'fatstack_SDK_roundtrip_normalized':roundtrip,'fatstack_SDK_roundtrip_normalized_bits':bits(roundtrip),
  'scope':'Deterministic parameter-only matching under statedfloatlinearformulas, not observedinternalreferenceplain. No audiofitting.'}
