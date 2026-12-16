"""One exact conditional five-Float TDF2 family; no audio access/target law."""
from fractions import Fraction as Q
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent/'arithmetic'))
import instrument_math as m

FIRST, STOP = 0x00800000, 0xff800000
CAPS = dict(denominator_rectangle=1<<20, inverse_words=4096,
            full_tuples=1<<20, map_evaluations=1<<27)
AMPLITUDES = {'positive_full.wav':0x37000000,'negative_full.wav':0xb7000000,
              'positive_half.wav':0x36800000,'negative_half.wav':0xb6800000}

class StopFamily(RuntimeError):
    def __init__(self, code, detail):
        super().__init__(code); self.code, self.detail = code, detail

def finite(u): return ((u >> 23) & 255) != 255
def qshow(x): return str(Q(x))
def fma(a,b,c):
    result=m.fma(a,b,c)
    if not finite(result): raise StopFamily('NONFINITE', [a,b,c,result])
    return result
def mul(a,b):
    result=m.mul(a,b)
    if not finite(result): raise StopFamily('NONFINITE_PRODUCT',[a,b,result])
    return result
def step(c, x, s1, s2):
    b0,b1,b2,a1,a2=c
    y=fma(b0,x,s1)
    next1=fma(a1^0x80000000,y,fma(b1,x,s2))
    next2=fma(a2^0x80000000,y,mul(b2,x))
    return y,next1,next2
def advance(c, inputs, state=(0,0)):
    # Literal TDF2 state order (s1,s2); defaults are literal positive zero.
    s1,s2=state;out=[]
    for x in inputs:
        y,s1,s2=step(c,x,s1,s2);out.append(y)
    return out,(s1,s2)
def render(c, inputs, state=(0,0)):
    return advance(c,inputs,state)[0]
def zero_input_state(a1,a2,y2,y1):
    # Necessary normal-target shorthand, x[-2]=x[-1]=+0. Omitted feedforward
    # zero terms may change zero-state signs, so full graph/scoring uses
    # history_state with all five coefficients instead. Not a literal default.
    return (fma(a1^0x80000000,y1,mul(a2^0x80000000,y2)),mul(a2^0x80000000,y1))
def history_state(c,x2,x1,y2,y1):
    b0,b1,b2,a1,a2=c
    before2=fma(a2^0x80000000,y2,mul(b2,x2))
    return (fma(a1^0x80000000,y1,fma(b1,x1,before2)),
            fma(a2^0x80000000,y1,mul(b2,x1)))
def stable(a1,a2):
    a,b=m.exact(a1),m.exact(a2)
    return -1<b<1 and 1+a+b>0 and 1-a+b>0

def clip(poly,A,B,C):
    """Closed exact half-plane A*a1+B*a2 <= C; no epsilon or point omission."""
    if not poly: return []
    out=[]
    for s,e in zip(poly,poly[1:]+poly[:1]):
        fs=A*s[0]+B*s[1]-C; fe=A*e[0]+B*e[1]-C
        ins,ine=fs<=0,fe<=0
        if ins != ine:
            t=fs/(fs-fe)
            out.append((s[0]+t*(e[0]-s[0]),s[1]+t*(e[1]-s[1])))
        if ine: out.append(e)
    clean=[]
    for point in out:
        if not clean or point!=clean[-1]: clean.append(point)
    if len(clean)>1 and clean[0]==clean[-1]: clean.pop()
    return clean

def first_rank(predicate):
    lo,hi=FIRST,STOP
    while lo<hi:
        mid=(lo+hi)//2
        if predicate(m.exact(m.unrank(mid))): hi=mid
        else: lo=mid+1
    return lo
def word_interval(low,high):
    first=first_rank(lambda x:x>=low)
    stop=first_rank(lambda x:x>high)
    return first,stop

