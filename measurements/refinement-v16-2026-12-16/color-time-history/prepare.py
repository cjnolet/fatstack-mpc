#!/usr/bin/env python3
"""Source/input preparation only. No DSP, plugin, prediction or analysis runs here."""
from pathlib import Path
import argparse, hashlib, json, shutil, sys
sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
BASE = OUT.parents[2]
CANONICAL = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
V12 = BASE/'measurements/refinement-v12-2026-12-16/color25-direct-ftz'
V14 = BASE/'measurements/refinement-v14-2026-12-16/color-eq-lowlevel'
V15 = BASE/'measurements/refinement-v15-2026-12-16'
NATIVE_SOURCE = BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
RAW_SHA = '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
RATE, BLOCK, PRIME, NOOP = 96000, 128, 24000, 168000
EARLY, LATE, LENGTH, EXTRA = 240000, 432000, 16384, 37
FRAMES = LATE + LENGTH + EXTRA
AMPLITUDE = 2.**-17
GAIN = 0.3327597677707672
GAIN_WORD = 1051352957
OUTPUT = 0.800000011920929
THRESHOLD = float.fromhex('0x1.4f8bp-17')
PROBES = ('zero.wav', 'early.wav', 'late.wav', 'both.wav')
REPEATS = ('repeat-a', 'repeat-b')
ROLES = ('native-h2', 'h2-arm64', 'reference')

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for data in iter(lambda:stream.read(1<<20), b''): h.update(data)
    return h.hexdigest()
def read(path): return json.loads(Path(path).read_text())
def dump(path, value):
    with Path(path).open('x') as stream: stream.write(json.dumps(value, indent=2, allow_nan=False)+'\n')
def verify(files):
    for path, digest in files.items():
        if sha(path)!=digest: raise RuntimeError('Pinned file changed: '+path)
def inventory(folder): return {str(p.resolve()):sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}
def records(): return read(OUT/'RECORDS.json')['records']
def jobs(): return read(OUT/'JOBS.json')['jobs']
def calls():
    offset=number=0; result=[]
    while offset<FRAMES:
        end=min(offset+BLOCK, FRAMES)
        if offset<NOOP<end: end=NOOP
        result.append(dict(begin=offset, end=end, index=number, observed_floor_sign=-1 if number%2==0 else 1))
        offset=end; number+=1
    return result

