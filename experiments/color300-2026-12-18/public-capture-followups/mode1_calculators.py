from pathlib import Path
import ctypes,hashlib,json,subprocess,shutil
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;P=O.parent;S=P.parent;R=P.parents[3];SDK=R.parent/'mpc-plugin-builder-sdk'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=P/'models/ownclock-positive';source=(base/'model.cpp').read_text();bridge=(base/'bridge.cpp').read_text()
mainrows=json.loads((S/'001/RECORDS.json').read_text())
lowrows=json.loads((S/'ROOT-LOW-COLOR/RECORDS.json').read_text())['records']
amprows=json.loads((S/'ROOT-AMPLITUDE-DISCRIMINATOR/RECORDS.json').read_text())['records']
rows=[]
for r in mainrows:rows.append(dict(r,id='main12/'+r['id']))
for family,records in [('low',lowrows),('amp',amprows)]:
    for r in records:
        gain72=np.float32(r['events'][0]['values'][3]);plain=np.float32(72*np.float64(gain72)-36);gain48=float(np.float32((plain+24)/48))
        initial={'Output':.8,'Fatness':0,'Color':r['initial_color'],'Gain':gain48}
        event={'Output':.8,'Fatness':0,'Color':r['final_color'],'Gain':gain48}
        rp=S/('ROOT-LOW-COLOR' if family=='low' else 'ROOT-AMPLITUDE-DISCRIMINATOR')/'host-runs/reference-b'/r['key']/'render/one'/(r['probe']+'.wav')
        rows.append(dict(id=family+'/'+r['key'],rate=r['rate'],block=r['block'],input=r['input'],reference=str(rp),case={'parameters':initial,'events':[{'frame':768017,'parameters':event}]},metadata=r))
variants=['mode1','mode1-nosnap-frequency','mode1-nosnap-gain','mode1-nosnap-both','mode1-reciprocal-float','mode1-denominator-float','mode1-raw6-double-normalization','mode1-raw6-float-normalization']
sources=[];files=[Path(__file__),base/'model.cpp',base/'bridge.cpp',S/'001/RECORDS.json',S/'ROOT-LOW-COLOR/RECORDS.json',S/'ROOT-AMPLITUDE-DISCRIMINATOR/RECORDS.json']
for name in variants:
    text=source.replace('fatstackMath::pow(10.f,static_cast<float>(gainDb)*.025f)','fatstackMath::decibels(static_cast<float>(gainDb)/2.f)')
    assert text!=source
    text=text.replace('40.f + 6680.f * fatstackMath::pow(static_cast<float>(color), 3.219f)','std::fma(6680.f,fatstackMath::pow(static_cast<float>(color),3.219f),40.f)')
    if name in ('mode1-nosnap-frequency','mode1-nosnap-both'):text=text.replace('colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),controlDecay);','colorFrequencyState=std::fma(controlDecay,colorFrequencyState-static_cast<float>(targetFrequency),static_cast<float>(targetFrequency));')
    if name in ('mode1-nosnap-gain','mode1-nosnap-both'):text=text.replace('colorGainState=smoothFloat(colorGainState,static_cast<float>(targetColorGain),controlDecay);','colorGainState=std::fma(controlDecay,colorGainState-static_cast<float>(targetColorGain),static_cast<float>(targetColorGain));')
    if name=='mode1-reciprocal-float':
        text=text.replace('const double scale = 1 / (1 + alpha / amplitude);','const double scale = static_cast<float>(1 / (1 + alpha / amplitude));')
    if name=='mode1-denominator-float':
        text=text.replace('const double scale = 1 / (1 + alpha / amplitude);','const double scale = 1.0 / static_cast<float>(1 + alpha / amplitude);')
    if 'raw6' in name:
        start=text.index('struct ColorStorageState {');end=text.index('double db(double value)',start)
        raw='''struct ColorStorageState {
    std::array<float,6> current={1,0,0,1,0,0},delta={};
    void reset(){current={1,0,0,1,0,0};delta={};}
    void refresh(double rate,float freq,float gain,bool activation){
        const double w=2*pi*std::min(double(freq),rate*.45)/rate;
        const double sine=std::sin(w),cosine=std::cos(w);
        const double amplitude=fatstackMath::decibels(gain/2.f);
        const double alpha=sine*std::sinh((std::log(2.)/2)*1.893*w/sine);
        const std::array<double,6> requested={1+alpha*amplitude,-2*cosine,1-alpha*amplitude,1+alpha/amplitude,-2*cosine,1-alpha/amplitude};
        for(size_t j=0;j<6;++j)delta[j]=(static_cast<float>(requested[j])-current[j])/32.f;
        if(activation)for(size_t j=0;j<6;++j){current[j]=static_cast<float>(requested[j]);delta[j]=0;}
    }
    Coefficients emitAndAdvance(){
        COEFFEXPR
        for(size_t j=0;j<6;++j)current[j]=static_cast<float>(current[j]+delta[j]);
        return result;
    }
};
'''
        if 'double-normalization' in name:expr='const double a0=current[3];const Coefficients result={current[0]/a0,current[1]/a0,current[2]/a0,current[4]/a0,current[5]/a0};'
        else:expr='const float a0=current[3];const Coefficients result={current[0]/a0,current[1]/a0,current[2]/a0,current[4]/a0,current[5]/a0};'
        raw=raw.replace('COEFFEXPR',expr)
        text=text[:start]+raw+text[end:]
        old='''                        const auto t=colorFilter(sampleRate,p[n].colorFrequency,p[n].colorGain);
                        colorStorage.refresh({t.b0,t.b1,t.b2,t.a1,t.a2},first);'''
        assert old in text
        text=text.replace(old,'                        colorStorage.refresh(sampleRate,p[n].colorFrequency,p[n].colorGain,first);')
    d=O/'mode1-models'/name;d.mkdir(parents=True,exist_ok=True)
    (d/'model.cpp').write_text(text);(d/'bridge.cpp').write_text(bridge)
    for h in ('FloatGainMapping.h','FastApproxMath.h'):shutil.copyfile(base/h,d/h)
    files.extend(d.iterdir());sources.append((name,d))
