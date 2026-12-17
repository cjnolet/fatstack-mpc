#!/usr/bin/env python3
"""Independent complete raw/Float64 contrast audit; no producer imports/renders."""
from pathlib import Path
import hashlib,json,struct,sys
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;P=O.parent/'color-left-polarity-zero-fresh-process'
N=480037;ON=192000;END=384000;RATE=96000
ROLES=('native','actual','reference');REPEATS=('repeat-a','repeat-b');COLORS=('c000','c025','c100');PROBES=('negative.wav','positive.wav','zero.wav')
W={'conditioning':(0,ON),'broadband':(ON,END),'tail':(END,N)}
def read(q):return json.loads(Path(q).read_text())
def sha(q):return hashlib.sha256(Path(q).read_bytes()).hexdigest()
def put(n,v):
    with(O/n).open('x')as f:json.dump(v,f,indent=2,allow_nan=False);f.write('\n')
frozen=read(O/'SOURCE-BEFORE.json')
for q,h in frozen['metadata_files'].items():assert sha(q)==h,q
assert sha(O/'audit.py')==frozen['audit_source_sha256']
assert sha(P/'FROZEN-BEFORE.json')=='0b5ce176b58e322a7ce9a4a34585b4322bc7ac7b200b1e3c4b0622b89e04983f'
put('RUN-START.json',dict(source_before_sha256=sha(O/'SOURCE-BEFORE.json'),all_pins_checked_before_PCM=True))
import numpy as np
import scipy
from scipy.io import wavfile
assert np.__version__==frozen['runtime_identity']['numpy_version']and scipy.__version__==frozen['runtime_identity']['scipy_version']and sys.version==frozen['runtime_identity']['version']
fail=[];raw={};filechecks={};primary=[];parity=[];repeats=[];observations=[];derived=[];latencies=[]
def check(ok,context):
    if not ok:fail.append(context)
def payload(q):
    q=str(q);assert sha(q)==frozen['payload_files'][q],q
    return q
def wave(q):
    q=payload(q);rate,a=wavfile.read(q)
    assert rate==RATE and a.dtype==np.float32 and a.shape==(N,2)and np.isfinite(a).all(),q
    filechecks[q]=dict(file_sha256=frozen['payload_files'][q],raw_words_sha256=hashlib.sha256(a.tobytes()).hexdigest(),words=int(a.size),dtype='Float32')
    return a
def metric(a,b):
    assert a.dtype==b.dtype==np.float32 and a.shape==b.shape and a.size
    d=a.astype(np.float64)-b.astype(np.float64);e=np.abs(d);u,v=a.view(np.uint32),b.view(np.uint32)
    rms=float(np.sqrt(np.mean(d*d)));rr=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    ordered=lambda q:np.where(q&0x80000000,~q,q^0x80000000).astype(np.int64)
    return dict(samples=int(a.size),max_FS=float(e.max()),RMS_FS=rms,reference_RMS_FS=rr,relative_RMS=rms/rr if rr else(0. if rms==0 else None),
        relative_RMS_undefined=not rr and bool(rms),exact_words=int((u==v).sum()),byte_exact=a.tobytes()==b.tobytes(),
        maximum_ordered_Float_distance_including_zeros=int(np.abs(ordered(u)-ordered(v)).max()),count_above_1e_6=int((e>1e-6).sum()))
def comparisons(a,b):
    return dict(complete=metric(a,b),per_channel=[metric(a[:,c],b[:,c])for c in (0,1)],fixed_windows={k:dict(stereo=metric(a[i:j],b[i:j]),per_channel=[metric(a[i:j,c],b[i:j,c])for c in(0,1)])for k,(i,j)in W.items()})
def describe(a):return dict(samples=int(a.size),peak_FS=float(np.abs(a).max()),RMS_FS=float(np.sqrt(np.mean(a.astype(np.float64)**2))),numeric_nonzero=int(np.count_nonzero(a)))
def first(mask):
    positions=np.flatnonzero(mask);return int(positions[0])if positions.size else None
