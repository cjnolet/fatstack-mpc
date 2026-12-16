#!/usr/bin/env python3
"""Root-gated latency diagnostics of pinned public hosts/native; never builds or aligns."""
from pathlib import Path
import argparse,ctypes,csv,gzip,math,subprocess,sys
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
import prepare as p
OUT=p.OUT

def check():
    frozen=p.read(OUT/'FROZEN-BEFORE.json');p.verify(frozen['files'])
    assert frozen['conditions']==54 and frozen['records_per_role']==108
    assert p.sha(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==p.RAW_SHA
    return frozen
def go(stage):
    frozen=check();authorization=p.read(OUT/'ROOT-GO.json')
    assert authorization['frozen_before_sha256']==p.sha(OUT/'FROZEN-BEFORE.json')
    assert stage in authorization['stages'],stage
    recovery=p.read(OUT/'ANALYSIS-RECOVERY-AMENDMENT.json')
    assert authorization['analysis_recovery_amendment_sha256']==p.sha(OUT/'ANALYSIS-RECOVERY-AMENDMENT.json')
    assert recovery['original_runner_sha256']==p.sha(OUT/'run.py')
    assert recovery['original_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json')
    p.verify(recovery['files'])
    if stage in ('h2-arm64','reference'):
        assert authorization['native_lock_sha256']==p.sha(OUT/'NATIVE-h2.json')
    if stage=='reference':assert authorization['h2_receipt_sha256']==p.sha(OUT/'RENDER-h2-arm64.json')
    if stage=='analyze':
        for role in ('h2-arm64','reference'):
            assert authorization['analysis_render_receipts_sha256'][role]==p.sha(OUT/f'RENDER-{role}.json')
        if 'native-candidate' in authorization.get('analysis_roles',[]):
            assert authorization['candidate_native_receipt_sha256']==p.sha(OUT/'NATIVE-candidate.json')
    return frozen,authorization
def failure(stage,error):
    path=OUT/(stage+'-FAILURE.json')
    if not path.exists():p.dump(path,dict(stage=stage,error=repr(error),partial_outputs_retained=True,no_retry_or_correction=True))
def load(path,row):
    rate,a=wavfile.read(path)
    assert rate==row['rate'] and a.dtype==np.float32 and a.shape==(row['frames'],2) and np.isfinite(a).all(),str(path)
    return np.ascontiguousarray(a)
def bits(value):return int(np.float32(value).view(np.uint32))
def metric(a,b):
    d=a.astype(np.float64)-b.astype(np.float64);v=np.abs(d)
    rms=float(np.sqrt(np.mean(d*d)));rr=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    u,w=a.view(np.uint32),b.view(np.uint32)
    ur=np.where(u&0x80000000,~u,u^0x80000000).astype(np.int64)
    wr=np.where(w&0x80000000,~w,w^0x80000000).astype(np.int64)
    return dict(max_FS=float(np.max(v)),RMS_FS=rms,reference_RMS_FS=rr,
        relative_RMS_db=20*math.log10(rms/rr) if rms and rr else None,
        equal_words=int(np.count_nonzero(u==w)),words=int(a.size),byte_exact=a.tobytes()==b.tobytes(),
        count_above_1e_minus6=int(np.count_nonzero(v>1e-6)),
        maximum_ordered_Float_distance=int(np.max(np.abs(ur-wr))))
def verify_native(role='h2'):
    result=p.read(OUT/f'NATIVE-{role}.json')
    assert result['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and result['outputs']==108
    p.verify(result['files']);assert p.sha(result['library'])==result['library_sha256'];return result
def native(role):
    stage='native-'+role;frozen,authorization=go(stage)
    if role=='h2':library=Path(frozen['bindings']['native_h2'])
    else:
        verify_native();binding=authorization['candidate_library'];library=Path(binding['path'])
        assert p.sha(library)==binding['sha256']
    library_sha=p.sha(library)
    destination=OUT/'renders'/stage;assert not destination.exists()
    lib=ctypes.CDLL(str(library));fn=lib.render_schedule
    fs=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
    ins=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    fn.argtypes=[ctypes.c_int,fs,fs,fs,ctypes.c_int,ins,fs,ctypes.c_int,ctypes.c_double];fn.restype=ctypes.c_int
    rows=[]
    try:
      for row in p.read(OUT/'RECORDS.json')['records']:
        x=load(row['input'],row);y=np.full_like(x,np.nan)
        status=fn(len(x),x,y,np.ascontiguousarray(row['initial'],np.float32),0,
            np.empty(0,np.int32),np.empty((0,4),np.float32),row['block'],float(row['rate']))
        assert status==0 and np.isfinite(y).all(),(row['key'],status)
        path=Path(row['outputs'][stage]);path.parent.mkdir(parents=True,exist_ok=True);assert not path.exists()
        wavfile.write(path,row['rate'],y);assert load(path,row).tobytes()==y.tobytes()
        rows.append(dict(key=row['key'],path=str(path),sha256=p.sha(path),words=int(y.size)))
      check();assert p.sha(library)==library_sha
      p.dump(OUT/f'NATIVE-{role}.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
          library=str(library),library_sha256=p.sha(library),outputs=108,records=rows,files=p.inventory(destination),
          no_build=True,reported_latency_unavailable_from_raw_native_API=True))
    except Exception as error:failure(stage,error);raise
def metadata(role,job,frozen):
    rows=[]
    plan=p.read(job['reference_plan' if role=='reference' else 'own_plan'])
    for case in plan['cases']:
        folder=OUT/'renders'/role/job['name']/case['name'];path=folder/'manifest.json';m=p.read(path)
        bundle=frozen['bindings']['reference_bundle' if role=='reference' else 'h2_bundle']
        assert Path(m['plugin']).resolve()==Path(bundle).resolve()
        assert m['plugin_name']==('SausageFattener' if role=='reference' else 'Fatstack')
        assert m['plugin_version']==('1.4.1.0' if role=='reference' else '0.2.9')
        assert m['sample_rate']==job['rate'] and m['buffer_size']==job['block'] and m['warmup_cycles']==0
        assert m['host']=='JUCE 8.0.12' and m['latency_compensation'] is False and m['automation_events']==[]
        assert set(m['normalized_parameters'])==set(case['parameters'])
        assert all(bits(m['normalized_parameters'][k])==bits(v) for k,v in case['parameters'].items())
        assert [str(x['id']) for x in m['actual_parameters']]==frozen['public_parameter_ids'][role]
        for name,value in case['parameters'].items():
            hits=[x for x in m['actual_parameters'] if x['id']==name or x['name']==name]
            assert len(hits)==1 and bits(hits[0]['normalized'])==bits(value)
        if role=='h2-arm64':assert all(bits(x['normalized'])==0 for x in m['actual_parameters'] if x['name'] in ['Bypass','Program'])
        assert {x['file'] for x in m['files']}==set(job['probes'])
        assert {x.name for x in folder.glob('*.wav')}==set(job['probes'])
        files=[]
        for item in m['files']:
            assert item['frames']==job['frames'] and isinstance(item['latency_samples'],int)
            assert Path(item['input']).resolve()==(Path(job['input'])/item['file']).resolve()
            a=load(folder/item['file'],job);assert bits(item['peak'])==bits(np.max(np.abs(a)))
            files.append(dict(file=item['file'],reported_latency_samples=item['latency_samples']))
        rows.append(dict(job=job['name'],case=case['name'],file=str(path),sha256=p.sha(path),
            latency_compensation=False,files=files,all_metadata_checks_pass=True))
    return rows
def verify_role(role):
    frozen=check();verify_native();receipt=p.read(OUT/f'RENDER-{role}.json')
    assert receipt['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and receipt['outputs']==108
    assert receipt['native_lock_sha256']==p.sha(OUT/'NATIVE-h2.json')
    p.verify(receipt['files'])
    assert receipt['metadata']==[x for job in p.read(OUT/'JOBS.json')['jobs'] for x in metadata(role,job,frozen)]
    if role=='h2-arm64':assert receipt['native_parity_all108_exact']
    return receipt
def render(role):
    frozen,authorization=go(role);verify_native()
    if role=='reference':verify_role('h2-arm64')
    destination=OUT/'renders'/role;assert not destination.exists();runs=[]
    try:
      for job in p.read(OUT/'JOBS.json')['jobs']:
        command=['/usr/bin/arch','-arm64',frozen['bindings']['host'],'--plugin',
            frozen['bindings']['reference_bundle' if role=='reference' else 'h2_bundle'],
            '--input',job['input'],'--output',str(destination/job['name']),
            '--plan',job['reference_plan' if role=='reference' else 'own_plan'],
            '--sample-rate',str(job['rate']),'--block-size',str(job['block'])]
        log=OUT/f'{role}-{job["name"]}.log'
        with log.open('x') as stream:result=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT)
        attempt=dict(job=job['name'],command=command,returncode=result.returncode,log=str(log),log_sha256=p.sha(log))
        p.dump(OUT/f'{role}-{job["name"]}-ATTEMPT.json',attempt);runs.append(attempt)
        assert result.returncode==0,(role,job['name'])
        print(role,job['name'],'finished',flush=True)
      meta=[x for job in p.read(OUT/'JOBS.json')['jobs'] for x in metadata(role,job,frozen)]
      assert len(list(destination.rglob('*.wav')))==108
      parity=None
      if role=='h2-arm64':
        parity=all(load(row['outputs'][role],row).tobytes()==load(row['outputs']['native-h2'],row).tobytes()
            for row in p.read(OUT/'RECORDS.json')['records'])
      check();p.dump(OUT/f'RENDER-{role}.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
          native_lock_sha256=p.sha(OUT/'NATIVE-h2.json'),outputs=108,runs=runs,metadata=meta,
          native_parity_all108_exact=parity,files=p.inventory(destination),no_compensation_or_alignment=True))
      if parity is not None:assert parity,'Actual H2/native mismatch blocks reference.'
    except Exception as error:failure(role,error);raise

