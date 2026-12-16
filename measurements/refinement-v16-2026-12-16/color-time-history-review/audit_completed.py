#!/usr/bin/env python3
"""Independent known-outcome V16 data audit. No producer math imports or renders."""
from pathlib import Path
from functools import lru_cache
import hashlib,json,math,struct
import numpy as np
from scipy.io import wavfile

HERE=Path(__file__).resolve().parent
DATA=HERE.parent/'color-time-history'
RESULTS_SHA='a0344ec1a32f58d032c6f7ffa37ce47cdc44e82d073c5aaf329158884e6a210a'
FREEZE_SHA='f26a51f61a894e36fc39a38f2392f2b8ae25332e928388696b242ec1796b1b2b'
RATE=96000;FRAMES=448421;EARLY=240000;LATE=432000;PRIME=24000;NOOP=168000;WINDOW=16421
BOUNDARY=float.fromhex('0x1.4f8bp-17')
PROBES=('zero.wav','early.wav','late.wav','both.wav')
BATCHES=('repeat-a','repeat-b');ROLES=('native-h2','h2-arm64','reference')

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def read(path):return json.loads(Path(path).read_text())
def write(name,value):
    with (HERE/name).open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def load(path):
    rate,a=wavfile.read(path)
    assert rate==RATE and a.dtype==np.float32 and a.shape==(FRAMES,2) and np.isfinite(a).all(),str(path)
    return np.ascontiguousarray(a)
def word(value):return struct.unpack('<I',struct.pack('<f',value))[0]
def metric(a,b):
    delta=a.astype(np.float64)-b.astype(np.float64);v=np.abs(delta)
    u,w=a.view(np.uint32),b.view(np.uint32)
    ordered_u=np.where(u&0x80000000,~u,u^0x80000000).astype(np.int64)
    ordered_w=np.where(w&0x80000000,~w,w^0x80000000).astype(np.int64)
    rms=float(np.sqrt(np.sum(delta*delta)/delta.size));ref=float(np.sqrt(np.sum(b.astype(np.float64)**2)/b.size))
    return dict(samples=int(a.size),max_FS=float(v.max()),RMS_FS=rms,reference_RMS_FS=ref,
        relative_RMS=rms/ref if ref else (0. if rms==0 else None),relative_RMS_undefined=ref==0 and rms!=0,
        exact_words=int(np.count_nonzero(u==w)),byte_exact=a.tobytes()==b.tobytes(),
        count_above_1e_6=int(np.count_nonzero(v>1e-6)),
        maximum_ordered_Float_distance_including_zeros=int(np.abs(ordered_u-ordered_w).max()))

def exact(word):
    u=int(word);e=(u>>23)&255;m=u&0x7fffff
    assert e!=255
    magnitude=(m*2) if e==0 else ((0x800000+m)*(1<<e))
    return -magnitude if u&0x80000000 else magnitude
def ordered(word):return (~word)&0xffffffff if word&0x80000000 else word^0x80000000
def from_ordered(value):return (~value)&0xffffffff if value<0x80000000 else value^0x80000000
@lru_cache(maxsize=131072)
def cell(word):
    u=int(word)
    if (u&0x7fffffff)==0:return -(1<<24),1<<24,True,True,True
    assert (u&0x7fffffff)<0x7f7fffff
    r=ordered(u);center=exact(u)
    lower=(exact(from_ordered(r-1))+center)//2
    upper=(center+exact(from_ordered(r+1)))//2
    closed=(u%2)==0
    return lower,upper,closed,closed,(u&0x7fffffff)<=0x00800000
def relation(words):
    values=[exact(w) for w in words];boxes=[cell(w) for w in words]
    residual=values[0]+values[3]-values[1]-values[2]
    lower=boxes[0][0]+boxes[3][0]-boxes[1][1]-boxes[2][1]
    upper=boxes[0][1]+boxes[3][1]-boxes[1][0]-boxes[2][0]
    lc=boxes[0][2] and boxes[3][2] and boxes[1][3] and boxes[2][3]
    hc=boxes[0][3] and boxes[3][3] and boxes[1][2] and boxes[2][2]
    inside=(lower<0 or lower==0 and lc) and (upper>0 or upper==0 and hc)
    return residual,lower,upper,lc,hc,inside,max(lower,-upper,0),any(b[4] for b in boxes)

