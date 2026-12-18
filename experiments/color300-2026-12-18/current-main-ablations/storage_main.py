from pathlib import Path
import ctypes,hashlib,json,subprocess,shutil
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;S=O.parent;R=O.parents[3]
SDK=R.parent/'mpc-plugin-builder-sdk'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=O/'models/main'
source=(base/'model.cpp').read_text();bridge=(base/'bridge.cpp').read_text()
known=(S/'ROOT-SNAP-NODES/audio-models/amplitude4-clock0/model.cpp').read_text()
storage=known[known.index('struct ColorStorageState {'):known.index('double db(double value)')]
rows=json.loads((S/'001/RECORDS.json').read_text())
variants=[('storage-double',False,False),('storage-float',False,True),('storage-pow-float',True,True)]
paths=[Path(__file__),base/'model.cpp',base/'bridge.cpp',S/'001/RECORDS.json']+[Path(r[k]) for r in rows for k in ('input','reference')]
sources=[]
for name,amp,flt in variants:
    text=source.replace('double db(double value)',storage+'\ndouble db(double value)',1)
    text=text.replace('    Coefficients highpassInitial, colorStart, colorEnd;','    Coefficients highpassInitial, colorStart, colorEnd;\n    ColorStorageState colorStorage;')
    text=text.replace('        colorStart = colorEnd = {};','        colorStart = colorEnd = {};colorStorage.reset();',1)
    start=text.index('                if((frameCount&31u)==0) {');end=text.index('                for(int k=0;k<2;++k)',start)
    text=text[:start]+'''                if((frameCount&31u)==0 || (newActivation && n==0)) {
                    const auto target=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                    const std::array<double,5> requested={target.b0,target.b1,target.b2,target.a1,target.a2};
                    colorStorage.refresh(requested,newActivation && n==0);
                }
                p[n].eq=colorStorage.emitAndAdvance();
'''+text[end:]
    if amp:text=text.replace('std::pow(10.0, gainDb / 40)','fatstackMath::pow(10.f,static_cast<float>(gainDb)*.025f)')
    if flt:
        text=text.replace('    double process(double x) {','    double processColorFloat(double x) {\n        if(c.b0==1. && c.b1==c.a1 && c.b2==c.a2 && x1==y1 && x2==y2){x2=y2=x1;x1=y1=x;return x;}\n        return processMeasured(static_cast<float>(x));\n    }\n    double process(double x) {',1)
        old=':filters[ch][stage].process(a[ch][n]);';assert text.count(old)==1
        text=text.replace(old,':stage==2?filters[ch][stage].processColorFloat(a[ch][n]):filters[ch][stage].process(a[ch][n]);',1)
    d=O/'models'/name;d.mkdir(parents=True,exist_ok=True)
    (d/'model.cpp').write_text(text);(d/'bridge.cpp').write_text(bridge)
    for h in ('FloatGainMapping.h','FastApproxMath.h'):shutil.copyfile(base/h,d/h)
    paths.extend(d.iterdir());sources.append((name,d))
pins={str(p):sha(p) for p in paths}
(O/'STORAGE-FROZEN-BEFORE.json').write_text(json.dumps(dict(files=pins,scope='Current-main32global coefficient clock plus Float incremental storage only, with original audio activation snapshot. Original vs public amplitude, Double vs Float kernel. No first-enable clock/state, tables, delay/normalization.'),indent=2)+'\n')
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
    (O/'STORAGE-PARTIAL.json').write_text(json.dumps(dict(results=out),indent=2)+'\n')
for p,h in pins.items():assert sha(p)==h,p
(O/'STORAGE-RESULT.json').write_text(json.dumps(dict(technical_pass=True,files_reverified=True,results=out,accepted=False,no_product_changes=True),indent=2)+'\n')
