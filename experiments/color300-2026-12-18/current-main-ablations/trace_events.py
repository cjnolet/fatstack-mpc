from pathlib import Path
import ctypes,hashlib,json,subprocess,shutil
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;S=O.parent;R=O.parents[3];SDK=R.parent/'mpc-plugin-builder-sdk'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
variants=['main','storage-pow-float','ownclock','ownclock-controls']
rows=[r for r in json.loads((S/'001/RECORDS.json').read_text()) if 'v7' in r['id']]
f=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ii=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');dd=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
sources=[];paths=[Path(__file__),S/'001/RECORDS.json']
for name in variants:
    base=O/'models'/name;d=O/'traces'/name;d.mkdir(parents=True,exist_ok=True)
    text=(base/'model.cpp').read_text()
    text='static int traceCount=0;static int traceTargetCount=0;static int traceFrames[128]={};static double traceValues[128*5]={};\n'+text
    text=text.replace('    void reset() override {','    void reset() override {traceCount=0;',1)
    old='                    filters[ch][stage].c=stage<2?p[n].hp[stage]:p[n].eq;'
    assert text.count(old)==1
    text=text.replace(old,old+'''
                    if(stage==2 && ch==0 && traceCount<traceTargetCount &&
                        frameCount-count+n==static_cast<uint64_t>(traceFrames[traceCount])) {
                        const auto& t=filters[ch][stage].c;
                        const double v[5]={t.b0,t.b1,t.b2,t.a1,t.a2};
                        for(int k=0;k<5;++k)traceValues[traceCount*5+k]=v[k];
                        ++traceCount;
                    }
''',1)
    bridge=(base/'bridge.cpp').read_text()+'''\nextern "C" __attribute__((visibility("default"))) void set_trace(int n,const int* frames){traceTargetCount=n;for(int i=0;i<n;++i)traceFrames[i]=frames[i];}
extern "C" __attribute__((visibility("default"))) int get_trace(double* out){for(int i=0;i<traceCount*5;++i)out[i]=traceValues[i];return traceCount;}
'''
    (d/'model.cpp').write_text(text);(d/'bridge.cpp').write_text(bridge)
    for h in ('FloatGainMapping.h','FastApproxMath.h'):shutil.copyfile(base/h,d/h)
    paths.extend(d.iterdir());sources.append((name,d))
pins={str(p):sha(p) for p in paths}
(O/'TRACE-FROZEN-BEFORE.json').write_text(json.dumps(dict(files=pins,scope='Record OWN coefficient sequence at original event/sample indices; trace source controlled against uninstrumented waveform hash, diagnostic DC closure/Jury margins only; not private coefficients or runtime correction.'),indent=2)+'\n')
out=[]
for name,d in sources:
    cmd=['clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK/'framework'),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
    p=subprocess.run(cmd,capture_output=True,text=True,timeout=600);(d/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
    (d/'BUILD.json').write_text(json.dumps(dict(command=cmd,library_sha256=sha(d/'render.dylib')),indent=2)+'\n')
    L=ctypes.CDLL(str(d/'render.dylib'));L.render_schedule.argtypes=[ctypes.c_int,f,f,f,ctypes.c_int,ii,f,ctypes.c_int,ctypes.c_double];L.set_trace.argtypes=[ctypes.c_int,ii];L.get_trace.argtypes=[dd]
    for r in rows:
        sr,x=wavfile.read(r['input']);_,ref=wavfile.read(r['reference']);x=np.ascontiguousarray(x);y=np.empty_like(x)
        cur=dict(r['case']['parameters']);keys=['Output','Fatness','Color','Gain'];initial=np.array([cur[k] for k in keys],np.float32);ef=[];ev=[]
        for e in r['case'].get('events',[]):cur.update(e['parameters']);ef.append(e['frame']);ev.extend(cur[k] for k in keys)
        watch=sorted(set([0,len(x)-1,sr]+[max(0,min(len(x)-1,a+b)) for a in ef for b in [0,31,32,511,512,2048,8192,16384,24576]]))
        L.set_trace(len(watch),np.array(watch,np.int32))
        assert L.render_schedule(len(x),x,y,initial,len(ef),np.array(ef,np.int32),np.array(ev,np.float32),r['block'],float(sr))==0 and np.isfinite(y).all()
        trace=np.empty(len(watch)*5,np.float64);assert L.get_trace(trace)==len(watch)
        if name.startswith('ownclock'):result='OWNCLOCK-RESULT.json'
        elif name=='storage-pow-float':result='STORAGE-RESULT.json'
        else:result='RESULT.json'
        old=next(t for t in json.loads((O/result).read_text())['results'] if t['family']==name and t['id']==r['id'])
        h=hashlib.sha256(y.tobytes()).hexdigest();assert h==old['raw_sha256'],(name,r['id'])
        current=dict(r['case']['parameters']);events={e['frame']:e['parameters'] for e in r['case']['events']};seq=[]
        for frame,c in zip(watch,trace.reshape(-1,5)):
            current=dict(r['case']['parameters'])
            for e in r['case']['events']:
                if e['frame']<=frame:current.update(e['parameters'])
            coordinates={}
            for fmt,cc in [('Double',c),('Float',c.astype(np.float32).astype(np.float64))]:
                num=cc[0]+cc[1]+cc[2];den=1+cc[3]+cc[4]
                coordinates[fmt]=dict(dc_numerator=float(num),dc_denominator=float(den),dc_gain=float(num/den) if den!=0 else None,nyquist_margin=float(1-cc[3]+cc[4]),unit_margin=float(1-cc[4]),dc_closure_error=float(num-den))
            seq.append(dict(frame=frame,parameters=current,coordinates=coordinates))
        out.append(dict(model=name,id=r['id'],waveform_hash_control_exact=True,trace=seq))
for p,h in pins.items():assert sha(p)==h,p
(O/'TRACE-RESULT.json').write_text(json.dumps(dict(technical_pass=True,all_trace_waveform_controls_exact=True,results=out,no_measured_coefficients=True,no_product_changes=True),indent=2)+'\n')
