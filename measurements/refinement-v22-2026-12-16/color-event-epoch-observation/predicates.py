"""Streaming public instrument checks; no coefficient fitting or DSP changes."""
from pathlib import Path
import csv,gzip,math
import numpy as np
from scipy.io import wavfile
import prepare as p
import scalar_math as sm

def load(path):
    rate,a=wavfile.read(path)
    assert rate==p.RATE and a.dtype==np.float32 and a.shape==(p.FRAMES,2) and np.isfinite(a).all(),str(path)
    return np.ascontiguousarray(a)
def path(role,job,scalar,probe):return p.OUT/'renders'/role/job/scalar/probe
def metric(a,b):
    assert a.shape==b.shape and a.size
    d=a.astype(np.float64)-b.astype(np.float64);v=np.abs(d);u,w=a.view(np.uint32),b.view(np.uint32)
    rms=float(np.sqrt(np.mean(d*d)));rr=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    ur=np.where(u&0x80000000,~u,u^0x80000000).astype(np.int64)
    wr=np.where(w&0x80000000,~w,w^0x80000000).astype(np.int64)
    return dict(samples=int(a.size),max_FS=float(np.max(v)),RMS_FS=rms,reference_RMS_FS=rr,
        relative_RMS=rms/rr if rr else (0. if rms==0 else None),relative_RMS_undefined=not rr and bool(rms),
        exact_words=int(np.count_nonzero(u==w)),byte_exact=a.tobytes()==b.tobytes(),
        maximum_ordered_Float_distance_including_zeros=int(np.max(np.abs(ur-wr))),
        count_above_1e_6=int(np.count_nonzero(v>1e-6)))
def timing(a,z,pulse):
    d=a.astype(np.float64)-z.astype(np.float64);v=np.abs(d)
    def first(mask):
        values=np.flatnonzero(mask);return int(values[0]) if len(values) else None
    exact=first(np.any(a.view(np.uint32)!=z.view(np.uint32),axis=1));sig=first(np.any(v>=p.SIGNIFICANT_THRESHOLD,axis=1))
    peak_frame,channel=map(int,np.unravel_index(np.argmax(v),v.shape))
    per_channel=[]
    for c in range(2):
        ce=first(a[:,c].view(np.uint32)!=z[:,c].view(np.uint32));cs=first(v[:,c]>=p.SIGNIFICANT_THRESHOLD)
        cp=int(np.argmax(v[:,c]))
        per_channel.append(dict(first_exact=ce,first_exact_offset=ce-pulse if ce is not None else None,
            first_significant=cs,first_significant_offset=cs-pulse if cs is not None else None,
            peak_frame=cp,peak_offset=cp-pulse,peak_difference_FS=float(v[cp,c])))
    return dict(known_input_pulse_frame=pulse,first_exact_difference_frame=exact,
        first_exact_offset=exact-pulse if exact is not None else None,
        first_significant_difference_frame=sig,first_significant_offset=sig-pulse if sig is not None else None,
        fixed_significant_threshold_FS=p.SIGNIFICANT_THRESHOLD,unexpected_significant_offset=sig!=pulse,
        full_stereo_prefix=metric(a[:pulse],z[:pulse]),peak_frame=peak_frame,peak_channel=channel,
        peak_offset=peak_frame-pulse,peak_difference_FS=float(v[peak_frame,channel]),
        per_channel=per_channel,
        no_fitted_lag_or_correction=True,tiny_exact_prefix_changes_not_called_audio_transport=True)
def trailing(a,block,end):
    count=0
    for begin,stop,call in reversed([c for c in p.chunks(block) if c[1]>p.PRIME and c[0]<end]):
        lo=max(begin,p.PRIME);hi=min(stop,end)
        if not float(np.max(np.abs(a[lo:hi])))<p.THRESHOLD:break
        count+=hi-lo
    return count
def minabs(cell):
    return 0 if cell[0]<=0<=cell[1] else min(abs(cell[0]),abs(cell[1]))

