#!/usr/bin/env python3
"""Prospective source/input preparation only. No model, compiler, plugin or output reader."""
from pathlib import Path
import hashlib,json,math,shutil,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;BASE=OUT.parents[2]
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
NATIVE_SOURCE=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
V14=BASE/'measurements/refinement-v14-2026-12-16/color-eq-lowlevel'
V16=OUT.parent;BROAD=V16/'current-corrector-broad-checks';CANDIDATE=V16/'current-corrector-runtime'
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
H1_SHA='0987871d4e063ea1161576e9294b57bf117b24c75259e1dd39632805569eeb19'
RATES=(44100,48000,96000)
COLORS=(0.,.09375,.1875,.34375,.6875,.9375)
FATNESS=(0.,.6875)
HISTORIES=('cold','silent-first')
SEED=160216;BLOCK=127
OUTPUT=.800000011920929
ROLES=('native-h2','native-h1','h2-arm64','h1-arm64','reference')

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for data in iter(lambda:stream.read(1<<20),b''):h.update(data)
    return h.hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(path,value):
    with Path(path).open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def inventory(folder):return {str(q.resolve()):sha(q) for q in sorted(Path(folder).rglob('*')) if q.is_file()}
def frames(rate,seconds):return int(math.floor(rate*seconds+.5))
def absence():
    paths=[BROAD/name for name in ('CANDIDATE-LOCK.json','OUTPUTS-FROZEN.json','RAW-RESULTS.json','TARGET-RESPONSE.json','renders/candidate')]
    paths += [OUT/'renders']
    result={str(q):not q.exists() for q in paths}
    assert all(result.values()),'Prospective input preparation must precede candidate audio/score artifacts.'
    return result

def body_input(rate):
    # Input synthesis only; these fixed choices precede candidate audio.
    import numpy as np
    n=frames(rate,2.4375);time=np.arange(n,dtype=np.float64)/rate
    rng=np.random.Generator(np.random.PCG64(np.random.SeedSequence([SEED,rate])))
    frequencies=np.geomspace(25.,17000.,48)
    phases=rng.uniform(-np.pi,np.pi,size=(2,48));weights=rng.uniform(.4,1.,size=(2,48))
    tones=np.zeros((n,2),np.float64)
    for ch in range(2):
        for j,hz in enumerate(frequencies):tones[:,ch]+=weights[ch,j]*np.sin(2*np.pi*hz*time+phases[ch,j])
    tones/=math.sqrt(48.)
    noise=rng.standard_normal((n,2))
    spectrum=np.fft.rfft(noise,axis=0);hz=np.fft.rfftfreq(n,1./rate)
    spectrum[(hz<25.)|(hz>17000.)]=0
    noise=np.fft.irfft(spectrum,n=n,axis=0)
    duration=n/rate;log_ratio=np.log(17000./25.)
    chirp_phase=2*np.pi*(25.*duration/log_ratio)*(np.exp(log_ratio*time/duration)-1.)
    mix=.55*tones+.22*noise+.23*np.column_stack((np.sin(chirp_phase+.21),np.sin(chirp_phase+1.17)))
    mix*= (.35+.65*np.sin(2*np.pi*1.71*time+.27)**2)[:,None]
    for j,start in enumerate((.031,.193,.487,.911,1.117,1.539,1.931,2.301)):
        first=frames(rate,start);count=min(frames(rate,.06),n-first)
        age=np.arange(count,dtype=np.float64)/rate
        burst=np.exp(-age/.012)*np.cos(2*np.pi*(93.+113*j)*age)
        mix[first:first+count,0]+=(-1. if j%2 else 1.)*.85*burst
        mix[first:first+count,1]+=(1. if j%2 else -1.)*.71*burst
    fade=np.minimum(1.,np.arange(n,dtype=np.float64)/frames(rate,.004))
    fade*=np.minimum(1.,(n-1-np.arange(n,dtype=np.float64))/frames(rate,.027))
    mix*=fade[:,None]
    maximum=float(np.max(np.abs(mix)));assert maximum>0
    scale=.18/maximum
    result=np.asarray(mix*scale,np.float32)
    # Fixed observable first input sample after input-only normalization.
    result[0]=np.asarray((.1,-.073),np.float32)
    result[-1]=0
    assert np.max(np.abs(result))<=np.float32(.18)
    assert np.all(result[-1].view(np.uint32)==0)
    return result,dict(body_frames=n,tail_frames=frames(rate,1.2),input_only_scale=scale,
        requested_peak_FS=.18,stored_float32_peak_FS=float(np.max(np.abs(result))),
        first_pulse_words=[int(v) for v in result[0].view(np.uint32)],
        body_audio_sha256=hashlib.sha256(result.tobytes()).hexdigest())