inputs={Path(r['path']).name:wave(r['path'])for r in read(P/'INPUT-MANIFEST.json')['inputs']}
assert set(inputs)==set(PROBES)
pos,neg,zero=(inputs[k]for k in ('positive.wav','negative.wav','zero.wav'))
check(np.array_equal(neg[ON:END,0].view(np.uint32),pos[ON:END,0].view(np.uint32)^np.uint32(0x80000000)),['input','all_active_LEFT_sign_bits'])
check(all(np.all(a[:ON,0].view(np.uint32)==0)and np.all(a[END:,0].view(np.uint32)==0)for a in inputs.values()),['input','literal_positive_zero_outside_stimulus'])
check(np.all(zero[:,0].view(np.uint32)==0)and pos[ON,0]==2.**-6 and neg[ON,0]==-2.**-6,['input','zero_and_onset'])
check(all(a[:,1].tobytes()==pos[:,1].tobytes()for a in inputs.values()),['input','same_RIGHT_words'])
check(all(np.abs(a).max()<=2.**-6 for a in inputs.values()),['input','declared_peak_bound'])
manifest=read(P/'INPUT-MANIFEST.json');callbacks=[(i,min(i+128,N))for i in range(0,N,128)]
chunks=[(i,min(i+64,j))for lo,j in callbacks for i in range(lo,j,64)]
check(manifest['callback_ranges']==[list(v)for v in callbacks]and manifest['internal_chunk_ranges']==[list(v)for v in chunks],['input','full_callback_and_partial_EOF_ranges'])
records=read(P/'RECORDS.json')['records'];assert len(records)==18
keys={(r['repeat'],r['color_case'],r['probe'])for r in records};assert len(keys)==18
for row in records:
    for role in ROLES:raw[(role,row['repeat'],row['color_case'],row['probe'])]=wave(row['outputs'][role])
assert len(raw)==54
reported_primary={r['key']:r for r in read(P/'PRIMARY-SCORES.json')['rows']}
reported_parity={r['key']:r for r in read(P/'RECEIPT-actual.json')['native_parity_rows']}
for row in records:
    group=(row['repeat'],row['color_case'],row['probe']);a,b,r=(raw[(role,*group)]for role in ROLES)
    got=dict(key=row['key'],actual_reference=comparisons(b,r),native_reference=comparisons(a,r))
    check(got==reported_primary[row['key']],[row['key'],'both_full_channel_window_primary_scores']);primary.append(got)
    equal=dict(key=row['key'],**comparisons(b,a));check(equal==reported_parity[row['key']],[row['key'],'actual_native_full_metrics'])
    check(equal['complete']['byte_exact'],[row['key'],'actual_native_all_words_exact']);parity.append(equal)
