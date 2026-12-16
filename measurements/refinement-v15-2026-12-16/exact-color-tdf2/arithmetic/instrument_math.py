"""Exact scalar-rounding mathematics, not a DSP/reference model."""
from fractions import Fraction as Q
from functools import lru_cache
import struct

def bits(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def value(u):return struct.unpack('<f',struct.pack('<I',u))[0]
def power2(e):return Q(1<<e) if e>=0 else Q(1,1<<(-e))
@lru_cache(maxsize=None)
def exact(u):
    sign=-1 if u>>31 else 1;e=(u>>23)&255;m=u&0x7fffff
    assert e!=255
    return sign*(Q(m)*power2(-149) if e==0 else Q((1<<23)+m)*power2(e-150))
def round_integer(x):
    q,r=divmod(x.numerator,x.denominator)
    return q+(2*r>x.denominator or (2*r==x.denominator and q&1))
def rn(x,negative_zero=False):
    x=Q(x)
    if x==0:return 0x80000000 if negative_zero else 0
    sign=0x80000000 if x<0 else 0;x=abs(x)
    e=x.numerator.bit_length()-x.denominator.bit_length()
    if x<power2(e):e-=1
    if e < -126:
        m=round_integer(x/power2(-149));return sign|m
    m=round_integer(x/power2(e-23))
    if m==(1<<24):m>>=1;e+=1
    if e>127:return sign|0x7f800000
    return sign|((e+127)<<23)|(m-(1<<23))
def B(x):return rn(Q(x))
def mul(a,b):return rn(exact(a)*exact(b),bool((a^b)>>31))
def add(a,b):
    return rn(exact(a)+exact(b),a==b==0x80000000)
def sub(a,b):return add(a,b^0x80000000)
def div(a,b):return rn(exact(a)/exact(b),bool((a^b)>>31))
def fma(a,b,c):
    product=exact(a)*exact(b);s=product+exact(c)
    negzero=product==0 and exact(c)==0 and bool((a^b)>>31) and bool(c>>31)
    return rn(s,negzero)
def rank(u):return (~u)&0xffffffff if u>>31 else u^0x80000000
def unrank(r):return (~r)&0xffffffff if r<0x80000000 else r^0x80000000
def normal(u):return 0<((u>>23)&255)<255
def cell(u,ftz=False):
    e=(u>>23)&255;m=u&0x7fffff;assert e!=255
    if e==0:
        if m and ftz:return None
        if not m:
            bound=power2(-126)-power2(-150) if ftz else power2(-150)
            # One-sided real cells; exact0 additionally retains its separate sign bit.
            return (-bound,Q(0),not ftz,True) if u>>31 else (Q(0),bound,True,not ftz)
    r=rank(u);x=exact(u)
    assert 0x00800000<r<0xff7fffff
    return ((exact(unrank(r-1))+x)/2,(x+exact(unrank(r+1)))/2,not(u&1),not(u&1))
def scale_cell(c,n):return None if c is None else(c[0]*n,c[1]*n,c[2],c[3])
def intersect(a,b):
    if a is None or b is None:return None
    lo=max(a[0],b[0]);hi=min(a[1],b[1])
    lc=(a[2] if lo==a[0] else True) and (b[2] if lo==b[0] else True)
    hc=(a[3] if hi==a[1] else True) and (b[3] if hi==b[1] else True)
    return (lo,hi,lc,hc) if lo<hi or (lo==hi and lc and hc) else None
def contains(c,x):
    return c is not None and (x>c[0] or(x==c[0] and c[2])) and(x<c[1] or(x==c[1] and c[3]))
def show_cell(c):
    if c is None:return None
    return {'low_exact':str(c[0]),'high_exact':str(c[1]),'low_closed':c[2],'high_closed':c[3],
      'low_float64':float(c[0]),'high_float64':float(c[1])}
def float_candidates(c):
    if c is None:return []
    def first(predicate):
        lo,hi=0x00800000,0xff800000
        while lo<hi:
            mid=(lo+hi)//2
            if predicate(exact(unrank(mid))):hi=mid
            else:lo=mid+1
        return lo
    low=first(lambda x:x>c[0] or(x==c[0] and c[2]))
    high=first(lambda x:x>c[1] or(x==c[1] and not c[3]))
    # Exact inverse of these two fixed power2 maps has a small set, not a fitted neighborhood.
    assert high-low<=16
    return [unrank(r) for r in range(low,high)]
@lru_cache(maxsize=None)
def compatibility(q,e):
    assert ((q>>23)&255)!=255 and ((e>>23)&255)!=255
    assert abs(exact(q))<=1 and abs(exact(e))<=1 # Declared instrument domain, away from overflow.
    cq=scale_cell(cell(q),4);ce=scale_cell(cell(e),8);common=intersect(cq,ce)
    sign_ok=not ((q&0x7fffffff)==(e&0x7fffffff)==0 and (q>>31)!=(e>>31))
    candidates=[u for u in float_candidates(common) if mul(u,0x3e800000)==q and mul(u,0x3e000000)==e]
    ftz_common=intersect(scale_cell(cell(q,True),4),scale_cell(cell(e,True),8))
    return {'common_real_cell':show_cell(common),'real_RN_compatible':common is not None and sign_ok,
      'common_Float_words_gradual':candidates,'Float_family_compatible':bool(candidates),
      'normal_unique_lift':normal(q) and normal(e) and len(candidates)==1,
      'zero_subnormal_or_FTZ_ambiguity':not(normal(q) and normal(e)),
      'FTZ_output_real_cell_alternative':show_cell(ftz_common),
      'normal_pair_Float_word_compatible':bool(candidates) if normal(q) and normal(e) else None,
      'zero_cell_sign_policy':'One-sided bounds; exactzero numeric value requires the separatelyretainedzero sign word.',
      'FTZ_DAZ_policy':'FTZ numericzero cells are a declared alternative; outputFTZ covers DAZinput ambiguity forpositivegains<1. No uniqueFloat wordclaim forzero/subnormaloutputs.',
      'does_not_establish_preGain_Float_or_linearity':True}

def public_exp2(p):
    offset=B(1) if exact(p)<0 else B(0)
    clipped=B(-126) if exact(p)<-126 else p
    z=add(sub(clipped,B(int(exact(clipped)))),offset)
    base=add(clipped,B('121.2740575'))
    curved=fma(z,B('-1.49012907'),base)
    val=add(curved,div(B('27.7280233'),sub(B('4.84252568'),z)))
    return int(exact(mul(val,B(8388608))))
def public_log2(x):
    mantissa=(x&0x007fffff)|0x3f000000
    y=mul(B(x),B('0.00000011920928955078125'))
    return add(fma(mantissa,B('-1.498030302'),sub(y,B('124.22551499'))),
      div(B('-1.72587999'),add(mantissa,B('.3520887068'))))
def public_pow(x,exponent):return public_exp2(mul(exponent,public_log2(x)))
def public_color25_frequency():return fma(B(6680),public_pow(B('.25'),B('3.219')),B(40))

def float_dfi(inputs,coefficients):
    b0,b1,b2,a1,a2=coefficients;x1=x2=y1=y2=0;out=[]
    for x in inputs:
        y=mul(b0,x);y=fma(b1,x1,y);y=fma(b2,x2,y)
        y=fma(a1^0x80000000,y1,y);y=fma(a2^0x80000000,y2,y)
        out.append(y);x2,x1,y2,y1=x1,x,y1,y
    return out