def prepare():
    import numpy as np
    from scipy.io import wavfile
    assert not (OUT/'INPUT-MANIFEST.json').exists() and not (OUT/'renders').exists()
    assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==sha(NATIVE_SOURCE/'model.cpp')==RAW_SHA
    old=read(V12/'JOBS.json')['jobs'][0]
    assert old['name']=='main-cold' and old['onset']==EARLY and old['frames']==256421
    oldfreeze=read(V12/'FROZEN-BEFORE.json')['files']
    oldinput=Path(old['input'])/'zero.wav'
    assert sha(oldinput)==oldfreeze[str(oldinput)]
    oldrate, oldzero=wavfile.read(oldinput)
    assert oldrate==RATE and oldzero.dtype==np.float32 and oldzero.shape==(256421,2)
    t=np.arange(FRAMES,dtype=np.float64)/RATE
    amp=np.where(np.arange(FRAMES)<PRIME, .03125, 9.8e-6)
    right=(amp*np.sin(2*np.pi*117.04457092285156*t+.37)).astype(np.float32)
    assert right[:len(oldzero)].tobytes()==np.ascontiguousarray(oldzero[:,1]).tobytes()
    assert np.all(oldzero[:,0].view(np.uint32)==0)
    assert int(np.float32(GAIN).view(np.uint32))==GAIN_WORD
    folder=OUT/'inputs'; folder.mkdir(exist_ok=False)
    manifest=[]
    for name in PROBES:
        a=np.zeros((FRAMES,2),np.float32); a[:,1]=right
        at=[]
        if name in ('early.wav','both.wav'): a[EARLY,0]=np.float32(AMPLITUDE);at.append(EARLY)
        if name in ('late.wav','both.wav'): a[LATE,0]=np.float32(AMPLITUDE);at.append(LATE)
        assert np.flatnonzero(a[:,0]).tolist()==at
        assert np.max(np.abs(a[PRIME:]))<THRESHOLD
        path=folder/name; wavfile.write(path,RATE,a)
        rr, again=wavfile.read(path)
        assert rr==RATE and again.dtype==np.float32 and again.tobytes()==a.tobytes()
        if name in ('zero.wav','early.wav'):
            previous=Path(old['input'])/('zero.wav' if name=='zero.wav' else 'positive_full.wav')
            assert sha(previous)==oldfreeze[str(previous)]
            _, olda=wavfile.read(previous)
            assert a[:len(olda)].tobytes()==olda.tobytes()
        manifest.append(dict(path=str(path),sha256=sha(path),raw_audio_sha256=hashlib.sha256(a.tobytes()).hexdigest(),
            frames=FRAMES,rate=RATE,channels=2,format='float32',left_pulse_frames=at,
            pulse_amplitude=AMPLITUDE,right_raw_sha256=hashlib.sha256(np.ascontiguousarray(a[:,1]).tobytes()).hexdigest()))
    own=dict(name='quarter',parameters={'Output':OUTPUT,'Fatness':0.,'Color':.25,'Gain':GAIN},
             events=[dict(frame=NOOP,parameters={'Gain':GAIN})])
    ref=dict(name='quarter',parameters={'0':0.,'1':.25,'2':GAIN},
             events=[dict(frame=NOOP,parameters={'2':GAIN})])
    dump(OUT/'own-plan.json',dict(cases=[own]));dump(OUT/'reference-plan.json',dict(cases=[ref]))
    js=[];rs=[]
    for repeat in REPEATS:
        job=dict(name=repeat,rate=RATE,block=BLOCK,frames=FRAMES,input=str(folder),probes=list(PROBES),
            own_plan=str(OUT/'own-plan.json'),reference_plan=str(OUT/'reference-plan.json'),
            initial=[OUTPUT,0.,.25,GAIN],event_frames=[NOOP],event_values=[[OUTPUT,0.,.25,GAIN]])
        js.append(job)
        for probe in PROBES:
            key=repeat+'/quarter/'+probe
            rs.append(dict(key=key,job=repeat,probe=probe,input=str(folder/probe),rate=RATE,block=BLOCK,frames=FRAMES,
                outputs={role:str(OUT/'renders'/role/key) for role in ROLES}))
    dump(OUT/'JOBS.json',dict(jobs=js,conditions=4,repeats=2,records_per_role=8))
    dump(OUT/'RECORDS.json',dict(records=rs,count=8))
    dump(OUT/'INPUT-MANIFEST.json',dict(inputs=manifest,source_V12_freeze_sha256=sha(V12/'FROZEN-BEFORE.json'),
        old_zero_input=str(oldinput),old_zero_input_sha256=sha(oldinput),
        old_first_256421_words_retained_for_zero_and_early=True,shared_right_words=True,
        independent_repeat_jobs_share_the_same_exact_input_paths=True,
        generated_input_checks_only_no_output_measurement=True))
    spans=calls()
    dump(OUT/'CALL-TIMELINE.json',dict(calls=spans,event=NOOP,early=EARLY,late=LATE,
        clock_description='Observed floor parity only; no private phase/state assertion.',
        early_call=[s for s in spans if s['begin']<=EARLY<s['end']][0],
        late_call=[s for s in spans if s['begin']<=LATE<s['end']][0]))
    lock=read(V14/'ARTIFACT-LOCK.json'); verify(lock['pins'])
    pins=dict(lock['pins'])
    for name in ('reference_bundle','h2_bundle'):
        pins.update(inventory(lock['bindings'][name]))
    pins.update(inventory(NATIVE_SOURCE/'framework'))
    for name in ('model.cpp','bridge.cpp','FastApproxMath.h','FloatGainMapping.h','LICENSE'):
        pins[str(NATIVE_SOURCE/name)]=sha(NATIVE_SOURCE/name)
    baseline=read(V15/'closeout/RUNTIME-BASELINE.json')
    assert len(baseline['unchanged_runtime_files'])==57
    for item in baseline['unchanged_runtime_files']:
        path=CANONICAL/item['path']; assert sha(path)==item['sha256'];pins[str(path)]=sha(path)
    for path in (V12/'FROZEN-BEFORE.json',V12/'PROTOCOL.json',V12/'JOBS.json',V12/'driver.py',
                 V12/'predicates.py',V14/'ARTIFACT-LOCK.json',V15/'exact-color-tdf2/NEXT-STEPS.md',
                 V15/'exact-color-tdf2/FINAL-RECEIPT.json',V15/'closeout/RUNTIME-BASELINE.json'):
        pins[str(path)]=sha(path)
    for item in manifest: pins[item['path']]=item['sha256']
    dump(OUT/'ARTIFACT-LOCK.json',dict(bindings=lock['bindings'],public_parameter_ids=lock['public_parameter_ids'],
        pins=pins,raw_source_sha256=RAW_SHA,canonical_head_context='b2138cb',
        canonical_head_context_is_not_a_runtime_rebuild_claim=True,
        existing_native_model_reused_without_build=True))
    snap=OUT/'source-snapshot';snap.mkdir()
    for name in ('model.cpp','bridge.cpp','FastApproxMath.h','FloatGainMapping.h','LICENSE'):
        shutil.copy2(NATIVE_SOURCE/name,snap/name)
    shutil.copytree(NATIVE_SOURCE/'framework',snap/'framework')
    dump(OUT/'PREPARATION.json',dict(input_WAVs=4,records_per_role=8,
        no_DSP_native_model_plugin_reference_build_or_output_measurement=True,
        prior_experiments_unchanged=True,production_Git_UI_device_untouched=True))
    print('Prepared 4 source-input WAVs and 2 independent repeat jobs; no model/plugin execution.')

def freeze():
    assert not (OUT/'FROZEN-BEFORE.json').exists() and not (OUT/'renders').exists()
    lock=read(OUT/'ARTIFACT-LOCK.json'); verify(lock['pins'])
    protocol=read(OUT/'PROTOCOL.json')
    assert protocol['review_complete_before_freeze'] is True
    assert protocol['conditions']==4 and protocol['repeats']==2
    files=inventory(OUT);files.update(lock['pins'])
    verify(protocol['method_review_files']);files.update(protocol['method_review_files'])
    dump(OUT/'FROZEN-BEFORE.json',dict(files=files,bindings=lock['bindings'],
        public_parameter_ids=lock['public_parameter_ids'],raw_source_sha256=RAW_SHA,
        conditions=4,repeats=2,records_per_role=8,
        no_model_plugin_or_output_analysis_before_freeze=True,
        stage_GO_requires_freeze_review_and_prior_stage_receipt_hashes=True,
        all57runtime_pins_preserved=True))
    print(sha(OUT/'FROZEN-BEFORE.json'))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('prepare','freeze'))
    globals()[parser.parse_args().stage]()
