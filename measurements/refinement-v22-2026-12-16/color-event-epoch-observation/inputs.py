"""Fixed V17 guard recipe and compact phase inputs; Root inputs GO required."""
from pathlib import Path
import hashlib
import prepare as p

def prepare_inputs():
    refs=p.read(p.OUT/'REFERENCES.json')
    assert not(p.OUT/'inputs').exists()
    import numpy as np
    from scipy.io import wavfile
    import scalar_math as sm
    controls=sm.synthetic();assert controls['all_pass']is True
    old=refs['old_V17_zero_input'];assert p.sha(old['path'])==old['sha256']
    rate,saved=wavfile.read(old['path'])
    assert rate==p.RATE and saved.dtype==np.float32 and saved.shape==(old['frames'],2)
    t=np.arange(p.FRAMES,dtype=np.float64)/p.RATE
    amplitude=np.where(np.arange(p.FRAMES)<p.PRIME,.03125,9.8e-6)
    right=(amplitude*np.sin(2*np.pi*117.04457092285156*t+.37)).astype(np.float32)
    assert right[:old['frames']].tobytes()==np.ascontiguousarray(saved[:,1]).tobytes()
    manifest=[];raw={}
    for phase,step in [('phase0',p.STEP),('phase13',p.STEP13)]:
        folder=p.OUT/'inputs'/phase;folder.mkdir(parents=True,exist_ok=False)
        for probe in p.PROBES:
            age=None if probe=='zero.wav'else -1 if probe=='age-minus1.wav'else int(probe[4:9]);pulse=None if age is None else step+age
            a=np.zeros((p.FRAMES,2),np.float32);a[:,1]=right
            if pulse is not None:a[pulse,0]=np.float32(p.AMPLITUDE)
            assert np.flatnonzero(a[:,0]).tolist()==([]if pulse is None else[pulse])
            assert float(np.max(np.abs(a[p.PRIME:])))<p.THRESHOLD
            path=folder/probe;wavfile.write(path,p.RATE,a)
            rr,aa=wavfile.read(path);assert rr==p.RATE and aa.dtype==np.float32 and aa.tobytes()==a.tobytes()
            digest=hashlib.sha256(a.tobytes()).hexdigest();raw[(phase,pulse)]=digest
            manifest.append(dict(path=str(path),sha256=p.sha(path),raw_audio_sha256=digest,phase=phase,event_frame=step,age=age,pulse_frame=pulse,frames=p.FRAMES,rate=p.RATE))
    assert raw[('phase0',None)]==raw[('phase13',None)]
    shared=[]
    for (phase,pulse),digest in raw.items():
        if phase=='phase0'and pulse is not None and('phase13',pulse)in raw:
            assert digest==raw[('phase13',pulse)]
            shared.append(dict(pulse_frame=pulse,complete_input_words_equal=True,raw_audio_sha256=digest))
    for block in(p.BLOCK,):
        calls=p.calls(block);chunks=p.chunks(block)
        assert calls[0]['begin']==0 and calls[-1]['end']==p.FRAMES
        assert all(0<c['end']-c['begin']<=block for c in calls)and all(0<end-begin<=64 for begin,end,_ in chunks)
        assert all(any(c['begin']==event for c in calls)for event in(p.NOOP,p.STEP,p.STEP13))
        for step in(p.STEP,p.STEP13):assert all(sum(begin<=step+age<end for begin,end,_ in chunks)==1 for age in p.AGES)
    p.dump(p.OUT/'INPUT-MANIFEST.json',dict(inputs=manifest,shared_absolute_input_controls=shared,old_V17_guard_control=old,old_guard_prefix_words_exact=True,scalar_synthetic_controls=controls,all_pass=True,no_DSP_plugin_host_execution=True))
    return dict(all_pass=True,shared_inputs=44,records_per_role=p.COUNT,files=p.inventory(p.OUT/'inputs')|{str(p.OUT/'INPUT-MANIFEST.json'):p.sha(p.OUT/'INPUT-MANIFEST.json')},source_lock_sha256=p.sha(p.OUT/'SOURCE-LOCK.json'),source_freeze_sha256=p.sha(p.OUT/'FROZEN-BEFORE.json'))
