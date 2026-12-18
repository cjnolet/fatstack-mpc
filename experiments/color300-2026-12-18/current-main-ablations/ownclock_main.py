from pathlib import Path
import ctypes,hashlib,json,subprocess,shutil
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;S=O.parent;R=O.parents[3]
SDK=R.parent/'mpc-plugin-builder-sdk';sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=O/'models/storage-pow-float';source=(base/'model.cpp').read_text();bridge=(base/'bridge.cpp').read_text()
rows=json.loads((S/'001/RECORDS.json').read_text())
variants=[('ownclock',False,False),('ownclock-controls',True,False),('ownclock-positive',False,True),('ownclock-controls-positive',True,True)]
paths=[Path(__file__),base/'model.cpp',base/'bridge.cpp',S/'001/RECORDS.json']+[Path(r[k]) for r in rows for k in ('input','reference')]
sources=[]
for name,freeze,positive in variants:
    text=source
    text=text.replace('    ColorStorageState colorStorage;','    ColorStorageState colorStorage;\n    uint64_t colorOwnFrames=0;bool colorEverAwake=false;')
    text=text.replace('colorStorage.reset();','colorStorage.reset();colorOwnFrames=0;colorEverAwake=false;',1)
    text=text.replace('            float threshold,knee;','            float threshold,knee,colorFrequency,colorGain;')
    if freeze:
        text=text.replace('                colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),controlDecay);','')
        text=text.replace('                colorGainState=smoothFloat(colorGainState,static_cast<float>(targetColorGain),controlDecay);','')
    start=text.index('                if((frameCount&31u)==0 ||');end=text.index('                for(int k=0;k<2;++k)',start)
    text=text[:start]+'''                p[n].eq={};p[n].colorFrequency=colorFrequencyState;p[n].colorGain=colorGainState;
'''+text[end:]
    marker='                const bool awake=idleGates[stage].begin(a[0],a[1],count);'
    assert text.count(marker)==1
    injection='''
                if(stage==2 && awake)for(int n=0;n<count;++n) {
'''
    if freeze:injection+='''                    colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),controlDecay);
                    colorGainState=smoothFloat(colorGainState,static_cast<float>(targetColorGain),controlDecay);
                    p[n].colorFrequency=colorFrequencyState;p[n].colorGain=colorGainState;
'''
    if positive:injection+='                    if(!colorEverAwake && p[n].colorGain==0.f)continue;\n'
    injection+='''                    const bool first=!colorEverAwake;
                    if(first)colorEverAwake=true;
                    if((colorOwnFrames&31u)==0) {
                        const auto t=colorFilter(sampleRate,p[n].colorFrequency,p[n].colorGain);
                        colorStorage.refresh({t.b0,t.b1,t.b2,t.a1,t.a2},first);
                    }
                    p[n].eq=colorStorage.emitAndAdvance();++colorOwnFrames;
                }
'''
    text=text.replace(marker,marker+injection,1)
    d=O/'models'/name;d.mkdir(parents=True,exist_ok=True)
    (d/'model.cpp').write_text(text);(d/'bridge.cpp').write_text(bridge)
    for h in ('FloatGainMapping.h','FastApproxMath.h'):shutil.copyfile(base/h,d/h)
    paths.extend(d.iterdir());sources.append((name,d))
pins={str(p):sha(p) for p in paths}
(O/'OWNCLOCK-FROZEN-BEFORE.json').write_text(json.dumps(dict(files=pins,scope='Current-main storage/publicPow/Floatkernel base; ownawake32coefficientclock, optional smoothing freeze and everpositive activation. No target fit, measured tables, signal delay, normalization.'),indent=2)+'\n')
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
        cuts=sorted(set([0,len(y),min(sr,len(y))]+ef));events=[]
        for a,b in zip(cuts[:-1],cuts[1:]):
            if a==b:continue
            peak_idx=np.unravel_index(np.abs(y[a:b].astype(np.float64)-ref[a:b]).argmax(),y[a:b].shape)
            events.append(dict(start=a,end=b,score=metric(y[a:b],ref[a:b]),peak_frame=a+int(peak_idx[0]),peak_channel=int(peak_idx[1])))
        q=dict(family=name,id=r['id'],full=metric(y,ref),after_one_second=metric(y[sr:],ref[sr:]),event_intervals=events,raw_sha256=hashlib.sha256(y.tobytes()).hexdigest())
        out.append(q);print(name,r['id'],q['full']['peak'],q['full']['rms'],flush=True)
    (O/'OWNCLOCK-PARTIAL.json').write_text(json.dumps(dict(results=out),indent=2)+'\n')
for p,h in pins.items():assert sha(p)==h,p
(O/'OWNCLOCK-RESULT.json').write_text(json.dumps(dict(technical_pass=True,files_reverified=True,results=out,accepted=False,no_product_changes=True),indent=2)+'\n')
