"""Original fresh-polarity metric functions; no producer imports."""
class FixedTiming:
    ONSET=192000
    END=384000
    FRAMES=480037
p=FixedTiming()

def windows(): return {'conditioning':(0,p.ONSET), 'broadband':(p.ONSET,p.END), 'tail':(p.END,p.FRAMES)}

def metric(a,b):
    import numpy as np
    assert a.dtype == b.dtype == np.float32 and a.shape == b.shape and a.size
    d=a.astype(np.float64)-b.astype(np.float64); v=np.abs(d); u,w=a.view(np.uint32),b.view(np.uint32)
    rms=float(np.sqrt(np.mean(d*d))); rr=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    ur=np.where(u&0x80000000,~u,u^0x80000000).astype(np.int64)
    wr=np.where(w&0x80000000,~w,w^0x80000000).astype(np.int64)
    return dict(samples=int(a.size),max_FS=float(np.max(v)),RMS_FS=rms,reference_RMS_FS=rr,
        relative_RMS=rms/rr if rr else (0. if rms==0 else None),relative_RMS_undefined=not rr and bool(rms),
        exact_words=int(np.count_nonzero(u==w)),byte_exact=a.tobytes()==b.tobytes(),
        maximum_ordered_Float_distance_including_zeros=int(np.max(np.abs(ur-wr))),count_above_1e_6=int(np.count_nonzero(v>1e-6)))

def comparisons(a,b):
    return dict(complete=metric(a,b),per_channel=[metric(a[:,c],b[:,c]) for c in (0,1)],
        fixed_windows={name:dict(stereo=metric(a[lo:hi],b[lo:hi]),per_channel=[metric(a[lo:hi,c],b[lo:hi,c]) for c in (0,1)]) for name,(lo,hi) in windows().items()})