def first(mask):
    indices=np.flatnonzero(mask);return int(indices[0]) if len(indices) else None
def pair_diagnostic(probe,control,row,directory):
    onset=row['onset'];d=probe.astype(np.float64)-control.astype(np.float64)
    words=probe.view(np.uint32)!=control.view(np.uint32);v=np.abs(d)
    exact=first(np.any(words,axis=1));significant=first(np.any(v>=p.SIGNIFICANT_THRESHOLD,axis=1))
    peak_index=np.unravel_index(np.argmax(v),v.shape)
    before=v[:onset]
    result=dict(known_input_onset_frame=onset,first_exact_word_difference_frame=exact,
        first_exact_word_difference_offset=None if exact is None else exact-onset,
        first_significant_difference_frame=significant,
        significant_causal_onset_offset=None if significant is None else significant-onset,
        fixed_significant_threshold_FS=p.SIGNIFICANT_THRESHOLD,
        prefix_words_equal=not bool(np.any(words[:onset])),prefix_word_differences=int(np.count_nonzero(words[:onset])),
        prefix_max_difference_FS=float(np.max(before)) if before.size else 0.,
        prefix_difference_RMS_FS=float(np.sqrt(np.mean(d[:onset]**2))) if before.size else 0.,
        exact_preresponse_is_not_equated_with_audio_transport=True,
        peak_frame=int(peak_index[0]),peak_channel=int(peak_index[1]),peak_offset_samples=int(peak_index[0])-onset,
        peak_difference_FS=float(v[peak_index]),peak_location_is_not_transport_delay=True,
        unexpected_significant_lag_or_advance=significant is None or significant!=onset,
        per_channel=[dict(first_exact=first(words[:,ch]),first_significant=first(v[:,ch]>=p.SIGNIFICANT_THRESHOLD)) for ch in range(2)])
    # Known-input-time extraction is diagnostic only. Never used for the raw sonic scores.
    response=d[onset:,0]/p.AMPLITUDE
    transfer=np.fft.rfft(response);frequencies=np.fft.rfftfreq(len(response),1/row['rate'])
    magnitude=np.abs(transfer);valid=magnitude>1e-12
    omega=2*np.pi*frequencies/row['rate'];phase=np.full(len(transfer),np.nan)
    group=np.full(len(transfer),np.nan);segment=np.full(len(transfer),-1,dtype=np.int32)
    edges=np.flatnonzero(np.diff(np.r_[False,valid,False].astype(np.int8)))
    for number,(begin,end) in enumerate(zip(edges[::2],edges[1::2])):
        phase[begin:end]=np.unwrap(np.angle(transfer[begin:end]));segment[begin:end]=number
        if end-begin>=2:group[begin:end]=-np.gradient(phase[begin:end],omega[begin:end])
    valid_group=np.isfinite(group)
    path=directory/'frequency-phase-group-delay.csv.gz'
    with gzip.open(path,'xt',newline='',compresslevel=3) as stream:
        writer=csv.writer(stream);writer.writerow(['frequency_Hz','magnitude','phase_radians_unwrapped','phase_defined','phase_segment','group_delay_samples','group_delay_defined'])
        for k in range(len(frequencies)):
            writer.writerow([float(frequencies[k]),float(magnitude[k]),float(phase[k]) if valid[k] else '',bool(valid[k]),int(segment[k]) if valid[k] else '',float(group[k]) if valid_group[k] else '',bool(valid_group[k])])
    result['frequency_diagnostic']=dict(path=str(path),sha256=p.sha(path),samples=len(response),
        source='LEFT probe-control difference divided by known1/16 input amplitude, extracted ONLY at the known input frame; no estimated lag.',
        undefined_magnitude_threshold=1e-12,all_frequency_rows_retained=True,
        undefined_crossings_are_not_bridged_by_phase_unwrapping=True,
        scoped_to_declared_stimulus_history_not_global_LTI_proof=True,
        phase_or_group_delay_not_transport_delay=True)
    return result