for r in rows:files.extend(Path(r[k]) for k in ('input','reference'))
pins={str(p):sha(p) for p in files}
(O/'MODE1-FROZEN-BEFORE.json').write_text(json.dumps(dict(files=pins,models=variants,scope='Unfittedmode1amplitude sourceknowncurrentmaingraph with firstpositive ownawakeclock. Independentsnaps, Floatreciprocal/denominator, raw6storage normalization boundaries. Trainingafterfreshempiricalamplitudediscriminator, notaholdout. No endpointfitness/tables, shifts, normalizationorreferenceacquisition.'),indent=2)+'\n')
f=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ii=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
def metric(y,z):
    e=y.astype(np.float64)-z.astype(np.float64)
    return dict(peak=float(np.abs(e).max()),rms=float(np.sqrt(np.mean(e*e))),unequal_words=int(np.count_nonzero(y.view(np.uint32)!=z.view(np.uint32))),channels=[dict(peak=float(np.abs(e[:,c]).max()),rms=float(np.sqrt(np.mean(e[:,c]**2)))) for c in (0,1)])
out=[];differentials=[]
for name,d in sources:
    cmd=['clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK/'framework'),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
    done=subprocess.run(cmd,capture_output=True,text=True,timeout=600);(d/'compile.log').write_text(done.stdout+done.stderr);assert done.returncode==0,done.stderr
    (d/'BUILD.json').write_text(json.dumps(dict(command=cmd,library_sha256=sha(d/'render.dylib')),indent=2)+'\n')
    L=ctypes.CDLL(str(d/'render.dylib'));L.render_schedule.argtypes=[ctypes.c_int,f,f,f,ctypes.c_int,ii,f,ctypes.c_int,ctypes.c_double]
    first={}
    for r in rows:
        sr,x=wavfile.read(r['input']);_,ref=wavfile.read(r['reference']);x=np.ascontiguousarray(x);y=np.empty_like(x)
        cur=dict(r['case']['parameters']);keys=['Output','Fatness','Color','Gain'];initial=np.array([cur[k] for k in keys],np.float32);ef=[];ev=[]
        for e in r['case'].get('events',[]):cur.update(e['parameters']);ef.append(e['frame']);ev.extend(cur[k] for k in keys)
        assert L.render_schedule(len(x),x,y,initial,len(ef),np.array(ef,np.int32),np.array(ev,np.float32),r['block'],float(sr))==0 and np.isfinite(y).all()
        scores={k:metric(y[a:b],ref[a:b]) for k,(a,b) in dict(full=(0,len(y)),after_one_second=(sr,len(y))).items()}
        if r['id'].startswith(('low/','amp/')):
            for k,(a,b) in dict(transition=(768017,792018),late=(792018,833553),tail=(833553,len(y))).items():scores[k]=metric(y[a:b],ref[a:b])
        q=dict(model=name,id=r['id'],scores=scores,raw_sha256=hashlib.sha256(y.tobytes()).hexdigest());out.append(q)
        if r['id'].startswith('amp/'):
            m=r['metadata'];key=(m['history'],m['variant']);first[key]=dict(own=y.copy(),reference=ref.copy(),meta=m)
        print(name,r['id'],q['scores']['full']['peak'],q['scores']['full']['rms'],flush=True)
    for hist in ('c100','C0'):
        for offset in (255,512):
            for sign in ('p','m'):
                k=sign+'16_t'+str(offset).zfill(5);z=first[(hist,k)];frame=z['meta']['pulse_frame'];basez=first[(hist,'baseline')]
                other=first[('C0',k)];basec=first[('C0','baseline')]
                ownnum=float(z['own'][frame,0])-float(basez['own'][frame,0]);refnum=float(z['reference'][frame,0])-float(basez['reference'][frame,0]);ownden=float(other['own'][frame,0])-float(basec['own'][frame,0]);refden=float(other['reference'][frame,0])-float(basec['reference'][frame,0])
                differentials.append(dict(model=name,history=hist,offset=offset,sign=sign,own_difference=ownnum,reference_difference=refnum,own_quotient=ownnum/ownden,reference_quotient=refnum/refden,quotient_error=ownnum/ownden-refnum/refden))
    del first
    (O/'MODE1-PARTIAL.json').write_text(json.dumps(dict(results=out,differentials=differentials),indent=2)+'\n')
for p,h in pins.items():assert sha(p)==h,p
(O/'MODE1-RESULT.json').write_text(json.dumps(dict(technical_pass=True,files_reverified=True,models=len(sources),conditions=len(rows),results=out,differentials=differentials,accepted=False,no_product_changes=True),indent=2)+'\n')