def activity(job,q,e,destination):
    boundary=sm.ticks(sm.bits(p.THRESHOLD));first_hot={m:None for m in sm.MODELS};last_hot=dict(first_hot)
    quiet={m:None for m in sm.MODELS};maximum={m:0 for m in sm.MODELS};retained={m:True for m in sm.MODELS}
    support=[];retention=[];required=set(sm.MODELS);required_pairs=0;required_bad=[];prestep_unknown=[]
    pulses={job['event_frame']+age:age for age in p.AGES}
    with gzip.open(destination,'xt',newline='',compresslevel=6) as stream:
      writer=csv.writer(stream);writer.writerow(['frame','quarter_word','eighth_word','required_scalar_pair',
          'surviving_models','common_cells_ticks_2^-150','normal_power2_certificate','underflow_ambiguity'])
      for begin,end,call in p.chunks(job['block']):
        if end<=p.PRIME:continue
        if len(support)%512==0:print('activity',job['name'],'chunk',len(support),flush=True)
        lower={m:0 for m in sm.MODELS};upper={m:0 for m in sm.MODELS};unknown={m:0 for m in sm.MODELS}
        previous_hot=dict(last_hot)
        for n in range(max(begin,p.PRIME),end):
          qw,ew=int(q[n,1].view(np.uint32)),int(e[n,1].view(np.uint32));c=sm.compatible(qw,ew)
          is_required=n>=job['event_frame']-1
          if is_required:
            required_pairs+=1;required.intersection_update(c['surviving_models'])
            if not c['surviving_models']:required_bad.append(n)
          elif not c['surviving_models']:prestep_unknown.append(n)
          for model in sm.MODELS:
            cell=c['cells'].get(model)
            if cell is None:unknown[model]+=1;continue
            lower[model]=max(lower[model],minabs(cell));upper[model]=max(upper[model],max(abs(cell[0]),abs(cell[1])))
          writer.writerow([n,f'{qw:08x}',f'{ew:08x}',int(is_required),';'.join(c['surviving_models']),
              repr(c['cells']),int(c['exact_normal_power2_certificate']),int(c['boundary_or_underflow_ambiguity'])])
        models={}
        for model in sm.MODELS:
            # A compatible definitely-hot sample is sufficient even when other
            # samples in the chunk have unresolved cells. Unknowns never reset.
            hot=lower[model]>boundary
            if hot:
                last_hot[model]=dict(begin=begin,end=end,call=call)
                if first_hot[model] is None:first_hot[model]=last_hot[model]
                quiet[model]=0
            elif quiet[model] is not None:quiet[model]+=end-begin
            if quiet[model] is not None:maximum[model]=max(maximum[model],quiet[model])
            models[model]=dict(definitely_hot=hot,peak_lower_ticks=str(lower[model]),peak_upper_ticks=str(upper[model]),
                unknown_sample_cells=unknown[model],quiet_after_chunk=quiet[model],last_hot=last_hot[model])
        support.append(dict(begin=begin,end=end,call=call,models=models))
        for pulse,age in pulses.items():
          if begin<=pulse<end:
            row=dict(age=age,pulse_frame=pulse,containing_chunk=dict(begin=begin,end=end,call=call),models={})
            for model in sm.MODELS:
                prior=previous_hot[model];gap=end-prior['end'] if prior is not None else None
                okay=gap is not None and gap<p.RATE
                retained[model]&=okay
                row['models'][model]=dict(last_definitely_hot_strictly_prior_chunk=prior,
                    conservative_frames_through_pulse_chunk_end=gap,retained_under_one_second=okay,
                    containing_chunk_definitely_hot=models[model]['definitely_hot'])
            retention.append(row)
    eligible=[m for m in sm.MODELS if retained[m] and first_hot[m] is not None and maximum[m]<p.RATE]
    assert len(retention)==len(p.AGES)
    return dict(job=job['name'],required_scalar_models=sorted(required),required_scalar_pairs=required_pairs,
        required_scalar_incompatible_frames=required_bad,prestep_activity_only_incompatible_frames=prestep_unknown,
        models_with_all_pulse_retention_and_full_EOF_timeout_support=eligible,
        first_definitely_hot=first_hot,last_definitely_hot=last_hot,maximum_quiet_after_first_hot=maximum,
        retention=retention,chunks=support,common_cell_csv=str(destination),common_cell_csv_sha256=p.sha(destination),
        exact_boundary_ticks=str(boundary),cell_tick_exponent=-150,
        earlier_incompatible_or_unknown_cells_never_assert_hot=True,
        inherited_scalar_activity_topology_is_conditional_not_private_state_observation=True)

