from pathlib import Path
import ctypes,hashlib,json,subprocess,shutil
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;S=O.parent;R=O.parents[3]
M=Path('/Users/cnolet/.codex/worktrees/fatstack-twenty-round2/fatstack-mpc')
SDK=R.parent/'mpc-plugin-builder-sdk'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
source=(M/'plugins/Fatstack/src/Fatstack.cpp').read_text()
bridge=(S/'ROOT-SNAP-NODES/audio-models/amplitude4-clock0/bridge.cpp').read_text().replace('#include "observed.cpp"','#include "model.cpp"')
bridge=bridge[:bridge.index('extern "C" __attribute__((visibility("default"))) void trace')]
rows=json.loads((S/'001/RECORDS.json').read_text())
variants=[('main',False,False,False),('amplitude4',True,False,False),('amplitude4-freqfma',True,True,False),('amplitude4-freqfma-float',True,True,True),('float',False,False,True)]
paths=[Path(__file__),M/'plugins/Fatstack/src/Fatstack.cpp',S/'001/RECORDS.json']+[Path(r[k]) for r in rows for k in ('input','reference')]
sources=[]
for name,amp,freq,flt in variants:
    text=source
    if amp:text=text.replace('std::pow(10.0, gainDb / 40)','fatstackMath::pow(10.f,static_cast<float>(gainDb)*.025f)')
    if freq:text=text.replace('40.f + 6680.f * fatstackMath::pow(static_cast<float>(color), 3.219f)','std::fma(6680.f,fatstackMath::pow(static_cast<float>(color),3.219f),40.f)')
    if flt:
        text=text.replace('    double process(double x) {','    double processColorFloat(double x) {\n        if(c.b0==1. && c.b1==c.a1 && c.b2==c.a2 && x1==y1 && x2==y2){x2=y2=x1;x1=y1=x;return x;}\n        return processMeasured(static_cast<float>(x));\n    }\n    double process(double x) {',1)
        old=':filters[ch][stage].process(a[ch][n]);'
        assert text.count(old)==1
        text=text.replace(old,':stage==2?filters[ch][stage].processColorFloat(a[ch][n]):filters[ch][stage].process(a[ch][n]);',1)
    d=O/'models'/name;d.mkdir(parents=True,exist_ok=True)
    (d/'model.cpp').write_text(text);(d/'bridge.cpp').write_text(bridge)
    for h in ('FloatGainMapping.h','FastApproxMath.h'):shutil.copyfile(M/'plugins/Fatstack/src'/h,d/h)
    paths.extend(d.iterdir());sources.append((name,d))
pins={str(p):sha(p) for p in paths}
(O/'FROZEN-BEFORE.json').write_text(json.dumps(dict(files=pins,main_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=M,text=True).strip(),physical_Gain_transport='001 archived +/-24 host plain target remapped to current +/-36 parameter, same source as ROOT-SNAP-NODES',scope='Analytical amplitude4 target and Float kernel ablations only. No first-enable clocks, measured coefficient tuples, storage changes, signal shifts, normalization, or host acquisition.'),indent=2)+'\n')
f=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ii=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
def metric(y,z):
    e=y.astype(np.float64)-z.astype(np.float64)
    return dict(peak=float(np.abs(e).max()),rms=float(np.sqrt(np.mean(e*e))),unequal_words=int(np.count_nonzero(y.view(np.uint32)!=z.view(np.uint32))),channels=[dict(peak=float(np.abs(e[:,c]).max()),rms=float(np.sqrt(np.mean(e[:,c]**2)))) for c in (0,1)])
out=[]
for name,d in sources:
    cmd=['clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK/'framework'),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
    p=subprocess.run(cmd,capture_output=True,text=True,timeout=600);(d/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
    (d/'BUILD.json').write_text(json.dumps(dict(command=cmd,library_sha256=sha(d/'render.dylib')),indent=2)+'\n')
    L=ctypes.CDLL(str(d/'render.dylib'));L.render_schedule.argtypes=[ctypes.c_int,f,f,f,ctypes.c_int,ii,f,ctypes.c_int,ctypes.c_double]
    for r in rows:
        sr,x=wavfile.read(r['input']);_,ref=wavfile.read(r['reference']);x=np.ascontiguousarray(x);y=np.empty_like(x)
        cur=dict(r['case']['parameters']);keys=['Output','Fatness','Color','Gain'];initial=np.array([cur[k] for k in keys],np.float32);ef=[];ev=[]
        for e in r['case'].get('events',[]):cur.update(e['parameters']);ef.append(e['frame']);ev.extend(cur[k] for k in keys)
        assert L.render_schedule(len(x),x,y,initial,len(ef),np.array(ef,np.int32),np.array(ev,np.float32),r['block'],float(sr))==0 and np.isfinite(y).all()
        q=dict(family=name,id=r['id'],full=metric(y,ref),after_one_second=metric(y[sr:],ref[sr:]),raw_sha256=hashlib.sha256(y.tobytes()).hexdigest())
        out.append(q);print(name,r['id'],q['full']['peak'],q['full']['rms'],flush=True)
    (O/'PARTIAL.json').write_text(json.dumps(dict(results=out),indent=2)+'\n')
for p,h in pins.items():assert sha(p)==h,p
(O/'RESULT.json').write_text(json.dumps(dict(technical_pass=True,files_reverified=True,results=out,accepted=False,no_product_changes=True),indent=2)+'\n')
