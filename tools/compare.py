#!/usr/bin/env python3
"""Generate matched stereo probes and compare offline renders. No proprietary code."""
import argparse, json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy import signal
SR=44100
def read(p):
    sr,x=wavfile.read(p)
    if np.issubdtype(x.dtype,np.integer):
        info=np.iinfo(x.dtype)
        x=(x.astype(float)-128)/128 if x.dtype==np.uint8 else x.astype(float)/max(abs(info.min),info.max)
    x=np.asarray(x,dtype=float)
    if x.ndim==1: x=x[:,None]
    if sr!=SR or x.shape[1]!=2 or not np.isfinite(x).all(): raise ValueError(f"{p}: expected finite 44.1 kHz stereo")
    return x
def generate(out):
    out.mkdir(parents=True,exist_ok=True)
    t=np.arange(3*SR)/SR
    fade=np.minimum(1,np.minimum(t/.02,(3-t)/.02))
    probes={}
    for hz in (100,997,5000,10000):
        for db in (-30,-18,-6,-1):
            x=10**(db/20)*np.sin(2*np.pi*hz*t)*fade
            probes[f"sine_{hz}_{db}"]=np.column_stack((x,x))
    x=.25*signal.chirp(t,20,t[-1],20000,method="logarithmic")*fade
    probes["sweep"]=np.column_stack((x,x))
    x=np.sin(2*np.pi*997*t)*np.where((t%1)<.5,.05,.8)*fade
    probes["steps"]=np.column_stack((x,x*.5))
    rng=np.random.default_rng(42); x=rng.normal(0,.12,(len(t),2))*fade[:,None]
    probes["noise"]=x
    for name,x in probes.items(): wavfile.write(out/(name+".wav"),SR,x.astype(np.float32))
    print(f"Wrote {len(probes)} probes to {out}")
def rms(x): return float(np.sqrt(np.mean(x*x)))
def db(x): return float(20*np.log10(max(x,1e-12)))
def align(a,b,maxlag=2048):
    c=signal.correlate(a[:,0],b[:,0],method="fft")
    lags=signal.correlation_lags(len(a),len(b))
    valid=np.abs(lags)<=maxlag
    lag=int(lags[valid][np.argmax(c[valid])])
    a=a[max(lag,0):]; b=b[max(-lag,0):]
    n=min(len(a),len(b))
    return a[:n],b[:n],lag
def harmonics(x,hz):
    x=x[SR//2:SR*2,0]
    if len(x)<SR: return []
    t=np.arange(len(x))/SR; w=np.hanning(len(x))
    return [db(2*abs(np.sum(x*w*np.exp(-2j*np.pi*hz*k*t)))/w.sum()) for k in range(1,min(10,int((SR/2-1)//hz))+1)]
def compare(ref,candidate,out):
    rows=[]
    for p in sorted(ref.glob("*.wav")):
        q=candidate/p.name
        if not q.exists(): raise FileNotFoundError(q)
        a,b,lag=align(read(p),read(q))
        if len(a)<SR: raise ValueError("Render too short")
        row=dict(file=p.name,lag_samples=lag,reference_rms_db=db(rms(a)),candidate_rms_db=db(rms(b)),reference_peak_db=db(np.max(abs(a))),candidate_peak_db=db(np.max(abs(b))),residual_db=db(rms(a-b)),relative_residual_db=db(rms(a-b)/max(rms(a),1e-12)))
        if p.stem.startswith("sine_"):
            hz=int(p.stem.split("_")[1]); row["reference_harmonics_db"]=harmonics(a,hz); row["candidate_harmonics_db"]=harmonics(b,hz)
        rows.append(row)
    if not rows: raise ValueError("No reference WAVs found")
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(rows,indent=2))
    print(f"Compared {len(rows)} renders; report: {out}")
if __name__=="__main__":
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    g=sub.add_parser("generate"); g.add_argument("out",type=Path)
    c=sub.add_parser("compare"); c.add_argument("reference",type=Path); c.add_argument("candidate",type=Path); c.add_argument("report",type=Path)
    a=p.parse_args()
    if a.cmd=="generate": generate(a.out)
    else: compare(a.reference,a.candidate,a.report)