for role in ROLES:
    controls=read(P/'controls'/role/'RESULTS.json')
    rep={(r['color'],r['probe']):r for r in controls['repeat_rows']};obs={(r['repeat'],r['color'],r['probe']):r for r in controls['observations']}
    role_repeat=[]
    for color in COLORS:
        for probe in PROBES:
            got=dict(color=color,probe=probe,**comparisons(raw[(role,'repeat-a',color,probe)],raw[(role,'repeat-b',color,probe)]))
            check(got==rep[(color,probe)],[role,color,probe,'AB_metrics']);check(got['complete']['byte_exact'],[role,color,probe,'AB_exact'])
            role_repeat.append(got);repeats.append(dict(role=role,**got))
    check(controls['all_pass']is True and controls['technical_gates']==dict(all18_finite_shape=True,nine_AB_complete_word_pairs_exact=all(r['complete']['byte_exact']for r in role_repeat)),[role,'technical_gate_flags'])
    for repeat in REPEATS:
        for color in COLORS:
            z=raw[(role,repeat,color,'zero.wav')]
            for probe in PROBES:
                a=raw[(role,repeat,color,probe)];d=a.astype(np.float64)-z.astype(np.float64);reported=obs[(repeat,color,probe)]
                got=dict(repeat=repeat,color=color,probe=probe,complete=describe(a),per_channel=[describe(a[:,c])for c in(0,1)],preprobe_per_channel=[describe(a[:ON,c])for c in(0,1)],
                    raw_first_numeric_nonzero=[first(a[:,c]!=0)for c in(0,1)],raw_first_nonzero_word=[first(a[:,c].view(np.uint32)!=0)for c in(0,1)],
                    delta_zero_first_word_difference=[first(a[:,c].view(np.uint32)!=z[:,c].view(np.uint32))for c in(0,1)],
                    delta_zero_first_numeric_difference=[first(d[:,c]!=0)for c in(0,1)],delta_zero_first_significant=[first(np.abs(d[:,c])>=1e-12)for c in(0,1)],
                    fixed_significant_threshold_FS=1e-12,known_LEFT_input_onset=None if probe=='zero.wav'else ON,
                    RIGHT_vs_matched_zero=metric(a[:,1],z[:,1]),complete_prefix_vs_matched_zero=metric(a[:ON],z[:ON]),
                    below_declared_quarter_FS_headroom=bool(np.abs(a).max()<.25),findings_are_not_technical_validity_gates=True)
                check(all(got[k]==reported[k]for k in got),[role,repeat,color,probe,'all_observation_metrics_and_onsets'])
                activity=read(reported['activity_file']);check(sha(reported['activity_file'])==reported['activity_sha256'],[role,repeat,color,probe,'activity_sha'])
                running=longest=0;rows=[];boundary=float.fromhex('0x1.4f8bp-17')
                for i in range(0,N,64):
                    j=min(i+64,N);pooled=float(np.abs(a[i:j]).max());right=float(np.abs(a[i:j,1]).max());hot=pooled>boundary
                    running=0 if hot else running+j-i;longest=max(longest,running)
                    rows.append(dict(begin=i,end=j,pooled_peak_FS=pooled,RIGHT_peak_FS=right,public_pooled_above_boundary=hot))
                check(activity==dict(chunks=rows,longest_public_output_quiet_frames=longest,boundary_FS=boundary,not_a_private_stage_gate_or_pre_gain_certificate=True),[role,repeat,color,probe,'all_activity_chunks'])
                observations.append(dict(role=role,**got))
    print('raw, primary and controls verified',role,flush=True)
for role in ('actual','reference'):
    receipt=read(P/('RECEIPT-'+role+'.json'));reported={m['manifest']:m for m in receipt['metadata']}
    for row in records:
        path=Path(row['outputs'][role]).parent/'manifest.json';m=read(path);assert len(m['files'])==1
        f=m['files'][0];meta=reported[str(path)];a=raw[(role,row['repeat'],row['color_case'],row['probe'])]
        check(sha(path)==meta['sha256'],[role,row['key'],'manifest_sha'])
        check(m['sample_rate']==RATE and m['buffer_size']==128 and m['warmup_cycles']==0 and m['automation_events']==[]and m['latency_compensation']is False,[role,row['key'],'timing_metadata'])
        check(f['frames']==N and f['file']==row['probe']and f['input']==row['input']and struct.pack('<f',f['peak'])==struct.pack('<f',float(np.abs(a).max())),[role,row['key'],'file_manifest'])
        expected=dict(probe=row['probe'],reported_latency_samples=f['latency_samples'],differs_from_prior_zero=f['latency_samples']!=0)
        check(meta['latency_observations']==[expected],[role,row['key'],'latency_observation'])
        check(f['latency_samples']==0,[role,row['key'],'reported_zero_latency_fact']);latencies.append(dict(role=role,key=row['key'],**expected))
analysis=read(P/'analysis/RESULTS.json')['rows'];assert len(analysis)==18
assert {(r['role'],r['repeat'],r['color'])for r in analysis}=={(role,repeat,color)for role in ROLES for repeat in REPEATS for color in COLORS}
for row in analysis:
    role,repeat,color=(row[k]for k in('role','repeat','color'))
    yp,yn,yz=(raw[(role,repeat,color,k)].astype(np.float64)for k in('positive.wav','negative.wav','zero.wav'))
    S=yp+yn;Z=yz*2.;E=S-Z
    for name,a in [('even_sum',S),('twice_zero',Z),('zero_adjusted_even',E)]:
        declared=row['arrays'][name];path=payload(declared['path']);stored=np.load(path,allow_pickle=False)
        assert stored.dtype==np.float64 and stored.shape==(N,2)and np.isfinite(stored).all()
        same=stored.tobytes()==a.tobytes();check(same,[role,repeat,color,name,'all_Float64_words'])
        got=dict(complete=describe(a),per_channel=[describe(a[:,c])for c in(0,1)],fixed_windows={k:[describe(a[i:j,c])for c in(0,1)]for k,(i,j)in W.items()})
        check(all(got[k]==declared[k]for k in got),[role,repeat,color,name,'complete_channel_window_metrics'])
        filechecks[path]=dict(file_sha256=frozen['payload_files'][path],raw_words_sha256=hashlib.sha256(stored.tobytes()).hexdigest(),words=int(stored.size),dtype='Float64')
        derived.append(dict(role=role,repeat=repeat,color=color,array=name,words_exact=same,**got))
    print('Float64 contrasts verified',role,repeat,color,flush=True)
