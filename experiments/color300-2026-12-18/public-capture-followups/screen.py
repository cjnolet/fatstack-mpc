from pathlib import Path
import ctypes,hashlib,json,subprocess,shutil
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;P=O.parent;S=P.parent;R=P.parents[3];SDK=R.parent/'mpc-plugin-builder-sdk'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
rows=json.loads((S/'ROOT-LOW-COLOR/RECORDS.json').read_text())['records']
models=['main','amplitude4','amplitude4-freqfma','amplitude4-freqfma-float','float','storage-double','storage-float','storage-pow-float','ownclock','ownclock-controls','ownclock-positive','ownclock-controls-positive','nosnap-frequency','nosnap-gain','nosnap-both']
sources=[(n,P/'models'/n) for n in models]
sources+=[('prior-R3-event-amplitude4',S/'ROOT-SNAP-NODES/audio-models/amplitude4-clock0'),('prior-R3-firstenable-amplitude4',S/'ROOT-SNAP-NODES/audio-models/amplitude4-clock1')]
files=[Path(__file__),S/'ROOT-LOW-COLOR/RECORDS.json',S/'ROOT-LOW-COLOR/CAPTURE-SUMMARY.json']
for _,d in sources:files.extend(d/h for h in ('model.cpp','bridge.cpp','render.dylib'))
for r in rows:files.extend([Path(r['input']),S/'ROOT-LOW-COLOR/host-runs/reference-b'/r['key']/'render/one'/(r['probe']+'.wav')])
pins={str(p):sha(p) for p in files}
(O/'FROZEN-BEFORE.json').write_text(json.dumps(dict(files=pins,scope='Frozen15previousmainablationgraphs and2previousR3amplitude4graphs on6freshpubliclowColorhistorycaptures. Fulloriginalindices, noalignment/gainfit/DCcorrection/normalization/trimming.'),indent=2)+'\n')
f=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ii=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
def metric(y,z):
    e=y.astype(np.float64)-z.astype(np.float64)
    return dict(peak=float(np.abs(e).max()),rms=float(np.sqrt(np.mean(e*e))),unequal_words=int(np.count_nonzero(y.view(np.uint32)!=z.view(np.uint32))),channels=[dict(peak=float(np.abs(e[:,c]).max()),rms=float(np.sqrt(np.mean(e[:,c]**2)))) for c in (0,1)])
out=[]
for name,d in sources:
    L=ctypes.CDLL(str(d/'render.dylib'));L.render_schedule.argtypes=[ctypes.c_int,f,f,f,ctypes.c_int,ii,f,ctypes.c_int,ctypes.c_double]
    for r in rows:
        sr,x=wavfile.read(r['input']);refpath=S/'ROOT-LOW-COLOR/host-runs/reference-b'/r['key']/'render/one'/(r['probe']+'.wav');_,ref=wavfile.read(refpath);x=np.ascontiguousarray(x);y=np.empty_like(x)
        gain72=np.float32(r['events'][0]['values'][3]);plain=np.float32(72*np.float64(gain72)-36);gain48=np.float32((plain+24)/48)
        initial=np.array([.8,0,r['initial_color'],gain48],np.float32);ev=np.array([.8,0,r['final_color'],gain48],np.float32)
        assert L.render_schedule(len(x),x,y,initial,1,np.array([768017],np.int32),ev,r['block'],float(sr))==0 and np.isfinite(y).all()
        scores={k:metric(y[a:b],ref[a:b]) for k,(a,b) in dict(full=(0,len(y)),startup=(0,672017),prime=(672017,768017),transition=(768017,792018),late=(792018,833553),tail=(833553,len(y))).items()}
        q=dict(model=name,key=r['key'],scores=scores,raw_sha256=hashlib.sha256(y.tobytes()).hexdigest(),plain_gain_requested=float(plain),archived_host_gain48=float(gain48))
        out.append(q);print(name,r['key'],q['scores']['full']['peak'],q['scores']['late']['peak'],q['scores']['late']['rms'],flush=True)
    (O/'PARTIAL.json').write_text(json.dumps(dict(results=out),indent=2)+'\n')
for p,h in pins.items():assert sha(p)==h,p
(O/'RESULT.json').write_text(json.dumps(dict(technical_pass=True,files_reverified=True,models=len(sources),conditions=len(rows),results=out,accepted=False,no_product_changes=True),indent=2)+'\n')
