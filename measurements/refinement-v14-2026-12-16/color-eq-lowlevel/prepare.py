#!/usr/bin/env python3
"""Fresh coherent input/plan preparation only; no plugin or DSP execution."""
from pathlib import Path
import hashlib,json,sys
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
BASE=OUT.parents[2]
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
V12=BASE/'measurements/refinement-v12-2026-12-16'
RATES=(44100,48000,96000)
COLORS=(0.,.125,.25,.5,.75,1.)
NAMES=('C000','C0125','C0250','C0500','C0750','C1000')
SEED=0xC010E014
GAIN=.3327597677707672
OUTPUT=.800000011920929
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
THRESHOLD=float.fromhex('0x1.4f8bp-17')
PREDECESSOR=OUT.parent/'color-eq-verification'

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for b in iter(lambda:stream.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(path,value):
    with Path(path).open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def verify(files):
    for path,digest in files.items():assert sha(path)==digest,path
def inventory(folder):return {str(p):sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}
def bits(value):return int(np.float32(value).view(np.uint32))
def load(path,row):
    rate,a=wavfile.read(path)
    assert rate==row['rate'] and a.dtype==np.float32 and a.shape==(row['frames'],2) and np.isfinite(a).all(),str(path)
    return np.ascontiguousarray(a)
def folded(k,order,rate):
    q=(k*order)%(2*rate)
    return min(q,2*rate-q)

def verify_calibration_predecessor():
    declaration=read(OUT/'PROTOCOL.json')['predecessor_calibration']
    assert sha(PREDECESSOR/'FROZEN-BEFORE.json')==declaration['original_source_freeze_sha256']
    assert sha(PREDECESSOR/'NATIVE-PREDICTIONS-FROZEN.json')==declaration['original_native_lock_sha256']
    assert not (PREDECESSOR/'renders/h2-arm64').exists() and not (PREDECESSOR/'renders/reference').exists()
    original=read(PREDECESSOR/'NATIVE-PREDICTIONS-FROZEN.json')
    assert original['all_native_low_control_guards_pass'] is False
    bad=[r for r in original['records'] if 'low_controls' in r and not r['low_controls']['output_complete_peak_below_point2']]
    assert len(bad)==6
    half=[r for r in original['records'] if r['key'].endswith('/half.wav')]
    assert len(half)==36 and all(r['low_controls']['output_complete_peak_below_point2'] and
        r['low_controls']['active64chunks_above_inherited_threshold'] and r['low_controls']['dualmono_words_exact'] for r in half)
    assert (PREDECESSOR/'NATIVE-FAILURE.json').is_file()

def frequency_bins():
    chosen=[]
    def allowed(k):
        if not 40<=k<=40000 or k in chosen:return False
        return all(folded(k,h,r)!=k and folded(k,h,r) not in chosen and
                   all(folded(q,h,r)!=k for q in chosen)
                   for r in RATES for h in range(2,6))
    for k in [40,100,240,1500,5400,13440,40000]:
        assert allowed(k),k
        chosen.append(k)
    for target in np.geomspace(20.,20000.,89):
        center=int(np.rint(2*target));found=None
        for distance in range(257):
            candidates=[center] if distance==0 else [center-distance,center+distance]
            for k in candidates:
                if allowed(k):found=k;break
            if found is not None:break
        assert found is not None,('No admissible coherent bin within fixed256-bin bound',float(target))
        chosen.append(found)
    chosen=sorted(chosen);assert len(chosen)==len(set(chosen))==96
    for r in RATES:
        for k in chosen:
            assert all(folded(k,h,r) not in chosen for h in range(2,6))
    return chosen

def chunk_minimum(a,begin,end):
    peaks=[float(np.max(np.abs(a[n:min(end,n+64)]))) for n in range(begin,end,64)]
    return min(peaks),len(peaks)

def prepare():
    assert not (OUT/'JOBS.json').exists() and not (OUT/'renders').exists()
    verify_calibration_predecessor()
    assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==RAW_SHA
    lock=read(V12/'color25-direct-ftz/ARTIFACT-LOCK.json');verify(lock['pins'])
    dump(OUT/'ARTIFACT-LOCK.json',lock)
    bins=frequency_bins();phases=np.random.Generator(np.random.PCG64(SEED)).uniform(-np.pi,np.pi,len(bins))
    dump(OUT/'FREQUENCIES.json',dict(bins=bins,frequencies_hz=[k/2 for k in bins],period_seconds=2,
        rates=list(RATES),seed=SEED,seed_hex=hex(SEED),phases_radians=list(map(float,phases)),
        per_tone_amplitude=1/4096,high_tone_bin=2000,high_tone_frequency_hz=1000,
        high_tone_harmonic_orders=list(range(2,21)),low_harmonic_orders=[2,3,4,5],
        low_alias_nonoverlap_verified=True,
        folded_low_harmonics={str(r):{str(k):[folded(k,h,r) for h in range(2,6)] for k in bins} for r in RATES},
        selection='Seven fixed endpoint/peak-region bins plus89log targets, nearest admissible bin within256; no output-dependent selection.'))
    jobs=[];records=[];inputs=[]
    for rate in RATES:
        period=2*rate;t=np.arange(period,dtype=np.float64)/rate
        ms=np.zeros(period,np.float64)
        for k,phase in zip(bins,phases):ms+=(1/4096)*np.sin(2*np.pi*(k/2)*t+phase)
        ms=ms.astype(np.float32)
        tone=((1/32)*np.sin(2*np.pi*1000*t+.371)).astype(np.float32)
        for history in ['immediate','silent-first']:
            prefix=0 if history=='immediate' else ((8*rate+255)//256)*256
            for kind in ['low','high']:
                name=f'r{rate}-{history}-{kind}';folder=OUT/'input'/name;folder.mkdir(parents=True)
                if kind=='low':
                    source=np.concatenate([np.tile(ms,6),np.zeros(rate,np.float32)])
                    waves={'full.wav':source,'half.wav':np.ldexp(source,-1).astype(np.float32)}
                    active=12*rate
                    windows={'settled':dict(begin=prefix+8*rate,end=prefix+12*rate,
                        period_starts=[prefix+8*rate,prefix+10*rate])}
                    colors=COLORS;names=NAMES
                    assert np.array_equal(waves['full.wav'].view(np.uint32),
                                          np.ldexp(waves['half.wav'],1).astype(np.float32).view(np.uint32))
                else:
                    source=np.concatenate([np.tile(tone,6),np.tile(np.ldexp(tone,7).astype(np.float32),6),np.zeros(rate,np.float32)])
                    waves={'tone-drive.wav':source};active=24*rate
                    windows={tag:dict(begin=prefix+a*rate,end=prefix+b*rate,
                        period_starts=[prefix+a*rate,prefix+(a+2)*rate])
                        for tag,a,b in [('tone_low',8,12),('tone_high',20,24)]}
                    colors=(0.,1.);names=('C000','C1000')
                for filename,wave in waves.items():
                    signal=np.concatenate([np.zeros(prefix,np.float32),wave])
                    stereo=np.repeat(signal[:,None],2,axis=1)
                    if kind=='low':assert float(np.max(np.abs(stereo)))<=1/32,('Fixed low input peak guard failed',name,filename)
                    target=folder/filename;wavfile.write(target,rate,stereo)
                    row=dict(file=str(target),sha256=sha(target),rate=rate,frames=len(stereo),prefix=prefix,
                        kind=kind,level=filename[:-4],dualmono_word_exact=True,peak_FS=float(np.max(np.abs(stereo))),
                        raw_audio_sha256=hashlib.sha256(stereo.tobytes()).hexdigest())
                    if kind=='low':
                        minimum,count=chunk_minimum(signal,prefix,prefix+active)
                        assert minimum>THRESHOLD,('Declared low input activity guard failed',name,filename,minimum)
                        row.update(minimum_live_64chunk_peak_FS=minimum,live_64chunks=count,
                            raw_input_all_live_chunks_above_inherited_idle_boundary=True)
                    inputs.append(row)
                own=[];reference=[]
                for color,case in zip(colors,names):
                    own.append(dict(name=case,parameters={'Output':OUTPUT,'Fatness':0.,'Color':color,'Gain':GAIN},events=[]))
                    reference.append(dict(name=case,parameters={'0':0.,'1':color,'2':GAIN},events=[]))
                ownpath=OUT/(name+'-own.json');refpath=OUT/(name+'-reference.json')
                dump(ownpath,{'cases':own});dump(refpath,{'cases':reference})
                frames=prefix+len(source)
                job=dict(name=name,kind=kind,rate=rate,history=history,block=128,frames=frames,prefix=prefix,
                    active_begin=prefix,tail_begin=prefix+active,period_frames=period,windows=windows,
                    input=str(folder),own_plan=str(ownpath),reference_plan=str(refpath),
                    probes=list(waves),cases=list(names))
                jobs.append(job)
                for color,case in zip(colors,names):
                    for filename in waves:
                        key=name+'/'+case+'/'+filename
                        records.append({k:job[k] for k in ['kind','rate','history','block','frames','prefix','active_begin','tail_begin','period_frames','windows']}|
                            dict(key=key,job=name,case=case,color=color,level=filename[:-4],input=str(folder/filename),
                                initial=[OUTPUT,0.,color,GAIN],events=[],
                                outputs={role:str(OUT/'renders'/role/key) for role in ['native-h2','h2-arm64','reference']}))
    assert len(jobs)==12 and len(records)==84 and sum(r['kind']=='low' for r in records)==72
    dump(OUT/'JOBS.json',{'jobs':jobs,'records_per_role':84,'native_records':84,'new_actual_records':168})
    dump(OUT/'RECORDS.json',{'count':84,'records':records})
    dump(OUT/'INPUT-MANIFEST.json',dict(files=inputs,source_seed=SEED,no_peak_normalization=True,
        source='Fixedper-toneamplitude/phase, quantizedonceper2speriodthenrepeatedwordexact; wholehalfinputisexactpower2copy.',
        no_plugin_DSP_library_render_or_build=True))
    print('Prepared18freshWAVs,12jobs/84conditions, no plugin or DSP execution.',flush=True)

def freeze():
    assert not (OUT/'FROZEN-BEFORE.json').exists() and not (OUT/'renders').exists()
    verify_calibration_predecessor()
    for name in ['analysis.py','plot.py','run.py','PROTOCOL.json']:assert (OUT/name).is_file(),name
    files=inventory(OUT)
    lock=read(OUT/'ARTIFACT-LOCK.json');verify(lock['pins']);files.update(lock['pins'])
    for path in [CANONICAL/'plugins/Fatstack/src/Fatstack.cpp',CANONICAL/'desktop/OfflineRender.cpp',
        CANONICAL/'desktop/PluginProcessor.cpp',CANONICAL/'docs/REFERENCE-MATCHING-POLICY.md',
        CANONICAL/'measurements/refinement-v6-2026-12-15/spectrum/README.md',
        CANONICAL/'measurements/refinement-v8-2026-12-15/high-color-silent-first/REPORT.md',
        CANONICAL/'measurements/sample-accuracy-2026-12-15/dynamics-v3/README.md',
        OUT.parent/'color-eq-review/FINAL-METHOD-84.md',OUT.parent/'color-eq-review/FINAL-METHOD-84.json']:
        files[str(path)]=sha(path)
    for name in ['FROZEN-BEFORE.json','NATIVE-PREDICTIONS-FROZEN.json','NATIVE-FAILURE.json','INPUT-MANIFEST.json','PROTOCOL.json','analysis-synthetic.json']:
        path=PREDECESSOR/name;files[str(path)]=sha(path)
    assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==RAW_SHA
    dump(OUT/'FROZEN-BEFORE.json',dict(files=files,records_per_role=84,native_records=84,new_actual_records=168,
        bindings=lock['bindings'],public_parameter_ids=lock['public_parameter_ids'],raw_source_sha256=RAW_SHA,
        no_plugin_DSP_or_reference_output_before_freeze=True,
        root_GO_required='frozen_before_sha256 +stages. actualH2requiresnative_lock_sha256; referencerequiresh2_receipt_sha256+nativepin. analysis/plotadditionalSCHEMApins.',
        complete_raw_primary_no_alignment_trim_normalization_fittedgain=True,
        purpose='Freshblackbox ColorEQ-like weighting/linearityverification; no sourcefit/coefficientextraction/algorithmchange.'))
    print(sha(OUT/'FROZEN-BEFORE.json'),flush=True)

if __name__=='__main__':
    assert len(sys.argv)==2 and sys.argv[1] in ['prepare','freeze']
    globals()[sys.argv[1]]()