stages=('inputs','native','actual','reference','analysis');locksha=sha(P/'SOURCE-LOCK.json');freezesha=sha(P/'FROZEN-BEFORE.json')
for number,stage in enumerate(stages):
    receipt=read(P/('RECEIPT-'+stage+'.json'));runtime=read(P/('RUNTIME-'+stage+'.json'));go=read(P/('ROOT-GO-'+stage+'.json'))
    check(receipt['all_pass']is True and runtime['all_pass']is True and runtime['call_error']is None and runtime['post_error']is None and runtime['before']==runtime['after'],[stage,'technical_and_runtime_status'])
    for value in(receipt,runtime,go):check(value['source_lock_sha256']==locksha and value['source_freeze_sha256']==freezesha,[stage,'lock_freeze_binding'])
    check(go['stage']==stage and go['authorized']is True and go['protocol_sha256']==sha(P/'PROTOCOL.json'),[stage,'GO_binding'])
    check(receipt['authorization_sha256']==sha(P/('AUTHORIZATION-'+stage+'.json'))and(P/('AUTHORIZATION-'+stage+'.json')).read_bytes()==(P/('ROOT-GO-'+stage+'.json')).read_bytes(),[stage,'authorization_copy'])
    check(go['prerequisites']=={s:dict(receipt_sha256=sha(P/('RECEIPT-'+s+'.json')),runtime_sha256=sha(P/('RUNTIME-'+s+'.json')))for s in stages[:number]},[stage,'complete_prior_stage_prerequisites'])
    for path,h in receipt['files'].items():check(sha(path)==h,[stage,path,'declared_artifact_hash'])
    if stage in ROLES:
        check(receipt['outputs']==18 and len(receipt['attempts'])==18,[stage,'full_process_output_count'])
        check(all(t['returncode']==0 and t['error']is None for t in receipt['attempts']),[stage,'all18_processes_succeeded'])
        check(receipt['technical_controls']['all_pass']is True,[stage,'reported_technical_controls'])
        for path,h in receipt['technical_controls']['files'].items():check(sha(path)==h,[stage,path,'controls_artifact_hash'])
check(read(P/'RECEIPT-actual.json')['all18_native_words_exact']is True,['actual_native_gate_status'])
check(len(observations)==54 and len(derived)==54 and len(primary)==len(parity)==18 and len(repeats)==27 and len(latencies)==36,['coverage_counts'])
for q,h in frozen['metadata_files'].items():assert sha(q)==h,q
put('AUDIT-RESULTS.json',dict(all_pass=not fail,failures=fail,source_before_sha256=sha(O/'SOURCE-BEFORE.json'),
    python=sys.version,numpy=np.__version__,scipy=scipy.__version__,files=filechecks,primary=primary,actual_native=parity,repeats=repeats,observations=observations,derived=derived,latencies=latencies,
    primary_scores_uncorrected=True,no_alignment_gain_delay_trim_or_normalization=True,no_producer_import_plugin_load_new_model_or_reference_run=True,
    tiny_LEFT_even_and_zero_observations_not_a_private_forcing_or_large_C25_error_explanation=True))
assert not fail,fail[:5]
print(json.dumps(dict(all_pass=True,raw_outputs=54,derived_arrays=54,primary_rows=18,actual_native_exact=18,AB_pairs_exact=27,latency_records=36)),flush=True)
