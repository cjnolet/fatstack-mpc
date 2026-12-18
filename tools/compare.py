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
PROBE_NAMES=tuple(f"sine_{hz}_{db}" for hz in (100,997,5000,10000)
                 for db in (-30,-18,-6,-1))+("sweep","steps","noise")
def probe(name):
    """Return one original deterministic stereo fixture; never write test audio."""
    if name not in PROBE_NAMES: raise ValueError("Unknown probe: "+name)
    t=np.arange(3*SR)/SR
    fade=np.minimum(1,np.minimum(t/.02,(3-t)/.02))
    if name.startswith("sine_"):
        _,hz,level=name.split("_")
        x=10**(int(level)/20)*np.sin(2*np.pi*int(hz)*t)*fade
        return np.column_stack((x,x)).astype(np.float32)
    if name=="sweep":
        x=.25*signal.chirp(t,20,t[-1],20000,method="logarithmic")*fade
        return np.column_stack((x,x)).astype(np.float32)
    if name=="steps":
        x=np.sin(2*np.pi*997*t)*np.where((t%1)<.5,.05,.8)*fade
        return np.column_stack((x,x*.5)).astype(np.float32)
    return (np.random.default_rng(42).normal(0,.12,(len(t),2))*fade[:,None]).astype(np.float32)
def generate(out,names=PROBE_NAMES):
    out.mkdir(parents=True,exist_ok=True)
    for name in names: wavfile.write(out/(name+".wav"),SR,probe(name))
    print(f"Wrote {len(names)} probes to {out}")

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
def comparison_row(name,reference,candidate):
    # Match the original float32-WAV roundtrip, without writing either render.
    a,b,lag=align(np.asarray(reference,dtype=float),np.asarray(candidate,dtype=float))
    if len(a)<SR: raise ValueError("Render too short")
    row=dict(file=name,lag_samples=lag,reference_rms_db=db(rms(a)),candidate_rms_db=db(rms(b)),reference_peak_db=db(np.max(abs(a))),candidate_peak_db=db(np.max(abs(b))),residual_db=db(rms(a-b)),relative_residual_db=db(rms(a-b)/max(rms(a),1e-12)))
    if Path(name).stem.startswith("sine_"):
        hz=int(Path(name).stem.split("_")[1]); row["reference_harmonics_db"]=harmonics(a,hz); row["candidate_harmonics_db"]=harmonics(b,hz)
    return row
def compare(ref,candidate,out):
    rows=[]
    for p in sorted(ref.glob("*.wav")):
        q=candidate/p.name
        if not q.exists(): raise FileNotFoundError(q)
        rows.append(comparison_row(p.name,read(p),read(q)))
    if not rows: raise ValueError("No reference WAVs found")
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(rows,indent=2))
    print(f"Compared {len(rows)} renders; report: {out}")