def denominator_polygon(streams, log):
    """Each stream y is indexed y[-2],y[-1],y[0],...,y[511]."""
    poly=[(Q(-2),Q(1)),(Q(2),Q(1)),(Q(0),Q(-1))]
    for stream in streams:
        for n in range(3,512):
            u=m.exact(stream['y'][n+1]); w=m.exact(stream['y'][n])
            cell=m.cell(stream['y'][n+2]); L,U=cell[:2]
            E=m.power2(-24)*abs(w)+m.power2(-150)
            lower,upper=-U-E,-L+E
            poly=clip(poly,u,w,upper)
            poly=clip(poly,-u,-w,-lower)
            log('strips',dict(probe=stream['name'],n=n,u=qshow(u),w=qshow(w),
                cell=[qshow(L),qshow(U),cell[2],cell[3]],
                first_RNE_error_bound=qshow(E),rounded_product='-a2*y[n-2]',lower=qshow(lower),upper=qshow(upper),
                polygon=[[qshow(x),qshow(y)] for x,y in poly]))
            if not poly: raise StopFamily('EMPTY_NECESSARY_POLYGON',dict(probe=stream['name'],n=n))
    low1,high1=min(p[0] for p in poly),max(p[0] for p in poly)
    low2,high2=min(p[1] for p in poly),max(p[1] for p in poly)
    r1,r2=word_interval(low1,high1),word_interval(low2,high2)
    count=(r1[1]-r1[0])*(r2[1]-r2[0])
    bounds=dict(polygon=[[qshow(x),qshow(y)] for x,y in poly],
                a1_interval=[qshow(low1),qshow(high1)],a2_interval=[qshow(low2),qshow(high2)],
                a1_rank_halfopen=list(r1),a2_rank_halfopen=list(r2),rectangle_pairs=count)
    log('bounds',bounds)
    if not count: raise StopFamily('NO_FLOAT_DENOMINATORS',bounds)
    if count>CAPS['denominator_rectangle']: raise StopFamily('DENOMINATOR_RESOURCE_CAP',bounds)
    return r1,r2,bounds

def denominator_check(a1,a2,streams):
    for stream in streams:
        y=stream['y']
        for n in range(3,512):
            predicted=fma(a1^0x80000000,y[n+1],mul(a2^0x80000000,y[n]))
            if predicted!=y[n+2]:
                return dict(probe=stream['name'],n=n,predicted=predicted,observed=y[n+2])
    return None

def numerator_image(which,word,a1,a2,stream):
    A=stream['amplitude'];y=stream['y']
    if which==0:return fma(word,A,zero_input_state(a1,a2,y[0],y[1])[0])
    if which==1:return fma(a1^0x80000000,y[2],fma(word,A,mul(a2^0x80000000,y[1])))
    if which==2:return fma(a1^0x80000000,y[3],fma(a2^0x80000000,y[2],mul(word,A)))
    raise StopFamily('INVALID_NUMERATOR_INDEX',which)
def coefficient_inverse(which, previous, a1,a2,stream,budget):
    """Complete monotone preimage; normal target makes placeholder zero signs harmless."""
    A=stream['amplitude']; y=stream['y']; target=y[which+2]
    direction=1 if m.exact(A)>0 else -1
    wanted=direction*m.exact(target)
    def image(rank):
        budget['map_evaluations']+=1
        if budget['map_evaluations']>CAPS['map_evaluations']:
            raise StopFamily('MAP_EVALUATION_RESOURCE_CAP',dict(budget))
        word=numerator_image(which,m.unrank(rank),a1,a2,stream)
        return direction*m.exact(word)
    def boundary(strict):
        lo,hi=FIRST,STOP
        while lo<hi:
            mid=(lo+hi)//2; value=image(mid)
            if value>wanted or(not strict and value==wanted):hi=mid
            else:lo=mid+1
        return lo
    first,stop=boundary(False),boundary(True)
    return first,stop

