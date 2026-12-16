#!/usr/bin/env python3
"""Fixed V17 source/input preparation; no output/model/compiler/host execution."""
from pathlib import Path
import argparse,hashlib,json,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;BASE=OUT.parents[2]
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
V12=BASE/'measurements/refinement-v12-2026-12-16'
V14=BASE/'measurements/refinement-v14-2026-12-16/color-eq-lowlevel'
V16=BASE/'measurements/refinement-v16-2026-12-16'
OLD=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
RATE=96000;BLOCKS=(64,127,128);REPEATS=('repeat-a','repeat-b')
PRIME=24000;NOOP=168000;STEP=240000;RESPONSE=4096;EXTRA=37
AGES=(-1,)+tuple(range(128))+(128,129,255,256,257,511,512,1023,1024,2047,2048,4095,4096,8191,8192,16383,16384,32767)
FRAMES=STEP+32767+RESPONSE+EXTRA
AMPLITUDE=2.**-17;OUTPUT=.800000011920929
SCALARS=(('quarter',.25,.3327597677707672,1051352957,19),('eighth',.125,.2491404414176941,1048518316,20))
PROBES=('zero.wav',)+tuple('age-minus1.wav' if age==-1 else f'age-{age:05d}.wav' for age in AGES)
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
THRESHOLD=float.fromhex('0x1.4f8bp-17')
SIGNIFICANT_THRESHOLD=1e-12
ROLES=('native-h0','h0-arm64','reference')
OPTIONAL_ROLE='native-negative-control'
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for b in iter(lambda:stream.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(path,x):
    with Path(path).open('x') as stream:stream.write(json.dumps(x,indent=2,allow_nan=False)+'\n')
def verify(files):
    for path,digest in files.items():assert sha(path)==digest,path
def inventory(folder):return {str(q.resolve()):sha(q) for q in sorted(Path(folder).rglob('*')) if q.is_file()}
def jobs():return read(OUT/'JOBS.json')['jobs']
def records():return read(OUT/'RECORDS.json')['records']
def calls(block):
    offset=number=0;spans=[]
    while offset<FRAMES:
        end=min(offset+block,FRAMES)
        for event in (NOOP,STEP):
            if offset<event<end:end=event
        spans.append(dict(begin=offset,end=end,index=number))
        offset=end;number+=1
    return spans
def chunks(block):
    return [(begin,min(begin+64,c['end']),c['index']) for c in calls(block)
            for begin in range(c['begin'],c['end'],64)]

def prepare():
    import numpy as np
    from scipy.io import wavfile
    assert not (OUT/'INPUT-MANIFEST.json').exists() and not (OUT/'renders').exists()
    assert len(AGES)==147 and len(set(AGES))==147 and len(PROBES)==148 and FRAMES==276900
    assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==sha(OLD/'model.cpp')==RAW_SHA
    previous=read(V12/'color25-direct-ftz/JOBS.json')['jobs'][0]
    oldzero=Path(previous['input'])/'zero.wav'
    oldpins=read(V12/'color25-direct-ftz/FROZEN-BEFORE.json')['files']
    assert sha(oldzero)==oldpins[str(oldzero)]
    oldrate,old=wavfile.read(oldzero)
    assert oldrate==RATE and old.dtype==np.float32 and old.shape==(256421,2)
    t=np.arange(FRAMES,dtype=np.float64)/RATE
    amplitude=np.where(np.arange(FRAMES)<PRIME,.03125,9.8e-6)
    right=(amplitude*np.sin(2*np.pi*117.04457092285156*t+.37)).astype(np.float32)
    assert right[:len(old)].tobytes()==np.ascontiguousarray(old[:,1]).tobytes()
    folder=OUT/'inputs';folder.mkdir(exist_ok=False);inputs=[]
    for probe in PROBES:
        age=None if probe=='zero.wav' else -1 if probe=='age-minus1.wav' else int(probe[4:9])
        pulse=None if age is None else STEP+age
        x=np.zeros((FRAMES,2),np.float32);x[:,1]=right
        if pulse is not None:x[pulse,0]=np.float32(AMPLITUDE)
        assert np.flatnonzero(x[:,0]).tolist()==([] if pulse is None else [pulse])
        assert float(np.max(np.abs(x[PRIME:])))<THRESHOLD
        path=folder/probe;wavfile.write(path,RATE,x)
        rr,aa=wavfile.read(path);assert rr==RATE and aa.dtype==np.float32 and aa.tobytes()==x.tobytes()
        inputs.append(dict(path=str(path),sha256=sha(path),raw_audio_sha256=hashlib.sha256(x.tobytes()).hexdigest(),
            frames=FRAMES,rate=RATE,channels=2,dtype='float32',age=age,pulse_frame=pulse,
            response_end_exclusive=None if pulse is None else pulse+RESPONSE,
            fixed_extra_tail_end_exclusive=None if pulse is None else pulse+RESPONSE+EXTRA))
    own=[];reference=[];native=[]
    for name,gain,norm,word,shift in SCALARS:
        assert int(np.float32(norm).view(np.uint32))==word
        own.append(dict(name=name,parameters={'Output':OUTPUT,'Fatness':0.,'Color':.25,'Gain':norm},events=[
            dict(frame=NOOP,parameters={'Gain':norm}),dict(frame=STEP,parameters={'Color':1.})]))
        reference.append(dict(name=name,parameters={'0':0.,'1':.25,'2':norm},events=[
            dict(frame=NOOP,parameters={'2':norm}),dict(frame=STEP,parameters={'1':1.})]))
        native.append(dict(case=name,initial=[OUTPUT,0.,.25,norm],event_frames=[NOOP,STEP],
            event_values=[[OUTPUT,0.,.25,norm],[OUTPUT,0.,1.,norm]],proxy_power2_shift=shift))
    dump(OUT/'own-plan.json',dict(cases=own));dump(OUT/'reference-plan.json',dict(cases=reference))
    js=[];rs=[]
    for block in BLOCKS:
      for repeat in REPEATS:
        name=f'b{block:03d}-{repeat}'
        job=dict(name=name,block=block,repeat=repeat,rate=RATE,frames=FRAMES,input=str(folder),
            probes=list(PROBES),own_plan=str(OUT/'own-plan.json'),reference_plan=str(OUT/'reference-plan.json'),native_calls=native)
        js.append(job)
        for scalar,gain,norm,word,shift in SCALARS:
          for item in inputs:
            probe=Path(item['path']).name;key=name+'/'+scalar+'/'+probe
            rs.append(dict(key=key,job=name,repeat=repeat,block=block,rate=RATE,frames=FRAMES,scalar=scalar,
                probe=probe,age=item['age'],pulse_frame=item['pulse_frame'],input=item['path'],proxy_power2_shift=shift,
                outputs={role:str(OUT/'renders'/role/key) for role in ROLES+(OPTIONAL_ROLE,)}))
    assert len(js)==6 and len(rs)==1776
    dump(OUT/'JOBS.json',dict(jobs=js,shared_inputs=148,conditions_per_role=1776))
    dump(OUT/'RECORDS.json',dict(records=rs,count=1776))
    dump(OUT/'INPUT-MANIFEST.json',dict(inputs=inputs,old_zero_input=str(oldzero),old_zero_input_sha256=sha(oldzero),
        old_first256421right_words_exact=True,common_right_raw_sha256=hashlib.sha256(right.tobytes()).hexdigest(),
        frames=FRAMES,end_semantics='EOF=240000+32767+4096+37 exclusive;4096 includespulseframe;37extraafterresponse. AllfilesretainfullsameEOF.',
        no_output_model_host_plugin_or_math_measurement=True))
    dump(OUT/'CALL-TIMELINE.json',dict(blocks={str(block):calls(block) for block in BLOCKS},
        events=[NOOP,STEP],chunk_rule='Eachactualcallbacksplitinto<=64frames; neverassumeglobal64phaseforblock127.'))
    lock=read(V14/'ARTIFACT-LOCK.json');verify(lock['pins']);pins=dict(lock['pins'])
    for name in ['reference_bundle','h2_bundle']:pins.update(inventory(lock['bindings'][name]))
    pins.update(inventory(OLD/'framework'))
    for name in ['model.cpp','bridge.cpp','FastApproxMath.h','FloatGainMapping.h','LICENSE']:
        pins[str(OLD/name)]=sha(OLD/name)
    for q in [V12/'color25-direct-ftz/FROZEN-BEFORE.json',V12/'color25-direct-ftz/PROTOCOL.json',oldzero,
        V12/'color25-ftz-math/ftz_math.py',V12/'color25-instrument/instrument_math.py']:
        pins[str(q)]=sha(q)
    runtime=read(BASE/'measurements/refinement-v15-2026-12-16/closeout/RUNTIME-BASELINE.json')
    assert len(runtime['unchanged_runtime_files'])==57
    for item in runtime['unchanged_runtime_files']:
        q=CANONICAL/item['path'];assert sha(q)==item['sha256'];pins[str(q)]=sha(q)
    dump(OUT/'ARTIFACT-LOCK.json',dict(bindings=lock['bindings'],public_parameter_ids=lock['public_parameter_ids'],
        pins=pins,canonical_raw_source_sha256=RAW_SHA,reused_license=str(OLD/'LICENSE'),
        reused_framework_notices=str(OLD/'framework/LICENSE'),no_gratuitous_source_framework_copies=True,
        optional_negative_control='OnlyRootGOmaypinarchivedfailedH1nativebinary+compile/sourceprovenance;nevernewvariantoractualH1build.'))
    dump(OUT/'PREPARATION.json',dict(status='SOURCE_INPUT_ONLY_NO_DSP_OR_OUTPUT_EXECUTION',shared_inputs=148,
        ages=147,conditions_per_role=1776,all57runtime_files_unchanged=True,
        raw209_canonical_used_never_stale_staging=True,prior_experiments_unchanged=True,
        no_model_math_compiler_host_plugin_render_or_reference_measurement=True,
        no_Git_index_UI_device_install_restart_or_publication_change=True))
    print('Prepared148sharedinputs/1776conditions perrole; no DSP, host, plugin or output measurements.')

def freeze():
    assert not (OUT/'FROZEN-BEFORE.json').exists() and not (OUT/'renders').exists()
    protocol=read(OUT/'PROTOCOL.json');assert protocol['independent_method_source_review_complete'] is True
    artifact=read(OUT/'ARTIFACT-LOCK.json');verify(artifact['pins']);pins=inventory(OUT);pins.update(artifact['pins'])
    verify(protocol['independent_review_files']);pins.update(protocol['independent_review_files'])
    questions=OUT.parent/'QUESTIONS-BEFORE-OUTPUT.md'
    assert sha(questions)=='7fe397260c2c53aadef10f6377be1399f1464293c874760abf5674ea87e61c2a'
    pins[str(questions)]=sha(questions)
    dump(OUT/'FROZEN-BEFORE.json',dict(status='SOURCE_INPUT_PLAN_EXECUTOR_FROZEN_BEFORE_ANY_MATH_DSP_OR_OUTPUT',
        files=pins,bindings=artifact['bindings'],public_parameter_ids=artifact['public_parameter_ids'],
        canonical_raw_source_sha256=RAW_SHA,records_per_role=1776,shared_inputs=148,
        root_stage_GO_required=True,no_native_plugin_or_math_execution_before_freeze=True))
    print(sha(OUT/'FROZEN-BEFORE.json'))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('prepare','freeze'));args=parser.parse_args()
    globals()[args.stage]()