def analyze():
    frozen,authorization=go('analyze');verify_role('h2-arm64');verify_role('reference')
    roles=['native-h2','h2-arm64','reference']
    if 'native-candidate' in authorization.get('analysis_roles',[]):verify_native('candidate');roles.append('native-candidate')
    directory=OUT/'analysis-complete';directory.mkdir(exist_ok=False);rows=p.read(OUT/'RECORDS.json')['records'];raw=[];onsets=[]
    try:
      for row in rows:
        target=load(row['outputs']['reference'],row)
        raw.append(dict(key=row['key'],rate=row['rate'],block=row['block'],mode=row['mode'],color=row['color'],
            metrics={role:metric(load(row['outputs'][role],row),target) for role in roles if role!='reference'}))
      for job in p.read(OUT/'JOBS.json')['jobs']:
       for case in job['cases']:
        for role in roles:
            matched=[row for row in rows if row['job']==job['name'] and row['case']==case]
            assert len(matched)==2
            byname={Path(row['input']).name:row for row in matched};row=byname['probe.wav']
            sub=directory/role/job['name']/case;sub.mkdir(parents=True)
            diagnostic=pair_diagnostic(load(row['outputs'][role],row),load(byname['control.wav']['outputs'][role],row),row,sub)
            p.dump(sub/'ONSET.json',diagnostic)
            onsets.append(dict(role=role,job=job['name'],case=case,rate=row['rate'],block=row['block'],mode=row['mode'],color=row['color'],diagnostic=diagnostic))
      p.dump(directory/'RESULTS.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),conditions=54,
          complete_raw_records=108,raw=raw,onsets=onsets,
          reported_latency_metadata={role:p.read(OUT/f'RENDER-{role}.json')['metadata'] for role in ('h2-arm64','reference')},
          raw_native_has_no_reported_latency_API=True,actual_candidate_VST_not_measured=True,
          any_unexpected_significant_lag_or_advance=any(row['diagnostic']['unexpected_significant_lag_or_advance'] for row in onsets),
          all_complete_raw_scores_at_original_positions=True,no_shift_alignment_padding_trim_or_fitted_gain=True,
          known_onset_extraction_and_probe_control_subtraction_are_diagnostics_only=True,
          no_model_correction_or_deployment=True,files=p.inventory(directory)))
      check()
    except Exception as error:failure('analysis',error);raise
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['check','native-h2','native-candidate','h2-arm64','reference','analyze']);args=parser.parse_args()
    if args.stage=='check':check();print('Source/input/artifact pins checked; no plugin or model load.')
    elif args.stage.startswith('native-'):native(args.stage.removeprefix('native-'))
    elif args.stage=='analyze':analyze()
    else:render(args.stage)