def joint_inverse(which,previous,a1,a2,streams,budget,log):
    first,stop=FIRST,STOP
    for stream in streams:
        left,right=coefficient_inverse(which,previous,a1,a2,stream,budget)
        row=dict(coefficient=which,previous=previous,a1=a1,a2=a2,probe=stream['name'],
                 rank_halfopen=[left,right],word_count=right-left,
                 endpoint_words=[m.unrank(left),m.unrank(right-1)] if left<right else [])
        log('inverses',row)
        if right-left>CAPS['inverse_words']:raise StopFamily('INVERSE_WORD_RESOURCE_CAP',row)
        first,stop=max(first,left),min(stop,right)
        if first>=stop:return first,first
    log('inverse_intersections',dict(coefficient=which,previous=previous,a1=a1,a2=a2,
        rank_halfopen=[first,stop],word_count=stop-first,
        endpoint_words=[m.unrank(first),m.unrank(stop-1)] if first<stop else []))
    return first,stop

def full_early_check(c,streams):
    for stream in streams:
        y=stream['y'];s1,s2=history_state(c,0,0,y[0],y[1])
        for n in range(512):
            x=stream['amplitude'] if n==0 else 0
            predicted,s1,s2=step(c,x,s1,s2)
            if predicted!=y[n+2]:return dict(probe=stream['name'],n=n,predicted=predicted,observed=y[n+2])
    return None

def identify(streams,log):
    if len(streams)!=4:raise StopFamily('REQUIRES_ALL_FOUR_SIGNED_LEVELS',len(streams))
    if {s['name'] for s in streams}!=set(AMPLITUDES):
        raise StopFamily('REQUIRES_UNIQUE_DECLARED_PROBE_NAMES',[s['name'] for s in streams])
    for stream in streams:
        if len(stream['y'])!=514 or not all(m.normal(w) for w in stream['y']):
            raise StopFamily('EARLY_LIFT_NOT_ALL_NORMAL_UNIQUE',stream['name'])
        if stream['amplitude']!=AMPLITUDES[stream['name']]:
            raise StopFamily('INVALID_IMPULSE_AMPLITUDE',stream['name'])
    r1,r2,bounds=denominator_polygon(streams,log)
    budget=dict(map_evaluations=0,denominator_pairs=0,stable_pairs=0,
                recurrence_survivors=0,full_tuples=0,early_survivors=0)
    survivors=[]
    for ra1 in range(*r1):
      for ra2 in range(*r2):
        a1,a2=m.unrank(ra1),m.unrank(ra2);budget['denominator_pairs']+=1
        if not stable(a1,a2):
            log('denominators',dict(a1=a1,a2=a2,disposition='STRICT_STABILITY_FAIL'));continue
        budget['stable_pairs']+=1
        mismatch=denominator_check(a1,a2,streams)
        if mismatch:
            log('denominators',dict(a1=a1,a2=a2,disposition='FIXED_RECURRENCE_FAIL',mismatch=mismatch));continue
        budget['recurrence_survivors']+=1
        log('denominators',dict(a1=a1,a2=a2,disposition='NECESSARY_RECURRENCE_PASS'))
        b0range=joint_inverse(0,[],a1,a2,streams,budget,log)
        for rb0 in range(*b0range):
          b0=m.unrank(rb0);b1range=joint_inverse(1,[b0],a1,a2,streams,budget,log)
          for rb1 in range(*b1range):
            b1=m.unrank(rb1);b2range=joint_inverse(2,[b0,b1],a1,a2,streams,budget,log)
            for rb2 in range(*b2range):
              budget['full_tuples']+=1
              if budget['full_tuples']>CAPS['full_tuples']:raise StopFamily('FULL_TUPLE_RESOURCE_CAP',dict(budget))
              c=[b0,b1,m.unrank(rb2),a1,a2];mismatch=full_early_check(c,streams)
              log('tuples',dict(coefficients=c,disposition='EARLY_FAIL' if mismatch else 'EARLY_PASS',mismatch=mismatch))
              if not mismatch:survivors.append(c);budget['early_survivors']+=1
    if not survivors:raise StopFamily('EMPTY_EXACT_EARLY_FAMILY',dict(budget))
    return dict(coefficients=survivors,bounds=bounds,budget=budget,
                conditional_early_family_only=True,unknown_forcing_unresolved=True)
