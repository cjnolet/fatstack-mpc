"""Inputs and complete waveform observations. Called only after stage GO."""
from pathlib import Path
import prepare as p

def load(path):
    import numpy as np
    from scipy.io import wavfile
    rate, a = wavfile.read(path)
    assert rate == p.RATE and a.dtype == np.float32 and a.shape == (p.FRAMES,2) and np.isfinite(a).all(), str(path)
    return np.ascontiguousarray(a)

def output(role, context, repeat, color):
    return p.OUT/'renders'/role/(context+'-'+repeat+'-'+color)/color/'zero.wav'
def windows(): return {'conditioning':(0,p.ONSET), 'middle_interval':(p.ONSET,p.END), 'tail':(p.END,p.FRAMES)}

def metric(a,b):
    import numpy as np
    assert a.dtype == b.dtype == np.float32 and a.shape == b.shape and a.size
    d=a.astype(np.float64)-b.astype(np.float64); v=np.abs(d); u,w=a.view(np.uint32),b.view(np.uint32)
    rms=float(np.sqrt(np.mean(d*d))); rr=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    ur=np.where(u&0x80000000,~u,u^0x80000000).astype(np.int64)
    wr=np.where(w&0x80000000,~w,w^0x80000000).astype(np.int64)
    return dict(samples=int(a.size),max_FS=float(np.max(v)),RMS_FS=rms,reference_RMS_FS=rr,
        relative_RMS=rms/rr if rr else (0. if rms==0 else None),relative_RMS_undefined=not rr and bool(rms),
        exact_words=int(np.count_nonzero(u==w)),byte_exact=a.tobytes()==b.tobytes(),
        maximum_ordered_Float_distance_including_zeros=int(np.max(np.abs(ur-wr))),count_above_1e_6=int(np.count_nonzero(v>1e-6)))

def comparisons(a,b):
    return dict(complete=metric(a,b),per_channel=[metric(a[:,c],b[:,c]) for c in (0,1)],
        fixed_windows={name:dict(stereo=metric(a[lo:hi],b[lo:hi]),per_channel=[metric(a[lo:hi,c],b[lo:hi,c]) for c in (0,1)]) for name,(lo,hi) in windows().items()})

