"""Independent rational binary32 cells/preimages; no DSP or experiment output.

Public decibels arithmetic below follows the licensed fastapprox expression;
see THIRD_PARTY_NOTICES.txt and pinned canonical FastApproxMath.h.
"""
from fractions import Fraction
from functools import lru_cache
import struct
F=Fraction
def word(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def value(u):return struct.unpack('<f',struct.pack('<I',u))[0]
def two(k):return F(1<<k) if k>=0 else F(1,1<<(-k))
@lru_cache(maxsize=None)
def rational(u):
 sign=-1 if u&0x80000000 else 1;exp=(u>>23)&255;mant=u&0x7fffff
 assert exp!=255
 return sign*(F(mant)*two(-149) if exp==0 else F(0x800000+mant)*two(exp-150))
def nearest_integer(x):
 q,r=divmod(x.numerator,x.denominator)
 if 2*r>x.denominator or (2*r==x.denominator and q%2):q+=1
 return q
def round_word(x,negative_zero=False):
 x=F(x)
 if not x:return 0x80000000 if negative_zero else 0
 sign=0x80000000 if x<0 else 0;x=abs(x)
 exponent=x.numerator.bit_length()-x.denominator.bit_length()
 if x<two(exponent):exponent-=1
 if exponent< -126:return sign|nearest_integer(x/two(-149))
 significand=nearest_integer(x/two(exponent-23))
 if significand==0x1000000:significand>>=1;exponent+=1
 if exponent>127:return sign|0x7f800000
 return sign|((exponent+127)<<23)|(significand-0x800000)
def rank(u):return (~u)&0xffffffff if u&0x80000000 else u^0x80000000
def from_rank(r):return (~r)&0xffffffff if r<0x80000000 else r^0x80000000
def normal(u):return 0<((u>>23)&255)<255
def cell(u,ftz=False):
 exponent=(u>>23)&255;mant=u&0x7fffff;assert exponent!=255
 if exponent==0:
  if mant and ftz:return None
  if not mant:
   limit=two(-126)-two(-150) if ftz else two(-150)
   return (-limit,F(0),not ftz,True) if u&0x80000000 else (F(0),limit,True,not ftz)
 position=rank(u);x=rational(u)
 return ((rational(from_rank(position-1))+x)/2,(x+rational(from_rank(position+1)))/2,not(u&1),not(u&1))
def scale(c,x):return None if c is None else(c[0]*x,c[1]*x,c[2],c[3])
def shift(c,x):return None if c is None else(c[0]+x,c[1]+x,c[2],c[3])
def negate(c):return None if c is None else(-c[1],-c[0],c[3],c[2])
def intersect(a,b):
 if a is None or b is None:return None
 low=max(a[0],b[0]);high=min(a[1],b[1])
 closed_low=(a[2] if low==a[0] else True) and (b[2] if low==b[0] else True)
 closed_high=(a[3] if high==a[1] else True) and (b[3] if high==b[1] else True)
 return (low,high,closed_low,closed_high) if low<high or (low==high and closed_low and closed_high) else None
def contains(c,x):return c is not None and (x>c[0] or (x==c[0] and c[2])) and (x<c[1] or (x==c[1] and c[3]))
def show(c):return None if c is None else {'low_exact':str(c[0]),'high_exact':str(c[1]),'low_closed':c[2],'high_closed':c[3]}
def candidates(c):
 if c is None:return []
 if c[0]>0 or c[1]<0:
  # Normal output pairs have a unique lifted Float; the caller handles them.
  pass
 def first(strict,x):
  lo,hi=0x00800000,0xff800000
  while lo<hi:
   mid=(lo+hi)//2;y=rational(from_rank(mid))
   if y>x or (not strict and y==x):hi=mid
   else:lo=mid+1
  return lo
 start=first(not c[2],c[0]);end=first(c[3],c[1]);assert 0<=end-start<=16
 return [from_rank(i) for i in range(start,end)]
def multiply_scalar(u,divisor):return round_word(rational(u)/divisor,bool(u&0x80000000))
@lru_cache(maxsize=None)
def pair(q,e):
 assert abs(rational(q))<=1 and abs(rational(e))<=1
 c=intersect(scale(cell(q),4),scale(cell(e),8))
 sign_ok=not((q&0x7fffffff)==(e&0x7fffffff)==0 and (q>>31)!=(e>>31))
 if normal(q) and normal(e):
  qlift=round_word(rational(q)*4);elift=round_word(rational(e)*8)
  inputs=[qlift] if qlift==elift and contains(c,rational(qlift)) else []
 else:inputs=candidates(c)
 inputs=[u for u in inputs if multiply_scalar(u,4)==q and multiply_scalar(u,8)==e]
 return {'real_compatible':c is not None and sign_ok,'common_real_cell':show(c),'Float_words':inputs,
  'Float_family_compatible':bool(inputs),'zero_subnormal_ambiguous':not(normal(q) and normal(e)),
  'FTZ_real_cell_alternative':show(intersect(scale(cell(q,True),4),scale(cell(e,True),8)))}
def c0_bias_cell(raw_word,output_word,sign):
 c=shift(cell(output_word),-rational(raw_word))
 return c if sign>0 else negate(c)
def old_A_cell():return (F(19342813)*two(-84),F(19342815)*two(-84),False,False)
def public_exp2(p):
 b=lambda x:round_word(F(x))
 add=lambda a,c:round_word(rational(a)+rational(c))
 sub=lambda a,c:round_word(rational(a)-rational(c))
 div=lambda a,c:round_word(rational(a)/rational(c))
 mul=lambda a,c:round_word(rational(a)*rational(c))
 offset=b(1) if rational(p)<0 else b(0);clipped=b(-126) if rational(p)<-126 else p
 z=add(sub(clipped,b(int(rational(clipped)))),offset);base=add(clipped,b('121.2740575'))
 curved=round_word(rational(z)*rational(b('-1.49012907'))+rational(base))
 result=add(curved,div(b('27.7280233'),sub(b('4.84252568'),z)))
 return int(rational(mul(result,b(8388608))))
def gain_mapping(normalized_word):
 plain=round_word(72*rational(normalized_word)-36)
 exponent=round_word(rational(plain)*rational(round_word(F('.16609640474436812'))))
 return plain,public_exp2(exponent)
def self_check():
 assert round_word(F(1)+two(-24))==0x3f800000
 assert round_word(F(1)+3*two(-24))==0x3f800002
 assert cell(0)==(F(0),two(-150),True,True)
 assert cell(0x80000000)==(-two(-150),F(0),True,True)
 assert not pair(0,0x80000000)['real_compatible']
 for sign in [0,0x80000000]:
  for i in range(17):
   x=sign|i;q=multiply_scalar(x,4);e=multiply_scalar(x,8)
   assert pair(q,e)['real_compatible'] and x in pair(q,e)['Float_words']
 for q in [0x3e800000,0xbe800000,0x219392ef,0xa19392ef]:
  z=round_word(rational(q)*4);e=multiply_scalar(z,8)
  assert pair(q,e)['Float_family_compatible'] and z in pair(q,e)['Float_words']
 assert gain_mapping(1051352957)==(3242240295,0x3e800000)
 assert gain_mapping(1048518316)==(3247472319,0x3e000000)
 assert old_A_cell()==cell(0x219392ef)
 return {'RNE_ties_signedzeros_subnormals_and_power2_cells':True,'known_public_quarter_eighth_bins':True,
  'old_A_quantization_cell_exact':True,'no_DSP_or_reference_output':True}