def preflight(role):
    folder=p.OUT/'preflight'/role;folder.mkdir(parents=True,exist_ok=False)
    gates=dict(all_crossphase_zero_baseline_stereo_prefixes_before_240000_byte_exact=True,all_complete_finite_and_headroom_below_0_2=True,all_stereo_prefixes_before_pulse_byte_exact=True,
        all_complete_RIGHT_words_equal_matched_zero=True,all_full_repeat_pairs_byte_exact=True,
        both_observed_downstream_quiet_prefixes_atleast_96000=True,
        all_post_earliest_pulse_stereo_peaks_strict_below_idle=True,
        all_combined_and_LEFT_first_significant_offsets_zero=True,
        ONE_global_scalar_and_retention_model_for_all_required_observations=True)
    global_models=set(sm.MODELS);rows=[];repeat_rows=[];first_rows=[];activity_rows=[];floor_rows=[]
    for job in p.jobs():
      print('preflight',role,job['name'],flush=True)
      zeros={scalar:load(path(role,job['name'],scalar,'zero.wav')) for scalar,*_ in p.SCALARS}
      act=activity(job,zeros['quarter'],zeros['eighth'],folder/f'{job["name"]}-zero-right-cells.csv.gz')
      global_models.intersection_update(act['required_scalar_models'])
      global_models.intersection_update(act['models_with_all_pulse_retention_and_full_EOF_timeout_support'])
      activity_rows.append(act)
      quiet={scalar:trailing(z,job['block'],job['event_frame']-1) for scalar,z in zeros.items()}
      gates['both_observed_downstream_quiet_prefixes_atleast_96000'] &= all(n>=p.RATE for n in quiet.values())
      for index,probe in enumerate(sorted(p.PROBES)):
        if index%32==0:print('preflight probes',role,job['name'],index,'/',len(p.PROBES),flush=True)
        age=None if probe=='zero.wav' else -1 if probe=='age-minus1.wav' else int(probe[4:9]);pulse=None if age is None else job['event_frame']+age
        data={scalar:load(path(role,job['name'],scalar,probe)) for scalar,*_ in p.SCALARS}
        if pulse is not None:
            pair_rows=[]
            for channel in range(2):
                qword=int(data['quarter'][pulse,channel].view(np.uint32));eword=int(data['eighth'][pulse,channel].view(np.uint32))
                c=sm.compatible(qword,eword);global_models.intersection_update(c['surviving_models'])
                pair_rows.append(dict(channel=channel,quarter_word=f'{qword:08x}',eighth_word=f'{eword:08x}',compatibility=c))
            floor=sm.compatible(int(zeros['quarter'][pulse,0].view(np.uint32)),int(zeros['eighth'][pulse,0].view(np.uint32)))
            floor_rows.append(dict(job=job['name'],age=age,scalar_first_stereo=pair_rows,
                matched_zero_LEFT_at_pulse_compatibility_diagnostic_only=floor))
        for scalar,gain,norm,word,shift in p.SCALARS:
            a=data[scalar];z=zeros[scalar];peak=float(np.max(np.abs(a)));post=float(np.max(np.abs(a[job['event_frame']-1:])))
            right=a[:,1].tobytes()==z[:,1].tobytes()
            prefix=True if pulse is None else a[:pulse].tobytes()==z[:pulse].tobytes()
            gates['all_complete_finite_and_headroom_below_0_2'] &= peak<.2
            gates['all_stereo_prefixes_before_pulse_byte_exact'] &= prefix
            gates['all_complete_RIGHT_words_equal_matched_zero'] &= right
            gates['all_post_earliest_pulse_stereo_peaks_strict_below_idle'] &= post<p.THRESHOLD
            row=dict(job=job['name'],phase=job['phase'],event_frame=job['event_frame'],scalar=scalar,probe=probe,age=age,pulse_frame=pulse,
                complete_peak_FS=peak,post_earliest_pulse_peak_FS=post,complete_RIGHT_word_invariant=right,
                full_stereo_prefix_byte_exact=prefix,observed_trailing_quiet_before_earliest=quiet[scalar])
            if pulse is not None:
                y=int(a[pulse,0].view(np.uint32));zero=int(z[pulse,0].view(np.uint32))
                proxy=sm.raw_proxy(y,shift)
                first_rows.append(dict(job=job['name'],phase=job['phase'],event_frame=job['event_frame'],block=job['block'],repeat=job['repeat'],scalar=scalar,
                    age=age,pulse_frame=pulse,**proxy,matched_zero_word=f'{zero:08x}',matched_zero_value=sm.value(zero),
                    exact_excited_minus_zero_ticks=str(sm.ticks(y)-sm.ticks(zero)),tick_exponent=-150,
                    zero_difference_is_descriptive_never_a_correction=True))
                row['timing']=timing(a,z,pulse)
                gates['all_combined_and_LEFT_first_significant_offsets_zero'] &= (
                    row['timing']['first_significant_offset']==0 and
                    row['timing']['per_channel'][0]['first_significant_offset']==0)
            if job['repeat']=='repeat-a':
                other=f'{job["phase"]}-repeat-b'
                repeat_metric=metric(a,load(path(role,other,scalar,probe)))
                repeat_rows.append(dict(phase=job['phase'],block=job['block'],scalar=scalar,probe=probe,complete=repeat_metric))
                gates['all_full_repeat_pairs_byte_exact'] &= repeat_metric['byte_exact']
            rows.append(row)
    assert len(rows)==p.COUNT
    assert len(first_rows)==len(p.jobs())*len(p.SCALARS)*len(p.AGES)
    crossphase=[]
    for repeat in p.REPEATS:
      for scalar,*_ in p.SCALARS:
        left=load(path(role,'phase0-'+repeat,scalar,'zero.wav'))
        right=load(path(role,'phase13-'+repeat,scalar,'zero.wav'))
        comparison=metric(left[:p.STEP],right[:p.STEP])
        crossphase.append(dict(repeat=repeat,scalar=scalar,window=[0,p.STEP],complete_prefix=comparison))
        gates['all_crossphase_zero_baseline_stereo_prefixes_before_240000_byte_exact'] &= comparison['byte_exact']
    gates['ONE_global_scalar_and_retention_model_for_all_required_observations']=bool(global_models)
    detail=dict(role=role,gates={k:bool(v) for k,v in gates.items()},all_pass=all(gates.values()),
        surviving_global_models=sorted(global_models),records=rows,repeat_pairs=repeat_rows,
        first_sample_rows=first_rows,first_scalar_and_floor_diagnostics=floor_rows,activity=activity_rows,crossphase_zero_prefix_controls=crossphase,
        no_private_Float_state_b0_linearity_or_unique_FP_model_claim=True,
        old_upward_step_isolation_failures_not_waived=True)
    p.dump(folder/'RESULTS.json',detail)
    return dict(role=role,gates=detail['gates'],all_pass=detail['all_pass'],
        surviving_global_models=detail['surviving_global_models'],details_file=str(folder/'RESULTS.json'),
        details_sha256=p.sha(folder/'RESULTS.json'),files=p.inventory(folder))
