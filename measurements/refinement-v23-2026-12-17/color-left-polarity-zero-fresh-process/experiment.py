"""Inputs and complete waveform observations. Called only after stage GO."""
from pathlib import Path
import prepare as p

def load(path):
    import numpy as np
    from scipy.io import wavfile
    rate, a = wavfile.read(path)
    assert rate == p.RATE and a.dtype == np.float32 and a.shape == (p.FRAMES,2) and np.isfinite(a).all(), str(path)
    return np.ascontiguousarray(a)

def output(role, repeat, color, probe):
    job=repeat+'-'+color+'-'+Path(probe).stem
    return p.OUT/'renders'/role/job/color/probe
def windows(): return {'conditioning':(0,p.ONSET), 'broadband':(p.ONSET,p.END), 'tail':(p.END,p.FRAMES)}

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
    folder=p.OUT/'inputs'; folder.mkdir(exist_ok=False)
    right=np.where((np.arange(p.FRAMES,dtype=np.int64)//96)%2==0,2.**-6,-2.**-6).astype(np.float32)
    left=np.zeros(p.FRAMES,np.float32); state=p.SEED
    for n in range(p.ONSET,p.END):
        state ^= (state << 13) & 0xffffffff
        state ^= state >> 17
        state ^= (state << 5) & 0xffffffff
        state &= 0xffffffff
        left[n]=((state >> 16)-32768)*(2.**-21)
    left[p.ONSET]=2.**-6
    data={}; manifest=[]
    for name in p.PROBES:
        a=np.zeros((p.FRAMES,2),np.float32);a[:,1]=right
        if name=='positive.wav':a[:,0]=left
        elif name=='negative.wav':a[p.ONSET:p.END,0]=-left[p.ONSET:p.END]
        assert np.all(a[:p.ONSET,0].view(np.uint32)==0) and np.all(a[p.END:,0].view(np.uint32)==0)
        assert np.isfinite(a).all() and float(np.max(np.abs(a)))<=2.**-6
        path=folder/Path(name).stem/name;path.parent.mkdir(exist_ok=False)
        wavfile.write(path,p.RATE,a);assert load(path).tobytes()==a.tobytes()
        data[name]=a
        manifest.append(dict(path=str(path),sha256=p.sha(path),frames=p.FRAMES,rate=p.RATE,channels=2,dtype='Float32',literal_LEFT_onset=None if name=='zero.wav' else p.ONSET))
    pos=data['positive.wav'];neg=data['negative.wav'];zero=data['zero.wav']
    assert np.array_equal(neg[p.ONSET:p.END,0].view(np.uint32),pos[p.ONSET:p.END,0].view(np.uint32)^np.uint32(0x80000000))
    assert np.all(zero[:,0].view(np.uint32)==0)
    assert all(a[:,1].tobytes()==right.tobytes() for a in data.values())
    assert pos[p.ONSET,0]==2.**-6 and neg[p.ONSET,0]==-2.**-6
    callbacks=[(begin,min(begin+p.BLOCK,p.FRAMES)) for begin in range(0,p.FRAMES,p.BLOCK)]
    chunks=[(begin,min(begin+64,hi)) for lo,hi in callbacks for begin in range(lo,hi,64)]
    assert callbacks[0][0]==0 and callbacks[-1][1]==p.FRAMES and all(0<b-a<=64 for a,b in chunks)
    p.dump(p.OUT/'INPUT-MANIFEST.json',dict(inputs=manifest,seed=p.SEED,generator='xorshift32 13/17/5; high16-32768 times2^-21; first stimulus sample overwritten with+2^-6',
        exact_RIGHT_shared=True,negative_LEFT_active_words_exact_sign_flip=True,outside_active_LEFT_literal_positive_zero=True,
        callback_ranges=callbacks,internal_chunk_ranges=chunks,no_events=True,all_pass=True,no_DSP_or_host_execution=True))
    return dict(**p.bindings(),all_pass=True,shared_inputs=3,records_per_role=18,files=p.inventory(folder)|{str(p.OUT/'INPUT-MANIFEST.json'):p.sha(p.OUT/'INPUT-MANIFEST.json')})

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
    repeat_rows=[];observations=[]
    for color,_ in p.COLORS:
        for probe in p.PROBES:
            a=load(output(role,'repeat-a',color,probe));b=load(output(role,'repeat-b',color,probe))
            repeat_rows.append(dict(color=color,probe=probe,**comparisons(a,b)))
    repeat_pass=all(r['complete']['byte_exact'] for r in repeat_rows)
    for repeat in p.REPEATS:
        for color,_ in p.COLORS:
            zero=load(output(role,repeat,color,'zero.wav'))
            for probe in p.PROBES:
                a=load(output(role,repeat,color,probe));delta=a.astype(np.float64)-zero.astype(np.float64)
                detail=dict(repeat=repeat,color=color,probe=probe,complete=describe(a),per_channel=[describe(a[:,c]) for c in (0,1)],
                    preprobe_per_channel=[describe(a[:p.ONSET,c]) for c in (0,1)],
                    raw_first_numeric_nonzero=[first(a[:,c]!=0) for c in (0,1)],
                    raw_first_nonzero_word=[first(a[:,c].view(np.uint32)!=0) for c in (0,1)],
                    delta_zero_first_word_difference=[first(a[:,c].view(np.uint32)!=zero[:,c].view(np.uint32)) for c in (0,1)],
                    delta_zero_first_numeric_difference=[first(delta[:,c]!=0) for c in (0,1)],
                    delta_zero_first_significant=[first(np.abs(delta[:,c])>=p.SIGNIFICANT) for c in (0,1)],
                    fixed_significant_threshold_FS=p.SIGNIFICANT,known_LEFT_input_onset=None if probe=='zero.wav' else p.ONSET,
                    RIGHT_vs_matched_zero=metric(a[:,1],zero[:,1]),complete_prefix_vs_matched_zero=metric(a[:p.ONSET],zero[:p.ONSET]),
                    below_declared_quarter_FS_headroom=bool(np.max(np.abs(a))<.25),
                    findings_are_not_technical_validity_gates=True)
                activity_path=folder/(repeat+'-'+color+'-'+Path(probe).stem+'-activity.json')
                p.dump(activity_path,activity(a));detail['activity_file']=str(activity_path);detail['activity_sha256']=p.sha(activity_path)
                observations.append(detail)
    p.dump(folder/'RESULTS.json',dict(technical_gates=dict(all18_finite_shape=True,nine_AB_complete_word_pairs_exact=repeat_pass),
        repeat_rows=repeat_rows,observations=observations,nonzero_zero_traces_onsets_latency_RIGHT_headroom_and_activity_are_observations_only=True,all_pass=repeat_pass))
    return dict(all_pass=repeat_pass,files=p.inventory(folder),details_file=str(folder/'RESULTS.json'))

def primary_scores():
    rows=[]
    for row in p.records():
        reference=load(row['outputs']['reference']);actual=load(row['outputs']['actual']);native=load(row['outputs']['native'])
        rows.append(dict(key=row['key'],actual_reference=comparisons(actual,reference),native_reference=comparisons(native,reference)))
    assert len(rows)==18
    return dict(rows=rows,all_complete_original_Float32_stereo_records_preserved=True,no_alignment_gain_delay_scaling_or_subtraction_applied=True)

def analyze():
    import numpy as np
    folder=p.OUT/'analysis';folder.mkdir(exist_ok=False);rows=[]
    for role in p.ROLES:
        p.passed(role)
        for repeat in p.REPEATS:
            for color,_ in p.COLORS:
                pos=load(output(role,repeat,color,'positive.wav')).astype(np.float64)
                neg=load(output(role,repeat,color,'negative.wav')).astype(np.float64)
                zero=load(output(role,repeat,color,'zero.wav')).astype(np.float64)
                even=np.add(pos,neg,dtype=np.float64);twice_zero=np.multiply(zero,2.,dtype=np.float64)
                adjusted=np.subtract(even,twice_zero,dtype=np.float64)
                arrays={}
                for name,a in [('even_sum',even),('twice_zero',twice_zero),('zero_adjusted_even',adjusted)]:
                    path=folder/(role+'-'+repeat+'-'+color+'-'+name+'.npy')
                    with path.open('xb') as f:np.save(f,a,allow_pickle=False)
                    arrays[name]=dict(path=str(path),sha256=p.sha(path),dtype='Float64',complete=describe(a),
                        per_channel=[describe(a[:,c]) for c in (0,1)],fixed_windows={k:[describe(a[lo:hi,c]) for c in (0,1)] for k,(lo,hi) in windows().items()})
                rows.append(dict(role=role,repeat=repeat,color=color,arrays=arrays,
                    LEFT_only_is_input_polarity_contrast=True,RIGHT_even_sum_not_an_oddness_test=True,
                    zero_adjustment_diagnostic_only_not_applied_to_raw_accuracy=True))
    p.dump(folder/'RESULTS.json',dict(rows=rows,primary_scores_file=str(p.OUT/'PRIMARY-SCORES.json'),primary_scores_sha256=p.sha(p.OUT/'PRIMARY-SCORES.json'),
        explicit_Float64_graph='S=RN64(yp+yn); Z=RN64(2*yz); E=RN64(S-Z)',
        no_private_coefficient_topology_forcing_recovery_or_stationarity_claim=True,
        no_promotion_or_sonic_identity_claim=True,all_technical_stages_passed=True))
    return dict(**p.bindings(),all_pass=True,files=p.inventory(folder),scientific_null_or_nonnull_not_an_acceptance_gate=True)