def exact_relation(arrays,kind):
    if kind=='closure':
        operands=[arrays[name].view(np.uint32) for name in ('both.wav','early.wav','late.wav','zero.wav')]
    else:
        operands=[arrays['late.wav'][LATE:LATE+WINDOW].view(np.uint32),
            arrays['zero.wav'][LATE:LATE+WINDOW].view(np.uint32),
            arrays['early.wav'][EARLY:EARLY+WINDOW].view(np.uint32),
            arrays['zero.wav'][EARLY:EARLY+WINDOW].view(np.uint32)]
    a,b,c,d=operands
    # Exact word cancellation proves residual0 and strict cell compatibility for
    # these rows; no sample is omitted. Remaining rows use independent big ints.
    proved=((a==b)&(c==d))|((a==c)&(b==d))
    unproved=np.argwhere(~proved)
    total=int(proved.size);nonzero=fail=positive=tie=0;maximum=squares=maxgap=0
    first_fail=first_positive=first_tie=worst_gap=worst_residual=None
    for index,channel in unproved:
        i,ch=int(index),int(channel);words=[int(v[i,ch]) for v in operands]
        residual,lo,hi,lc,hc,inside,gap,under=relation(words)
        nonzero+=residual!=0;fail+=not inside;positive+=gap>0;tie+=not inside and gap==0
        witness=dict(index=i,channel=ch,words=[f'{w:08x}' for w in words],residual_ticks=str(residual),
            lower_ticks=str(lo),upper_ticks=str(hi),lower_closed=lc,upper_closed=hc,positive_gap_ticks=str(gap),
            tie_boundary_only=not inside and gap==0)
        if abs(residual)>maximum:worst_residual=witness
        if gap>maxgap:worst_gap=witness
        maximum=max(maximum,abs(residual));maxgap=max(maxgap,gap);squares+=residual*residual
        if not inside and first_fail is None:first_fail=witness
        if gap and first_positive is None:first_positive=witness
        if not inside and gap==0 and first_tie is None:first_tie=witness
    return dict(kind=kind,samples=total,word_cancellation_proved_rows=int(proved.sum()),
        explicit_integer_rows=int(len(unproved)),all_rows_covered=True,
        exact_nonzero_residual_count=nonzero,exact_maximum_absolute_residual_ticks=str(maximum),
        exact_sum_squared_residual_ticks=str(squares),final_output_envelope_failure_count=fail,
        all_rows_output_envelope_compatible=fail==0,positive_nearest_zero_gap_count=positive,
        tie_boundary_only_exclusion_count=tie,maximum_positive_gap_ticks=str(maxgap),
        zero_subnormal_or_minimum_normal_term_rows=int(np.count_nonzero(
            np.logical_or.reduce([(u&0x7fffffff)<=0x00800000 for u in operands]))),
        first_failure=first_fail,first_positive_gap=first_positive,first_tie=first_tie,
        worst_positive_gap=worst_gap,worst_residual=worst_residual,
        maximum_absolute_residual_FS=math.ldexp(float(maximum),-150),
        RMS_residual_FS=math.ldexp(math.sqrt(float(squares)/total),-150))

def timing(probe,zero,onset):
    difference=probe.astype(np.float64)-zero.astype(np.float64);absolute=np.abs(difference)
    def first(mask):
        indices=np.flatnonzero(mask);return int(indices[0]) if len(indices) else None
    exact=first(np.any(probe.view(np.uint32)!=zero.view(np.uint32),axis=1))
    significant=first(np.any(absolute>=1e-12,axis=1))
    peak_frame,peak_channel=map(int,np.unravel_index(absolute.argmax(),absolute.shape))
    offset=None if significant is None else significant-onset
    return dict(known_input_pulse_frame=onset,fixed_significance_threshold_FS=1e-12,
        first_exact_word_difference_frame=exact,first_exact_word_difference_offset=None if exact is None else exact-onset,
        first_significant_difference_frame=significant,signal_significant_onset_offset=offset,
        unexpected_significant_onset_offset=offset!=0,prefix_words_equal=probe[:onset].tobytes()==zero[:onset].tobytes(),
        complete_before_pulse=metric(probe[:onset],zero[:onset]),peak_frame=peak_frame,peak_channel=peak_channel,
        peak_offset_samples=peak_frame-onset,peak_difference_FS=float(absolute[peak_frame,peak_channel]),
        per_channel=[dict(first_exact=first(probe[:,c].view(np.uint32)!=zero[:,c].view(np.uint32)),
            first_significant=first(absolute[:,c]>=1e-12)) for c in range(2)],
        no_fitted_lag_shift_or_latency_correction=True,tiny_exact_prefix_changes_not_assumed_to_be_causal_audio_transport=True)

