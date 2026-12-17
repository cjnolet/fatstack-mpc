"""Exact public-scalar certificates; no private Float state or coefficient claim."""
from functools import lru_cache
from fractions import Fraction
import importlib.util,math,struct
import prepare as p
MODELS=('gradual','fz_after_rne','fz_before_rne')
_legacy=None
def bits(value):return struct.unpack('<I',struct.pack('<f',value))[0]
def value(word):return struct.unpack('<f',struct.pack('<I',int(word)))[0]
def ticks(word):
    word=int(word);exponent=(word>>23)&255;fraction=word&0x7fffff
    assert exponent!=255
    n=(((1<<23)|fraction)<<exponent) if exponent else fraction<<1
    return -n if word>>31 else n
def normal_cell(word):
    word=int(word);assert 0<(word&0x7fffffff)<0x7f7fffff
    previous=word+1 if word>>31 else word-1;following=word-1 if word>>31 else word+1
    center=ticks(word);closed=not(word&1)
    return ((ticks(previous)+center)//2,(ticks(following)+center)//2,closed,closed)
def scaled_word(word,shift):
    exponent=(int(word)>>23)&255
    if not (0<exponent and exponent+shift<255):return None
    return int(word)+(shift<<23)
def intersection(a,b):
    lo=max(a[0],b[0]);hi=min(a[1],b[1])
    lc=(a[2] if lo==a[0] else True) and (b[2] if lo==b[0] else True)
    hc=(a[3] if hi==a[1] else True) and (b[3] if hi==b[1] else True)
    return (lo,hi,lc,hc) if lo<hi or (lo==hi and lc and hc) else None
def legacy():
    global _legacy
    if _legacy is None:
        path=p.V12/'color25-ftz-math/ftz_math.py'
        spec=importlib.util.spec_from_file_location('v17_unchanged_scalar_intervals',path)
        _legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(_legacy)
    return _legacy
def fraction_ticks(text):
    q=Fraction(text)*(1<<150);assert q.denominator==1
    return q.numerator

@lru_cache(maxsize=131072)
def compatible(qword,eword):
    qword=int(qword);eword=int(eword)
    if any((u&0x7fffffff)>0x3f800000 for u in (qword,eword)):
        return dict(surviving_models=[],cells={},exact_normal_power2_certificate=False,
            Float_compatibility_witness_word=None,boundary_or_underflow_ambiguity=False,
            out_of_instrument_domain=True,reason='Finite observed magnitude exceeds legacy scalar-domain1FS; no cell asserted.',
            not_a_private_coordinate_observation=True)
    strict=all(0x00800000<(u&0x7fffffff)<0x7f7fffff for u in (qword,eword))
    qw=scaled_word(qword,2);ew=scaled_word(eword,3)
    if strict and qw is not None and qw==ew:
        # Exact power-of-two scaling of normal Float operands loses no bits.
        # The common Float witness lies inside both scaled real cells under all
        # three models; no underflow operation is reachable in this certificate.
        qc=normal_cell(qword);ec=normal_cell(eword)
        cell=intersection((qc[0]*4,qc[1]*4,qc[2],qc[3]),(ec[0]*8,ec[1]*8,ec[2],ec[3]))
        assert cell is not None and cell[0]<=ticks(qw)<=cell[1]
        return dict(surviving_models=list(MODELS),cells={model:cell for model in MODELS},
            exact_normal_power2_certificate=True,Float_compatibility_witness_word=qw,
            boundary_or_underflow_ambiguity=False,not_a_private_coordinate_observation=True)
    detail=legacy().compatibility_pair(qword,eword)
    cells={}
    for model in detail['surviving_models']:
        row=detail['models'][model]['real_interval']
        cells[model]=(fraction_ticks(row['low_exact']),fraction_ticks(row['high_exact']),row['low_closed'],row['high_closed'])
    return dict(surviving_models=detail['surviving_models'],cells=cells,
        exact_normal_power2_certificate=False,Float_compatibility_witness_word=None,
        boundary_or_underflow_ambiguity=detail['boundary_or_underflow_ambiguity'],
        legacy_detail=detail,not_a_private_coordinate_observation=True)

def raw_proxy(word,shift):
    result=math.ldexp(value(word),shift)
    representable=abs(result)<=value(0x7f7fffff)
    return dict(raw_word=f'{int(word):08x}',raw_value=value(word),power2_shift=shift,
        proxy_value=result,proxy_word=f'{bits(result):08x}' if representable else None,
        proxy_Float_word_representable=representable,within_unit_binade=1.<=result<2.,
        public_output_proxy_not_literal_private_b0=True)

def increment_rows(rows):
    dense={r['age']:r for r in rows if -1<=r['age']<128};assert len(dense)==129
    result=[]
    for width in (32,64,128):
      for begin in range(0,128,width):
        selected=[dense[age] for age in range(begin-1,begin+width)]
        applicable=all(r['within_unit_binade'] for r in selected)
        words_available=all(r['proxy_word'] is not None for r in selected)
        differences=[int(selected[i]['proxy_word'],16)-int(selected[i-1]['proxy_word'],16) for i in range(1,len(selected))] if words_available else []
        result.append(dict(age_begin=begin,age_end_exclusive=begin+width,width=width,
            predecessor_age=begin-1,increment_count=width,includes_predecessor_to_first_increment=True,
            all_proxy_words_available=words_available,available_increment_count=len(differences),
            all_raw_proxies_in_unit_binade=applicable,raw_word_increments=differences,
            constant_raw_word_increment=bool(len(set(differences))<=1) if applicable else None,
            observed_distinct_raw_word_increments=sorted(set(differences)),
            no_fixed_delta_precision_or_private_architecture_inference=True))
    return result

def synthetic():
    # Handdeclared public bit controls; no real/plugin audio is read.
    assert ticks(0)==ticks(0x80000000)==0 and ticks(1)==2 and ticks(0x80000001)==-2
    assert ticks(0x3f800000)==1<<150
    assert normal_cell(0x3f800000)==((1<<150)-(1<<125),(1<<150)+(1<<126),True,True)
    pairs=((0x36000000,0x35800000),(0xb6000000,0xb5800000),
           (0x3e800001,0x3e000001),(0xbe800001,0xbe000001))
    controls=[]
    for q,e in pairs:
        fast=compatible(q,e);original=legacy().compatibility_pair(q,e)
        assert fast['exact_normal_power2_certificate'] and fast['surviving_models']==original['surviving_models']
        for model in MODELS:
            interval=original['models'][model]['real_interval']
            expected=(fraction_ticks(interval['low_exact']),fraction_ticks(interval['high_exact']),interval['low_closed'],interval['high_closed'])
            assert fast['cells'][model]==expected
        controls.append(dict(quarter=f'{q:08x}',eighth=f'{e:08x}',legacy_exact_cell_match=True))
    assert raw_proxy(0x36000000,19)['proxy_word']=='3f800000'
    assert raw_proxy(0x35800000,20)['proxy_word']=='3f800000'
    assert not compatible(0x36000001,0x35800000)['surviving_models']
    for q,e in ((0,0),(0x80000000,0x80000000),(0x00800000,0x00400000),(1,0)):
        assert not compatible(q,e)['exact_normal_power2_certificate']
    assert compatible(0x40000000,0x3f800000)['out_of_instrument_domain']
    assert raw_proxy(0x7f7fffff,20)['proxy_word'] is None
    return dict(all_pass=True,normal_certificate_exact_against_unchanged_legacy=controls,
        signed_zero_minimum_normal_subnormal_fallbacks_exercised=True,
        no_actual_audio_read_or_DSP_model_loaded=True)