def main():
    import numpy as np
    from scipy.io import wavfile
    assert not (OUT/'INPUT-MANIFEST.json').exists()
    absent_before=absence()
    assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==sha(NATIVE_SOURCE/'model.cpp')==RAW_SHA
    assert sha(CANDIDATE/'current-corrector/model.cpp')==H1_SHA
    inputs=[];jobs=[];records=[]
    for rate in RATES:
      body,bodymeta=body_input(rate);tail=np.zeros((bodymeta['tail_frames'],2),np.float32)
      suffix=np.vstack((body,tail))
      for history in HISTORIES:
        onset=17 if history=='cold' else frames(rate,.837)+17
        name=f'r{rate}-{history}';folder=OUT/'inputs'/name;folder.mkdir(parents=True,exist_ok=False)
        a=np.vstack((np.zeros((onset,2),np.float32),suffix))
        assert np.all(a[:onset].view(np.uint32)==0) and a[onset:].tobytes()==suffix.tobytes()
        path=folder/'input.wav';wavfile.write(path,rate,a)
        rr,aa=wavfile.read(path);assert rr==rate and aa.dtype==np.float32 and aa.tobytes()==a.tobytes()
        events=[onset+frames(rate,.91),onset+frames(rate,1.12)]
        own=[];reference=[];cases=[]
        for fatness in FATNESS:
          for color in COLORS:
            case=f'F{int(round(fatness*10000)):04d}_C{int(round(color*100000)):05d}'
            op={'Output':OUTPUT,'Fatness':fatness,'Color':color,'Gain':.5}
            rp={'0':fatness,'1':color,'2':.5}
            oe=[dict(frame=events[0],parameters={'Color':0.}),dict(frame=events[1],parameters={'Color':color})]
            re=[dict(frame=events[0],parameters={'1':0.}),dict(frame=events[1],parameters={'1':color})]
            own.append(dict(name=case,parameters=op,events=oe));reference.append(dict(name=case,parameters=rp,events=re));cases.append(case)
            key=name+'/'+case+'/input.wav'
            records.append(dict(key=key,job=name,case=case,rate=rate,block=BLOCK,history=history,
                color=color,fatness=fatness,gain_normalized=.5,onset=onset,frames=len(a),input=str(path),
                initial=[OUTPUT,fatness,color,.5],event_frames=events,
                event_values=[[OUTPUT,fatness,0.,.5],[OUTPUT,fatness,color,.5]],
                outputs={role:str(OUT/'renders'/role/key) for role in ROLES}))
        ownpath=OUT/f'plan-own-{name}.json';refpath=OUT/f'plan-reference-{name}.json'
        dump(ownpath,dict(cases=own));dump(refpath,dict(cases=reference))
        jobs.append(dict(name=name,rate=rate,block=BLOCK,history=history,onset=onset,frames=len(a),
            body_end=onset+len(body),events=events,input=str(folder),probes=['input.wav'],cases=cases,
            own_plan=str(ownpath),reference_plan=str(refpath)))
        inputs.append(dict(path=str(path),sha256=sha(path),raw_audio_sha256=hashlib.sha256(a.tobytes()).hexdigest(),
            rate=rate,history=history,onset=onset,frames=len(a),channels=2,dtype='float32',
            literal_positive_zero_prefix_words=int(onset*2),body_tail_suffix_sha256=hashlib.sha256(suffix.tobytes()).hexdigest(),
            event_frames=events,**bodymeta))
    assert len(inputs)==6 and len(jobs)==6 and len(records)==72
    dump(OUT/'JOBS.json',dict(jobs=jobs,conditions=72,shared_inputs=6,records_per_role=72))
    dump(OUT/'RECORDS.json',dict(records=records,count=72))
    dump(OUT/'INPUT-MANIFEST.json',dict(inputs=inputs,seed=SEED,
        RNG='NumPy Generator(PCG64(SeedSequence([160216,rate])))',
        frame_rounding='floor(rate*seconds+0.5)',cold_silent_body_tail_words_exact=True,
        normalization='One fixed perrate INPUT-ONLY peak scale to.18 before overriding firstsample(.1,-.073); no output normalization.',
        waveform='48 log-spaced25..17000Hz random-phase tones,25..17000Hz FFT-bandlimited noise,logchirp25..17000Hz,8fixed decaying cosine transients,slowenvelopeandfixedfades;fixedfirstpulse. Transients/pulse are not claimed strictlybandlimited.',
        no_model_host_plugin_reference_compiler_or_output_measurement=True))
    lock=read(V14/'ARTIFACT-LOCK.json')
    pins=dict(lock['pins'])
    for path,digest in pins.items():assert sha(path)==digest
    for name in ['h2_bundle','reference_bundle']:pins.update(inventory(lock['bindings'][name]))
    copies=[];snapshot=OUT/'source-contract';snapshot.mkdir()
    for name in ['bridge.cpp','FastApproxMath.h','FloatGainMapping.h','LICENSE']:
        shutil.copy2(NATIVE_SOURCE/name,snapshot/name);copies.append((NATIVE_SOURCE/name,snapshot/name))
    shutil.copytree(NATIVE_SOURCE/'framework',snapshot/'framework')
    copies.extend((NATIVE_SOURCE/'framework'/q.relative_to(snapshot/'framework'),q)
        for q in sorted((snapshot/'framework').rglob('*')) if q.is_file())
    for original,destination in copies:
        assert sha(original)==sha(destination);pins[str(original)]=sha(original)
    for q in [CANONICAL/'plugins/Fatstack/src/Fatstack.cpp',CANDIDATE/'current-corrector/model.cpp',
              CANDIDATE/'SOURCE-PREPARATION.json',CANDIDATE/'SOURCE-DIFF.patch',V14/'ARTIFACT-LOCK.json']:
        pins[str(q)]=sha(q)
    runtime=read(BASE/'measurements/refinement-v15-2026-12-16/closeout/RUNTIME-BASELINE.json')
    assert len(runtime['unchanged_runtime_files'])==57
    for row in runtime['unchanged_runtime_files']:
        q=CANONICAL/row['path'];assert sha(q)==row['sha256'];pins[str(q)]=sha(q)
    dump(OUT/'ARTIFACT-LOCK.json',dict(bindings=lock['bindings'],public_parameter_ids=lock['public_parameter_ids'],
        candidate_raw_source=str(CANDIDATE/'current-corrector/model.cpp'),candidate_raw_source_sha256=H1_SHA,
        candidate_native_expected=str(CANDIDATE/'current-corrector/render.dylib'),
        candidate_actual_VST3_bundle_and_build_receipt='Mandatory exact RootGO binding after broad/local pass; not yet built here.',
        candidate_broad_lock=str(BROAD/'CANDIDATE-LOCK.json'),pins=pins,
        same_H1_source_and_native_binary_SHA_as_successful_broad_local_tests_required=True))
    absent_after=absence()
    dump(OUT/'SOURCE-PREPARATION.json',dict(status='FRESH_INPUTS_PLANS_PREPARED_BEFORE_ANY_CANDIDATE_AUDIO_NO_EVALUATION',
        conditions=72,shared_input_WAVs=6,created_from_fixed_Root_design_before_candidate_audio=True,
        bounded_candidate_output_absence_before=absent_before,bounded_candidate_output_absence_after=absent_after,
        input_and_plan_files={str(q):sha(q) for q in sorted(OUT.glob('*.json'))}|
            {str(q):sha(q) for q in sorted((OUT/'inputs').rglob('*.wav'))},
        copies=[dict(original=str(a),destination=str(b),sha256=sha(b)) for a,b in copies],
        no_output_waveform_read_no_DSP_model_host_plugin_compile_or_math_measurement=True,
        no_reserved_067_or32offgrid_data_read=True,no_production_Git_index_UI_device_install_restart_change=True))
    print('Prepared6genuinelyfreshinputWAVs/72conditions perrole; no output/model/host/plugin execution.')

if __name__=='__main__':main()
