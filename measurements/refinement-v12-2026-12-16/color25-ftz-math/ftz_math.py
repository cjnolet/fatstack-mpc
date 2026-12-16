"""Exact scalar inverse intervals under explicitly named underflow models.

No DSP/plugin/native renderer is loaded. All Float sets use inclusive ordered
rank intervals, never enumeration. Optional Float32 DAZ is explicitly equivalent
for these nonamplifying power2 scalars with either output-FZ model.
"""
import sys
from pathlib import Path
from functools import lru_cache
from fractions import Fraction as Q
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'color25-instrument'))
import instrument_math as m

MODEL_IDS=('gradual','fz_after_rne','fz_before_rne')
MIN_NORMAL=m.power2(-126)
HALF_MIN_SUBNORMAL=m.power2(-150)
FINITE_FIRST=0x00800000
FINITE_STOP=0xff800000

def output_cell(word,model):
    assert model in MODEL_IDS
    exponent=(word>>23)&255;mantissa=word&0x7fffff;negative=bool(word>>31)
    assert exponent!=255 and abs(m.exact(word))<=1
    if model=='gradual':return m.cell(word)
    if exponent==0:
        if mantissa:return None
        edge=MIN_NORMAL-HALF_MIN_SUBNORMAL if model=='fz_after_rne' else MIN_NORMAL
        return (-edge,Q(0),False,True) if negative else (Q(0),edge,True,False)
    result=m.cell(word)
    if model=='fz_before_rne' and (word&0x7fffffff)==0x00800000:
        return (result[0],-MIN_NORMAL,result[2],True) if negative else (MIN_NORMAL,result[1],True,result[3])
    return result

def first_rank(predicate):
    lo,hi=FINITE_FIRST,FINITE_STOP
    while lo<hi:
        mid=(lo+hi)//2
        if predicate(m.exact(m.unrank(mid))):hi=mid
        else:lo=mid+1
    return lo

def rank_intervals(interval,zero_sign=None):
    if interval is None:return []
    lo,hi,closed_lo,closed_hi=interval
    first=first_rank(lambda x:x>lo or(x==lo and closed_lo))
    stop=first_rank(lambda x:x>hi or(x==hi and not closed_hi))
    # +/-0 are adjacent ranks but the same realnumber. Positive scalars preserve
    # an observed zero's sign; remove only the incompatible signedzero branch.
    if zero_sign==0:first=max(first,0x80000000)
    if zero_sign==1:stop=min(stop,0x80000000)
    return [[first,stop-1]] if first<stop else []

def member(word,intervals):
    rank=m.rank(word)
    return any(lo<=rank<=hi for lo,hi in intervals)

def forward_real(x,shift,model,negative_zero=False):
    assert 0<=shift<=126 and model in MODEL_IDS
    product=Q(x)*m.power2(-shift)
    negative=product<0 or(product==0 and negative_zero)
    if model=='fz_before_rne' and abs(product)<MIN_NORMAL:
        return 0x80000000 if negative else 0
    result=m.rn(product,negative)
    if model=='fz_after_rne' and ((result>>23)&255)==0:
        return result&0x80000000
    return result

def forward_float(word,shift,model,daz32=False):
    if daz32 and ((word>>23)&255)==0:word&=0x80000000
    return forward_real(m.exact(word),shift,model,bool(word>>31))

@lru_cache(maxsize=None)
def compatibility_pair(q_bits,e_bits,quarter_shift=2,eighth_shift=3):
    assert 0<=quarter_shift<=126 and 0<=eighth_shift<=126
    assert ((q_bits>>23)&255)!=255 and ((e_bits>>23)&255)!=255
    assert abs(m.exact(q_bits))<=1 and abs(m.exact(e_bits))<=1
    both_ieee_normal=m.normal(q_bits) and m.normal(e_bits)
    # Minimum-normal can be rounded UP from a tiny product, so its inverse has
    # reduced precision even though its output exponent is normal. Exact cells
    # handle that boundary; only strict interiornormal keeps the simple lift.
    normal=both_ieee_normal and min(q_bits&0x7fffffff,e_bits&0x7fffffff)>0x00800000
    strict=(m.rn(m.exact(q_bits)*m.power2(quarter_shift))==m.rn(m.exact(e_bits)*m.power2(eighth_shift))) if normal else None
    zero_signs={u>>31 for u in [q_bits,e_bits] if(u&0x7fffffff)==0}
    sign_ok=len(zero_signs)<=1
    zero_sign=next(iter(zero_signs)) if len(zero_signs)==1 else None
    models={}
    for model in MODEL_IDS:
        qcell=m.scale_cell(output_cell(q_bits,model),m.power2(quarter_shift))
        ecell=m.scale_cell(output_cell(e_bits,model),m.power2(eighth_shift))
        interval=m.intersect(qcell,ecell) if sign_ok else None
        ranks=rank_intervals(interval,zero_sign)
        count=sum(hi-lo+1 for lo,hi in ranks)
        real_ok=interval is not None;float_ok=bool(count)
        if normal and strict is False:
            # Underflow alternatives never rescue incompatible normal Float words.
            assert not real_ok and not float_ok
        models[model]={'real_compatible':real_ok,'real_interval':m.show_cell(interval),
          'float_compatible':float_ok,'float_rank_intervals':ranks,'float_word_count':count,
          'float_interval_endpoint_bits':[[m.unrank(lo),m.unrank(hi)] for lo,hi in ranks],
          'zero_sign_if_present':zero_sign,
          'daz32_options_equivalent':model!='gradual',
          'DAZ_scope':'ForFloatoperands andnormalpositive2^-k multipliers,k>=0, optionalinputDAZdoesnotchangetheseoutput-FZpreimages. ItdoesnotestablishanactualFloatnode.',
          'no_interval_member_selected':True}
    survivors=[name for name,row in models.items() if row['real_compatible'] and row['float_compatible'] and strict is not False]
    boundary=any((u&0x7fffffff)<=0x00800000 for u in [q_bits,e_bits])
    return {'both_IEEE_normal':both_ieee_normal,'strict_normal_pair':normal,'strict_normal_word_compatible':strict,
      'boundary_or_underflow_ambiguity':boundary,'models':models,'surviving_models':survivors,
      'mode_not_uniquely_identified':len(survivors)!=1,
      'requires_ONE_global_model_across_ALL_pairs_and_conditions':True,
      'no_preGain_precision_state_linearity_or_coefficient_claim':True}