def metadata(frozen,arrays):
    reports=[]
    for role in ('h2-arm64','reference'):
      plan=read(DATA/('own-plan.json' if role=='h2-arm64' else 'reference-plan.json'))['cases'][0]
      for batch in BATCHES:
        path=DATA/'renders'/role/batch/'quarter/manifest.json';m=read(path)
        expected_bundle=frozen['bindings']['h2_bundle' if role=='h2-arm64' else 'reference_bundle']
        assert Path(m['plugin']).resolve()==Path(expected_bundle).resolve()
        assert m['plugin_name']==('Fatstack' if role=='h2-arm64' else 'SausageFattener')
        assert m['plugin_version']==('0.2.9' if role=='h2-arm64' else '1.4.1.0')
        assert m['sample_rate']==RATE and m['buffer_size']==128 and m['warmup_cycles']==0
        assert m['latency_compensation'] is False and m['host']=='JUCE 8.0.12'
        assert set(m['normalized_parameters'])==set(plan['parameters'])
        assert all(word(m['normalized_parameters'][k])==word(v) for k,v in plan['parameters'].items())
        assert len(m['automation_events'])==1 and m['automation_events'][0]['frame']==NOOP
        event=m['automation_events'][0]['parameters'];expected=plan['events'][0]['parameters']
        assert set(event)==set(expected) and all(word(event[k])==word(v) for k,v in expected.items())
        assert [str(p['id']) for p in m['actual_parameters']]==frozen['public_parameter_ids'][role]
        for name,value in plan['parameters'].items():
            found=[p for p in m['actual_parameters'] if p['id']==name or p['name']==name]
            assert len(found)==1 and word(found[0]['normalized'])==word(value)
        assert {p['file'] for p in m['files']}==set(PROBES)
        for record in m['files']:
            assert record['frames']==FRAMES and record['latency_samples']==0
            assert Path(record['input']).resolve()==(DATA/'inputs'/record['file']).resolve()
            assert word(record['peak'])==word(float(np.abs(arrays[role,batch,record['file']]).max()))
        reports.append(dict(role=role,batch=batch,manifest=str(path),sha256=sha(path),all_checks_pass=True))
    return reports

def spans():
    result=[];begin=call=0
    while begin<FRAMES:
        end=min(begin+128,FRAMES)
        if begin<NOOP<end:end=NOOP
        for k in range(begin,end,64):result.append((k,min(k+64,end),call))
        begin=end;call+=1
    return result
def activity(a):
    threshold=exact(struct.unpack('<I',struct.pack('<f',BOUNDARY))[0])
    quiet=possible=longest=longest_possible=0;trace=[]
    words=a[:,1].view(np.uint32)
    for begin,end,call in spans():
        if end<=PRIME:continue
        assert begin>=PRIME
        low=high=under=0
        for word in words[begin:end]:
            lo,hi,lc,hc,ambiguous=cell(int(word));under+=ambiguous
            abslo=0 if lo<=0<=hi else min(abs(lo),abs(hi))
            low=max(low,abslo*4);high=max(high,max(abs(lo),abs(hi))*4)
        hot=low>threshold;maybe=high>threshold
        quiet=0 if hot else quiet+end-begin;possible=0 if maybe else possible+end-begin
        longest=max(longest,quiet);longest_possible=max(longest_possible,possible)
        trace.append(dict(begin=begin,end=end,call=call,conditional_preGain_peak_lower_ticks=str(low),
            conditional_preGain_peak_upper_ticks=str(high),definitely_hot=hot,possibly_hot=maybe,
            quiet_frames_if_only_definite_hot_counts=quiet,underflow_terms=under))
    return dict(longest_quiet_using_definitely_hot_frames=longest,
        longest_quiet_using_possibly_hot_frames=longest_possible,chunks=trace,
        scalar_assumption='Known quarter scalar and inherited topology, not a private input observation.',
        boundary_ticks=str(threshold),tick_exponent=-150)

