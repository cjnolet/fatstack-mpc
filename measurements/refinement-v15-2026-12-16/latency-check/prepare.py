#!/usr/bin/env python3
"""Fixed public stimulus/source preparation; no model, plugin or latency execution."""
from pathlib import Path
import hashlib,json,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
BASE=OUT.parents[2]
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
V14=BASE/'measurements/refinement-v14-2026-12-16/color-eq-lowlevel'
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
RATES=(44100,48000,96000)
BLOCKS=(64,127,128)
COLORS=(0.,.25,1.)
CASES=('C000','C0250','C1000')
AMPLITUDE=1/16
SIGNIFICANT_THRESHOLD=max(1e-12,AMPLITUDE*1e-7)

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for data in iter(lambda:stream.read(1<<20),b''):h.update(data)
    return h.hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(path,value):
    with Path(path).open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def verify(files):
    for path,digest in files.items():assert sha(path)==digest,path
def inventory(folder):return {str(p.resolve()):sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}

def prepare():
    import numpy as np
    from scipy.io import wavfile
    assert not (OUT/'INPUT-MANIFEST.json').exists() and not (OUT/'renders').exists()
    inputs=[];jobs=[];records=[]
    own=[];reference=[]
    output=float(np.float32(.8))
    for color,case in zip(COLORS,CASES):
        own.append(dict(name=case,parameters={'Output':output,'Fatness':0.,'Color':color,'Gain':.5},events=[]))
        reference.append(dict(name=case,parameters={'0':0.,'1':color,'2':.5},events=[]))
    ownpath=OUT/'own-plan.json';refpath=OUT/'reference-plan.json'
    dump(ownpath,dict(cases=own));dump(refpath,dict(cases=reference))
    for rate in RATES:
      for mode in ('warm','cold'):
        onset=2*rate+17 if mode=='warm' else 17
        # Exactly 2*Fs+31 samples AFTER the impulse sample.
        frames=onset+1+2*rate+31
        folder=OUT/'inputs'/f'{mode}-{rate}';folder.mkdir(parents=True,exist_ok=False)
        control=np.zeros((frames,2),np.float32)
        if mode=='warm':
            time=np.arange(frames,dtype=np.float64)/rate
            control[:,1]=(np.sin(2*np.pi*1000*time)/32).astype(np.float32)
        probe=control.copy();probe[onset,0]=np.float32(AMPLITUDE)
        assert probe[:onset].tobytes()==control[:onset].tobytes()
        assert np.count_nonzero(probe[:,0])==1 and np.count_nonzero(control[:,0])==0
        assert probe[:,1].tobytes()==control[:,1].tobytes()
        for filename,a in [('probe.wav',probe),('control.wav',control)]:
            path=folder/filename;wavfile.write(path,rate,a)
            reread_rate,reread=wavfile.read(path)
            assert reread_rate==rate and reread.dtype==np.float32 and reread.tobytes()==a.tobytes()
            inputs.append(dict(path=str(path),sha256=sha(path),raw_audio_sha256=hashlib.sha256(a.tobytes()).hexdigest(),
                rate=rate,mode=mode,frames=frames,onset=onset,probe=filename,
                peak_FS=float(np.max(np.abs(a))),same_right_words=True,prefix_words_equal=True))
        for block in BLOCKS:
            name=f'{mode}-{rate}-b{block}'
            job=dict(name=name,rate=rate,block=block,mode=mode,frames=frames,onset=onset,
                input=str(folder),own_plan=str(ownpath),reference_plan=str(refpath),
                probes=['probe.wav','control.wav'],cases=list(CASES))
            jobs.append(job)
            for color,case in zip(COLORS,CASES):
              for filename in job['probes']:
                key=f'{name}/{case}/{filename}'
                records.append({k:job[k] for k in ('rate','block','mode','frames','onset')}|
                    dict(key=key,job=name,case=case,color=color,input=str(folder/filename),
                        initial=[output,0.,color,.5],events=[],
                        outputs={role:str(OUT/'renders'/role/key) for role in ('native-h2','native-candidate','h2-arm64','reference')}))
    assert len(inputs)==12 and len(jobs)==18 and len(records)==108
    dump(OUT/'JOBS.json',dict(jobs=jobs,conditions=54,records_per_role=108))
    dump(OUT/'RECORDS.json',dict(records=records,count=108))
    dump(OUT/'INPUT-MANIFEST.json',dict(inputs=inputs,shared_WAVs=12,
        definition='Warm RIGHT sine1kHz amplitude1/32 from frame0, LEFT pulse1/16 at2Fs+17; cold both zero until LEFT pulse at17; controls omit only LEFT pulse;2Fs+31 samples after pulse.',
        no_normalization_or_randomness=True,no_DSP_model_plugin_prediction_or_measurement=True))
    print('Prepared12sharedWAVs/18jobs/54conditions/108outputs per role; no model/plugin execution.')

def freeze():
    assert not (OUT/'FROZEN-BEFORE.json').exists() and not (OUT/'renders').exists()
    assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==RAW_SHA
    lock=read(V14/'ARTIFACT-LOCK.json');verify(lock['pins'])
    files=inventory(OUT);files.update(lock['pins'])
    for path in [V14/'ARTIFACT-LOCK.json',V14/'FROZEN-BEFORE.json',
            CANONICAL/'plugins/Fatstack/src/Fatstack.cpp',CANONICAL/'desktop/OfflineRender.cpp',
            CANONICAL/'mpc-skin/plugins/Fatstack/src/Fatstack.cpp']:
        files[str(path)]=sha(path)
    dump(OUT/'FROZEN-BEFORE.json',dict(files=files,bindings=lock['bindings'],
        public_parameter_ids=lock['public_parameter_ids'],raw_source_sha256=RAW_SHA,
        conditions=54,records_per_role=108,shared_inputs=12,jobs=18,
        fixed_significant_onset_threshold_FS=SIGNIFICANT_THRESHOLD,
        no_DSP_model_plugin_execution_or_measurement_before_freeze=True,
        root_GO_required='frozen_before_sha256 and explicit stages; H2 pins native lock; reference pins H2 receipt. Optional candidate path+SHA must be explicitly bound in GO.',
        full_raw_original_positions_no_alignment_compensation_shift_padding_trim_fitted_gain=True))
    print(sha(OUT/'FROZEN-BEFORE.json'))

if __name__=='__main__':
    assert len(sys.argv)==2 and sys.argv[1] in ('prepare','freeze')
    globals()[sys.argv[1]]()