def compare_plugins(a):
    # Lazy import keeps the WAV-only commands usable without Pedalboard.
    from pedalboard import load_plugin
    import itertools
    def load(path,name):
        if str(path).lower().endswith((".dll",".so",".vst")):
            raise ValueError("Pedalboard requires VST3 or macOS AU, not VST2. Use compare on external WAV renders.")
        return load_plugin(path,**({"plugin_name":name} if name else {}))
    specs=[(a.reference_plugin,a.reference_name,a.reference_params,a.reference_scale),
           (a.candidate_plugin,a.candidate_name,a.candidate_params,a.candidate_scale)]
    for path,name,params,scale in specs:
        fx=load(path,name)
        print(path,[(n,str(p),str(getattr(fx,n))) for n,p in fx.parameters.items()])
        if not a.list and (len(set(params))!=3 or any(n not in fx.parameters for n in params)):
            raise ValueError(f"Invalid parameter mapping for {path}; use --list")
    if a.list: return
    if not a.confirm_gain_db: raise ValueError("Inspect --list and confirm both gain controls are in dB")
    if any(not 0<=v<=100 for v in a.fatness+a.color): raise ValueError("Percentages must be 0..100")
    inputs=sorted(a.inputs.glob("*.wav")) if a.inputs else [Path(name+".wav") for name in PROBE_NAMES]
    if not inputs: raise ValueError("No input probes")
    for f,c,g in itertools.product(a.fatness,a.color,a.gain):
        setting=f"F{f:g}_C{c:g}_G{g:g}"
        report=a.out/"reports"/(setting+".json")
        if report.exists() and not a.overwrite: raise FileExistsError(report)
        rows=[]
        manifests={}
        for source in inputs:
            x=(read(source).astype(np.float32) if a.inputs else probe(source.stem)).T
            rendered=[]
            for idx,(path,name,params,scale) in enumerate(specs):
                fx=load(path,name)
                mapping=dict(zip(params,[f*scale/100,c*scale/100,g]))
                if idx==1 and a.candidate_output_param:
                    if a.candidate_output_param in mapping: raise ValueError("Output parameter overlaps input mapping")
                    mapping[a.candidate_output_param]=0.
                for key,value in mapping.items():
                    if key not in fx.parameters: raise ValueError(f"Unknown parameter {key}")
                    setattr(fx,key,value)
                    if not np.isclose(float(getattr(fx,key)),value,atol=.11,rtol=0):
                        raise ValueError(f"Parameter {key} did not accept {value}")
                y=np.asarray(fx.process(x.copy(),SR,buffer_size=128,reset=True))
                if y.shape!=x.shape or not np.isfinite(y).all(): raise ValueError(f"Invalid render: {source}")
                rendered.append(y.T.astype(np.float32))
                manifests[idx]=dict(plugin=path,plugin_name=name,parameters=mapping,
                                    sample_rate=SR,buffer_size=128)
            rows.append(comparison_row(source.name,*rendered))
            del x,rendered,y  # Release this case before generating the next.
        for idx,role in enumerate(("reference","candidate")):
            folder=a.out/role/setting;folder.mkdir(parents=True,exist_ok=True)
            (folder/"manifest.json").write_text(json.dumps(manifests[idx],indent=2))
        report.parent.mkdir(parents=True,exist_ok=True)
        report.write_text(json.dumps(rows,indent=2))
        print(f"Compared {setting}: {len(rows)} probes; report: {report}",flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    g=sub.add_parser("generate"); g.add_argument("out",type=Path); g.add_argument("--probe",choices=PROBE_NAMES)
    c=sub.add_parser("compare"); c.add_argument("reference",type=Path); c.add_argument("candidate",type=Path); c.add_argument("report",type=Path)
    h=sub.add_parser("plugins",help="Host two VST3/AU effects with Pedalboard")
    h.add_argument("reference_plugin"); h.add_argument("candidate_plugin")
    h.add_argument("--reference-name"); h.add_argument("--candidate-name")
    h.add_argument("--reference-params",nargs=3,default=["fatness","color","gain"])
    h.add_argument("--candidate-params",nargs=3,default=["fatness","color","gain"])
    h.add_argument("--reference-scale",type=float,choices=[1,100],default=100)
    h.add_argument("--candidate-scale",type=float,choices=[1,100],default=100)
    h.add_argument("--candidate-output-param",default="output")
    h.add_argument("--fatness",nargs="+",type=float,default=[25,50,75])
    h.add_argument("--color",nargs="+",type=float,default=[25,50,75])
    h.add_argument("--gain",nargs="+",type=float,default=[0])
    h.add_argument("--inputs",type=Path,help="Optional existing fixtures; default generates one probe at a time")
    h.add_argument("--out",type=Path,default=Path("measurements/dual"))
    h.add_argument("--list",action="store_true")
    h.add_argument("--confirm-gain-db",action="store_true")
    h.add_argument("--overwrite",action="store_true")
    a=p.parse_args()
    if a.cmd=="generate": generate(a.out,[a.probe] if a.probe else PROBE_NAMES)
    elif a.cmd=="compare": compare(a.reference,a.candidate,a.report)
    else: compare_plugins(a)