def run():
    assert not (HERE/'DATA-AUDIT-RESULTS.json').exists()
    assert sha(DATA/'analysis/RESULTS.json')==RESULTS_SHA and sha(DATA/'FROZEN-BEFORE.json')==FREEZE_SHA
    frozen=read(DATA/'FROZEN-BEFORE.json')
    for path,digest in frozen['files'].items():assert sha(path)==digest,path
    recorded=read(DATA/'analysis/RESULTS.json');assert recorded['source_freeze_sha256']==FREEZE_SHA
    authorization=read(DATA/'ROOT-GO.json')
    assert authorization['frozen_before_sha256']==FREEZE_SHA
    for role,filename,key in [('native-h2','NATIVE-h2.json','native_lock_sha256'),
            ('h2-arm64','RENDER-h2-arm64.json','h2_receipt_sha256'),('reference','RENDER-reference.json','reference_receipt_sha256')]:
        assert sha(DATA/filename)==authorization[key]
        for path,digest in read(DATA/filename)['files'].items():assert sha(path)==digest,path
    records=read(DATA/'RECORDS.json')['records'];arrays={};sourcepins={}
    for row in records:
        for role in ROLES:
            path=row['outputs'][role];arrays[role,row['job'],row['probe']]=load(path);sourcepins[path]=sha(path)
    metadata_reports=metadata(frozen,arrays)
    primary=[];windows=dict(whole=(0,FRAMES),prime=(0,PRIME),pre_early=(PRIME,EARLY),
        early_probe=(EARLY,EARLY+16384),between=(EARLY+16384,LATE),late_probe=(LATE,LATE+16384),extra_tail=(LATE+16384,FRAMES))
    expected={r['key']:r for r in recorded['primary']}
    for row in records:
        a=arrays['h2-arm64',row['job'],row['probe']];b=arrays['reference',row['job'],row['probe']]
        assert a.tobytes()==arrays['native-h2',row['job'],row['probe']].tobytes()
        actual=dict(key=row['key'],complete=metric(a,b),per_channel=[metric(a[:,c],b[:,c]) for c in range(2)],
            windows={key:metric(a[lo:hi],b[lo:hi]) for key,(lo,hi) in windows.items()})
        assert actual==expected[row['key']],row['key'];primary.append(actual)
    print('All8 primary metric rows and native/H2 full-word parity verify.',flush=True)
    controls=[];prefixes=[];diagnostics=[];activity_cache={};timings=[];literal_windows=[]
    byrole={r['role']:r for r in recorded['secondary']}
    for role in ROLES:
      expected_controls=byrole[role]['controls'];crows={(r['job'],r['probe']):r for r in expected_controls['rows']}
      for expected_repeat in expected_controls['repeat_scores']:
        name=expected_repeat['probe'];value=metric(arrays[role,'repeat-a',name],arrays[role,'repeat-b',name])
        assert expected_repeat['byte_exact']==value['byte_exact'] and expected_repeat['words']==value['samples']
        assert expected_repeat['exact_words']==value['exact_words'] and expected_repeat['maximum_difference_FS']==value['max_FS']
        assert expected_repeat['RMS_difference_FS']==value['RMS_FS']
      allgates={key:True for key in expected_controls['gates']}
      for batch in BATCHES:
        local={name:arrays[role,batch,name] for name in PROBES};z=local['zero.wav']
        for name in PROBES:
            a=local[name];same=arrays[role,'repeat-a',name].tobytes()==arrays[role,'repeat-b',name].tobytes()
            right=a[:,1].tobytes()==z[:,1].tobytes();peak=float(np.abs(a).max());after=float(np.abs(a[EARLY:]).max())
            quiet=0
            for begin,end,call in reversed([s for s in spans() if s[0]>=PRIME and s[1]<=EARLY]):
                if float(np.abs(a[begin:end]).max())>=BOUNDARY:break
                quiet+=end-begin
            key=hashlib.sha256(a[:,1].tobytes()).hexdigest()
            if key not in activity_cache:activity_cache[key]=activity(a)
            act=activity_cache[key];old=crows[batch,name]
            assert old['repeat_byte_exact']==same and old['right_word_invariant']==right
            assert old['complete_peak_FS']==peak and old['trailing_observed_quiet_frames']==quiet and old['observed_post_early_peak_FS']==after
            assert old['conditional_activity']==act,(role,batch,name,'activity')
            allgates['all4_independent_repeat_pairs_full_byte_exact'] &= same
            allgates['all4_right_outputs_full_word_invariant'] &= right
            allgates['all8_complete_stereo_peaks_strict_below_0_2'] &= peak<.2
            allgates['all8_conditional_right_maximum_quiet_frames_strict_below_96000'] &= act['longest_quiet_using_definitely_hot_frames']<RATE
            allgates['all8_observed_stereo_trailing_quiet_before_early_atleast_96000'] &= quiet>=RATE
            allgates['all8_observed_stereo_from_early_to_EOF_strict_below_idle'] &= after<BOUNDARY
            raw=load(DATA/'inputs'/name)
            allgates['all4_postprime_literal_inputs_strict_below_idle'] &= float(np.abs(raw[PRIME:]).max())<BOUNDARY
        for left,right,end in [('early.wav','zero.wav',EARLY),('late.wav','zero.wav',LATE),('both.wav','early.wav',LATE)]:
            value=metric(local[left][:end],local[right][:end]);assert value['byte_exact']
            prefixes.append(dict(role=role,batch=batch,pair=f'{left}/{right}',end_exclusive=end,metrics=value))
        expected_timing={r['probe']:r['diagnostic'] for r in byrole[role]['timing'] if r['job']==batch}
        for name,onset in [('early.wav',EARLY),('late.wav',LATE)]:
            value=timing(local[name],z,onset);assert value==expected_timing[name]
            timings.append(dict(role=role,batch=batch,probe=name,diagnostic=value))
        literal_windows.append(dict(role=role,batch=batch,
            pulse_LEFT=metric(local['early.wav'][EARLY:EARLY+WINDOW,0],local['late.wav'][LATE:LATE+WINDOW,0]),
            zero_LEFT=metric(z[EARLY:EARLY+WINDOW,0],z[LATE:LATE+WINDOW,0]),
            pulse_RIGHT_background=metric(local['early.wav'][EARLY:EARLY+WINDOW,1],local['late.wav'][LATE:LATE+WINDOW,1]),
            zero_RIGHT_background=metric(z[EARLY:EARLY+WINDOW,1],z[LATE:LATE+WINDOW,1]),
            known_input_time_diagnostic_not_primary_alignment=True))
        source_batch=next(r for r in byrole[role]['batches'] if r['job']==batch)
        for kind in ('closure','translation'):
            independent=exact_relation(local,kind);old=source_batch[kind]
            for key in ['samples','exact_nonzero_residual_count','exact_maximum_absolute_residual_ticks',
                'exact_sum_squared_residual_ticks','maximum_absolute_residual_FS','RMS_residual_FS',
                'final_output_envelope_failure_count','all_rows_output_envelope_compatible',
                'positive_nearest_zero_gap_count','tie_boundary_only_exclusion_count','maximum_positive_gap_ticks',
                'zero_subnormal_or_minimum_normal_term_rows']:
                assert independent[key]==old[key],(role,batch,kind,key)
            assert sha(old['file'])==old['sha256']
            if independent['first_positive_gap'] is not None:
                for key,value in old['first_positive_gap'].items():assert independent['first_positive_gap'][key]==value
            if independent['worst_positive_gap'] is not None:
                for key,value in old['worst_positive_gap'].items():assert independent['worst_positive_gap'][key]==value
            for audit_key,producer_key in [('first_failure','first_failure'),('first_tie','first_tie_boundary_only_exclusion'),
                    ('worst_residual','worst_residual')]:
                if old[producer_key] is not None:
                    for key,value in old[producer_key].items():assert independent[audit_key][key]==value
            diagnostics.append(dict(role=role,batch=batch,**independent))
      assert {key:bool(value) for key,value in allgates.items()}==expected_controls['gates']
      assert all(allgates.values()) and expected_controls['all_pass']
      controls.append(dict(role=role,all_gates=allgates,all_pass=True))
      print(role,'all controls, prefixes, exact C/T and first/worst gap witnesses verify.',flush=True)
    write('DATA-AUDIT-RESULTS.json',dict(status='PASS_INDEPENDENT_COMPLETED_V16_DATA_AUDIT',source_freeze_sha256=FREEZE_SHA,
        producer_RESULTS_sha256=RESULTS_SHA,all_frozen_paths_reverified=len(frozen['files']),input_output_WAV_pins=sourcepins,
        all8_primary_metric_rows_exactly_reproduced=True,all8_actualH2_native_full_word_pairs_exact=True,
        primary=primary,controls=controls,prefixes=prefixes,diagnostics=diagnostics,
        metadata=metadata_reports,timing=timings,literal_known_time_windows=literal_windows,
        every_closure_row_covered_by_exact_word_cancellation_proof_or_independent_integer_evaluation=True,
        every_translation_row_covered=True,no_producer_arithmetic_or_runner_imported=True,
        no_new_render_model_fit_alignment_or_correction=True,
        inference='Observed local translation stability plus tiny repeatable closure interaction; no private coefficient/timevariance or full-sonic-identity conclusion.'))
    print('DATA-AUDIT-RESULTS',sha(HERE/'DATA-AUDIT-RESULTS.json'),flush=True)

if __name__=='__main__':
    try:run()
    except Exception as error:
        if not (HERE/'DATA-AUDIT-FAILURE.json').exists():write('DATA-AUDIT-FAILURE.json',dict(error=repr(error),no_model_or_source_correction=True))
        raise