def inputs():
    import numpy as np
    from scipy.io import wavfile
    adopted=p.read(p.OUT/'CACHE-CONTROLS.json')['input_A']
    assert p.sha(adopted['path'])==adopted['sha256']
    original=load(adopted['path']);assert np.all(original[:,0].view(np.uint32)==0)
    expected=np.where((np.arange(p.FRAMES,dtype=np.int64)//96)%2==0,2.**-6,-2.**-6).astype(np.float32)
    assert original[:,1].tobytes()==expected.tobytes()
    folder=p.OUT/'inputs'/'half97';folder.mkdir(parents=True,exist_ok=False)
    a=np.zeros((p.FRAMES,2),np.float32)
    a[:,1]=np.where((np.arange(p.FRAMES,dtype=np.int64)//97)%2==0,2.**-6,-2.**-6).astype(np.float32)
    path=folder/'zero.wav';wavfile.write(path,p.RATE,a);assert load(path).tobytes()==a.tobytes()
    assert np.all(a[:,0].view(np.uint32)==0) and np.array_equal(np.abs(a[:,1]),np.abs(original[:,1]))
    assert all(j['input']==str(folder) for j in p.jobs() if j['context'] in ('B','C'))
    p.dump(p.OUT/'INPUT-MANIFEST.json',dict(inputs=[adopted,dict(path=str(path),sha256=p.sha(path))],frames=p.FRAMES,rate=p.RATE,
        LEFT_all_literal_positive_zero=True,RIGHT_magnitudes_identical_only_signed_edges_changed=True,B_C_inputs_same_path_and_words=True,
        callback_blocks={'A':128,'B':128,'C':64},all_global32_and64_cuts_and_EOF37_shared=True,all_pass=True,no_DSP_or_host_execution=True))
    return dict(**p.bindings(),all_pass=True,shared_inputs=2,records_per_role=12,
        files={adopted['path']:adopted['sha256']}|p.inventory(p.OUT/'inputs')|{str(p.OUT/'INPUT-MANIFEST.json'):p.sha(p.OUT/'INPUT-MANIFEST.json')})

def describe(a):
    import numpy as np
    assert np.isfinite(a).all()
    return dict(samples=int(a.size),peak_FS=float(np.max(np.abs(a))),RMS_FS=float(np.sqrt(np.mean(a.astype(np.float64)**2))),numeric_nonzero=int(np.count_nonzero(a)))

def first(mask):
    import numpy as np
    positions=np.flatnonzero(mask);return int(positions[0]) if len(positions) else None

def activity(a):
    import numpy as np
    rows=[];quiet=longest=0
    # Public output witnesses only: never certify a private pre-Gain activity state.
    for lo in range(0,p.FRAMES,64):
        hi=min(lo+64,p.FRAMES);pooled=float(np.max(np.abs(a[lo:hi])));right=float(np.max(np.abs(a[lo:hi,1])))
        hot=pooled>p.PUBLIC_ACTIVITY_BOUNDARY;quiet=0 if hot else quiet+hi-lo;longest=max(longest,quiet)
        rows.append(dict(begin=lo,end=hi,pooled_peak_FS=pooled,RIGHT_peak_FS=right,public_pooled_above_boundary=hot))
    return dict(chunks=rows,longest_public_output_quiet_frames=longest,boundary_FS=p.PUBLIC_ACTIVITY_BOUNDARY,
        not_a_private_stage_gate_or_pre_gain_certificate=True)

def technical_controls(role):
    import numpy as np
    folder=p.OUT/'controls'/role;folder.mkdir(parents=True,exist_ok=False)
    repeats=[];observations=[]
    for context in p.CONTEXTS:
        for color,_ in p.COLORS:
            a=load(output(role,context,'repeat-a',color));b=load(output(role,context,'repeat-b',color))
            repeats.append(dict(context=context,color=color,**comparisons(a,b)))
            for repeat,v in [('repeat-a',a),('repeat-b',b)]:
                left=v[:,0];activity_path=folder/(context+'-'+repeat+'-'+color+'-activity.json')
                p.dump(activity_path,activity(v))
                observations.append(dict(context=context,repeat=repeat,color=color,complete=describe(v),per_channel=[describe(v[:,c]) for c in (0,1)],
                    fixed_windows={name:[describe(v[lo:hi,c]) for c in (0,1)] for name,(lo,hi) in windows().items()},
                    first_LEFT16_words=[f'{int(x.view(np.uint32)):08x}' for x in left[:16]],last_LEFT16_words=[f'{int(x.view(np.uint32)):08x}' for x in left[-16:]],
                    raw_first_numeric_nonzero=[first(v[:,c]!=0) for c in (0,1)],raw_first_nonzero_word=[first(v[:,c].view(np.uint32)!=0) for c in (0,1)],
                    raw_first_significant=[first(np.abs(v[:,c])>=p.SIGNIFICANT) for c in (0,1)],fixed_significant_threshold_FS=p.SIGNIFICANT,
                    known_LEFT_input_onset=None,RIGHT_input_onset=0,below_quarter_FS=bool(np.max(np.abs(v))<.25),
                    activity_file=str(activity_path),activity_sha256=p.sha(activity_path),all_these_are_observations_not_validity_gates=True))
    passed=all(r['complete']['byte_exact'] for r in repeats)
    p.dump(folder/'RESULTS.json',dict(technical_gates=dict(all12_finite_shape=True,six_AB_pairs_word_exact=passed),repeat_rows=repeats,observations=observations,all_pass=passed,
        zero_LEFT_is_not_zero_STEREO=True,no_private_gate_clock_or_stationarity_claim=True))
    return dict(all_pass=passed,files=p.inventory(folder),details_file=str(folder/'RESULTS.json'))

def primary_scores():
    rows=[]
    for row in p.records():
        reference=load(row['outputs']['reference']);actual=load(row['outputs']['actual']);native=load(row['outputs']['native'])
        rows.append(dict(key=row['key'],context=row['context'],block=row['block'],actual_reference=comparisons(actual,reference),native_reference=comparisons(native,reference)))
    assert len(rows)==12
    return dict(rows=rows,all_complete_original_stereo_samples_preserved=True,no_context_contrast_or_fit_applied_to_raw_accuracy=True)

def analyze():
    import csv
    import numpy as np
    folder=p.OUT/'analysis';folder.mkdir(exist_ok=False);contrasts=[];phases=[]
    for role in p.ROLES:
        p.passed(role)
        for repeat in p.REPEATS:
            for color,_ in p.COLORS:
                data={context:load(output(role,context,repeat,color)) for context in p.CONTEXTS}
                for a,b in [('B','A'),('C','B'),('C','A')]:
                    contrasts.append(dict(role=role,repeat=repeat,color=color,comparison=a+' minus '+b,**comparisons(data[a],data[b]),
                        descriptive_public_context_contrast_not_accuracy_improvement_or_private_clock=True))
                for context,a in data.items():
                    for window,(lo,hi) in dict(complete=(0,p.FRAMES),**windows()).items():
                        for period in (32,64,128,192,194):
                            for phase in range(period):
                                begin=lo+((phase-lo)%period);v=a[begin:hi:period,0]
                                if not len(v):continue
                                phases.append(dict(role=role,repeat=repeat,color=color,context=context,window=window,period=period,phase=phase,
                                    samples=int(len(v)),mean_FS=float(np.mean(v.astype(np.float64))),RMS_FS=float(np.sqrt(np.mean(v.astype(np.float64)**2))),peak_FS=float(np.max(np.abs(v)))))
    phase_path=folder/'LEFT-PHASE.csv'
    with phase_path.open('x',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(phases[0]));writer.writeheader();writer.writerows(phases)
    p.dump(folder/'RESULTS.json',dict(context_contrasts=contrasts,phase_table=str(phase_path),phase_sha256=p.sha(phase_path),
        primary_scores_sha256=p.sha(p.OUT/'PRIMARY-SCORES.json'),all_Aoldcache_controls_required=True,
        no_private_clock_gate_topology_or_forcing_recovery_claim=True,no_promotion_or_sonic_identity_claim=True))
    return dict(**p.bindings(),all_pass=True,files=p.inventory(folder),scientific_null_or_nonnull_not_an_acceptance_gate=True)
