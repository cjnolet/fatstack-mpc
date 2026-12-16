#!/usr/bin/env python3
"""Exact positive-binary32 word preimages for the declared measured scalar graph.

Definitions only on import. No model/library load and no experiment output.
"""
import numpy as np

B=np.float32(1.1219635009765625)
L=np.float32(1.011566162109375)
C=np.float32(.9885520935058594)
# Greatest binary32 value <= the real decimal upper endpoint. Conversion can
# round upward; the correction is a domain definition, never data-dependent.
R_MAX=np.float32(1.0001)
if float(R_MAX)>1.0001:R_MAX=np.nextafter(R_MAX,np.float32(0))
R_LAST=int(R_MAX.view(np.uint32))


def low_graph(x):
    with np.errstate(over='ignore'):
        return np.float32(np.float32(np.float32(np.asarray(x,dtype=np.float32)*B)*L)*C)


def strong_graph(x,r):
    return low_graph(np.float32(np.asarray(x,dtype=np.float32)*np.asarray(r,dtype=np.float32)))


def lower_bound(target,evaluate,sentinel,strict=False):
    """First nonnegative float word whose output>=target (or>target).

    The one-past-domain word is a forced true sentinel, not an allowed argument.
    Converged vector lanes remain fixed, including incompatible target lanes.
    """
    target=np.asarray(target,dtype=np.float32)
    lo=np.zeros(target.shape,dtype=np.uint32)
    hi=np.full(target.shape,sentinel,dtype=np.uint32)
    for _ in range(32):
        active=lo<hi
        mid=lo+(hi-lo)//2
        value=evaluate(mid.view(np.float32))
        high=((value>target) if strict else (value>=target)) | (mid==sentinel)
        hi=np.where(active&high,mid,hi).astype(np.uint32)
        lo=np.where(active&~high,mid+1,lo).astype(np.uint32)
    assert np.all(lo==hi)
    return lo


def x_preimage(low):
    low=np.asarray(low,dtype=np.float32)
    first=lower_bound(low,low_graph,0x7f800000)
    after=lower_bound(low,low_graph,0x7f800000,True)
    return first,after # Half-open integer-word interval, every X retained.


def merge_word_intervals(intervals):
    result=[]
    for lo,hi in sorted(intervals):
        if result and lo<=result[-1][1]+1:result[-1][1]=max(result[-1][1],hi)
        else:result.append([int(lo),int(hi)])
    return result


def exact_reduction_unions(strong,low):
    """Enumerate every X preimage and every admissible R float interval.

    Returns one exact union per point. Zero/sign/guard eligibility is decided
    by the calling protocol; this engine handles nonnegative finite magnitudes.
    """
    strong=np.asarray(strong,dtype=np.float32)
    low=np.asarray(low,dtype=np.float32)
    assert strong.shape==low.shape and strong.ndim==1
    assert np.isfinite(strong).all() and np.isfinite(low).all()
    assert np.all(strong>=0) and np.all(low>0)
    first,after=x_preimage(low)
    counts=after.astype(np.uint64)-first.astype(np.uint64)
    # A capacity failure is reported by the caller without truncating/expanding
    # any set. Normal fixed guarded quiet samples should have only a few words.
    assert np.all(counts>0) and np.all(counts<=4096),('X preimage enumeration capacity',counts.tolist())
    point=np.repeat(np.arange(len(low)),counts.astype(int))
    xwords=np.concatenate([np.arange(a,z,dtype=np.uint32) for a,z in zip(first,after)])
    x=xwords.view(np.float32)
    assert np.array_equal(low_graph(x).view(np.uint32),low[point].view(np.uint32))
    target=strong[point]
    begin=lower_bound(target,lambda r:strong_graph(x,r),R_LAST+1)
    end=lower_bound(target,lambda r:strong_graph(x,r),R_LAST+1,True)
    unions=[[] for _ in range(len(low))]
    latent=[[] for _ in range(len(low))]
    for p,xword,a,z in zip(point,xwords,begin,end):
        if a<z and a<=R_LAST:
            last=min(int(z)-1,R_LAST)
            xx=np.uint32(xword).view(np.float32)
            assert strong_graph(xx,np.uint32(a).view(np.float32)).view(np.uint32)==strong[p].view(np.uint32)
            assert strong_graph(xx,np.uint32(last).view(np.float32)).view(np.uint32)==strong[p].view(np.uint32)
            unions[p].append([int(a),last])
            latent[p].append({'X_word':int(xword),'R_words':[int(a),last]})
    return [{'X_words_half_open':[int(a),int(z)],'X_count':int(count),
             'R_word_union':merge_word_intervals(union),
             'R_word_count':sum(hi-lo+1 for lo,hi in merge_word_intervals(union)),
             'all_latent_X_R_intervals':xs}
            for a,z,count,union,xs in zip(first,after,counts,unions,latent)]
