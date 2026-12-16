#!/usr/bin/env python3
"""Root-gated retained-artifact runner. Never builds, fits, aligns or corrects DSP."""
from pathlib import Path
import argparse, ctypes, math, subprocess, sys
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
import prepare as p
import checks
OUT=p.OUT

def check():
    frozen=p.read(OUT/'FROZEN-BEFORE.json');p.verify(frozen['files'])
    assert frozen['raw_source_sha256']==p.RAW_SHA and frozen['records_per_role']==8
    assert p.sha(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==p.RAW_SHA
    return frozen

def go(stage):
    frozen=check();a=p.read(OUT/'ROOT-GO.json')
    assert a['frozen_before_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and stage in a['stages']
    review=Path(a['independent_review']['path'])
    assert p.sha(review)==a['independent_review']['sha256']
    assert p.read(review)['all_required_source_controls_pass'] is True
    if stage!='synthetic':
        assert a['synthetic_receipt_sha256']==p.sha(OUT/'SYNTHETIC-RESULTS.json')
        synthetic_receipt=p.read(OUT/'SYNTHETIC-RESULTS.json')
        assert synthetic_receipt['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json')
        assert synthetic_receipt['controls']['all_pass'] is True
    if stage in ('h2-arm64','reference','analyze'):
        assert a['native_lock_sha256']==p.sha(OUT/'NATIVE-h2.json')
    if stage in ('reference','analyze'):
        assert a['h2_receipt_sha256']==p.sha(OUT/'RENDER-h2-arm64.json')
    if stage=='analyze':assert a['reference_receipt_sha256']==p.sha(OUT/'RENDER-reference.json')
    return frozen,a

def failure(stage,error):
    path=OUT/(stage+'-FAILURE.json')
    if not path.exists():p.dump(path,dict(stage=stage,error=repr(error),
        partial_outputs_preserved=p.inventory(OUT/'renders'),no_retry_retune_or_overwrite=True))

def synthetic():
    go('synthetic')
    p.dump(OUT/'SYNTHETIC-RESULTS.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
        controls=checks.synthetic(),no_output_WAV_or_model_loaded=True))

def metric(a,b):
    assert a.shape==b.shape
    d=a.astype(np.float64)-b.astype(np.float64);absolute=np.abs(d)
    rms=float(np.sqrt(np.mean(d*d)));reference_rms=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    u,v=a.view(np.uint32),b.view(np.uint32)
    ur=np.where(u&0x80000000,~u,u^0x80000000).astype(np.int64)
    vr=np.where(v&0x80000000,~v,v^0x80000000).astype(np.int64)
    return dict(samples=int(a.size),max_FS=float(np.max(absolute)),RMS_FS=rms,
        reference_RMS_FS=reference_rms,relative_RMS=rms/reference_rms if reference_rms else (0. if rms==0 else None),
        relative_RMS_undefined=reference_rms==0 and rms!=0,exact_words=int(np.count_nonzero(u==v)),
        byte_exact=a.tobytes()==b.tobytes(),count_above_1e_6=int(np.count_nonzero(absolute>1e-6)),
        maximum_ordered_Float_distance_including_zeros=int(np.max(np.abs(ur-vr))))

def timing(probe,zero,onset):
    difference=probe.astype(np.float64)-zero.astype(np.float64)
    absolute=np.abs(difference);threshold=max(1e-12,p.AMPLITUDE*1e-7)
    def first(mask):
        values=np.flatnonzero(mask)
        return int(values[0]) if len(values) else None
    exact=first(np.any(probe.view(np.uint32)!=zero.view(np.uint32),axis=1))
    significant=first(np.any(absolute>=threshold,axis=1))
    peak_frame,peak_channel=map(int,np.unravel_index(np.argmax(absolute),absolute.shape))
    offset=significant-onset if significant is not None else None
    return dict(known_input_pulse_frame=onset,fixed_significance_threshold_FS=threshold,
        first_exact_word_difference_frame=exact,first_exact_word_difference_offset=exact-onset if exact is not None else None,
        first_significant_difference_frame=significant,signal_significant_onset_offset=offset,
        unexpected_significant_onset_offset=offset!=0,
        prefix_words_equal=probe[:onset].tobytes()==zero[:onset].tobytes(),
        complete_before_pulse=metric(probe[:onset],zero[:onset]),
        peak_frame=peak_frame,peak_channel=peak_channel,peak_offset_samples=peak_frame-onset,
        peak_difference_FS=float(absolute[peak_frame,peak_channel]),
        per_channel=[dict(first_exact=first(probe[:,c].view(np.uint32)!=zero[:,c].view(np.uint32)),
            first_significant=first(absolute[:,c]>=threshold)) for c in range(2)],
        no_fitted_lag_shift_or_latency_correction=True,
        tiny_exact_prefix_changes_not_assumed_to_be_causal_audio_transport=True)

def native_worker(jobname):
    frozen,_=go('native');job=next(j for j in p.jobs() if j['name']==jobname)
    library=Path(frozen['bindings']['native_h2']);library_hash=p.sha(library)
    lib=ctypes.CDLL(str(library));fn=lib.render_schedule
    fs=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
    integers=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    fn.argtypes=[ctypes.c_int,fs,fs,fs,ctypes.c_int,integers,fs,ctypes.c_int,ctypes.c_double];fn.restype=ctypes.c_int
    folder=OUT/'renders/native-h2'/jobname;assert not folder.exists()
    rows=[]
    for row in [r for r in p.records() if r['job']==jobname]:
        x=checks.load(row['input']);y=np.full_like(x,np.nan)
        status=fn(p.FRAMES,x,y,np.ascontiguousarray(job['initial'],np.float32),1,
            np.ascontiguousarray(job['event_frames'],np.int32),np.ascontiguousarray(job['event_values'],np.float32),
            p.BLOCK,float(p.RATE))
        assert status==0 and np.isfinite(y).all(),(row['key'],status)
        path=Path(row['outputs']['native-h2']);path.parent.mkdir(parents=True,exist_ok=True)
        assert not path.exists();wavfile.write(path,p.RATE,y)
        assert checks.load(path).tobytes()==y.tobytes()
        rows.append(dict(key=row['key'],path=str(path),sha256=p.sha(path),status=status))
    check();assert p.sha(library)==library_hash
    p.dump(OUT/f'NATIVE-WORKER-{jobname}.json',dict(job=jobname,source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
        library=str(library),library_sha256=library_hash,records=rows,fresh_process_per_repeat=True,
        fresh_DSP_instance_per_render_schedule_call=True,files=p.inventory(folder)))

def native():
    frozen,_=go('native');assert not (OUT/'renders').exists()
    attempts=[]
    try:
      for job in p.REPEATS:
        command=[sys.executable,'-B',str(OUT/'run.py'),'_native-worker','--job',job]
        log=OUT/f'native-{job}.log'
        with log.open('x') as stream:result=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT)
        attempt=dict(job=job,command=command,returncode=result.returncode,log=str(log),log_sha256=p.sha(log))
        p.dump(OUT/f'native-{job}-ATTEMPT.json',attempt);attempts.append(attempt)
        assert result.returncode==0,(job,result.returncode)
      controls=checks.preflight('native-h2');check()
      p.dump(OUT/'NATIVE-h2.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),outputs=8,
        attempts=attempts,preflight=controls,preflight_all_pass=controls['all_pass'],
        no_build=True,actual_outputs_absent=True,files=p.inventory(OUT/'renders/native-h2')))
      assert controls['all_pass'],'Native preflight failed; no actual H2 or reference output authorized.'
    except Exception as error:failure('native',error);raise

def verify_native():
    check();receipt=p.read(OUT/'NATIVE-h2.json')
    assert receipt['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and receipt['outputs']==8
    assert receipt['preflight_all_pass'] is True;p.verify(receipt['files'])
    assert p.inventory(OUT/'renders/native-h2')==receipt['files']
    return receipt

def bits(x):return int(np.float32(x).view(np.uint32))
def same_parameters(a,b):
    assert set(a)==set(b) and all(bits(a[k])==bits(b[k]) for k in a),(a,b)

def metadata(role,job,frozen):
    case=p.read(job['reference_plan' if role=='reference' else 'own_plan'])['cases'][0]
    folder=OUT/'renders'/role/job['name']/'quarter';path=folder/'manifest.json';m=p.read(path)
    bundle=frozen['bindings']['reference_bundle' if role=='reference' else 'h2_bundle']
    assert Path(m['plugin']).resolve()==Path(bundle).resolve()
    assert m['plugin_name']==('SausageFattener' if role=='reference' else 'Fatstack')
    assert m['plugin_version']==('1.4.1.0' if role=='reference' else '0.2.9')
    assert m['sample_rate']==p.RATE and m['buffer_size']==p.BLOCK and m['warmup_cycles']==0
    assert m['host']=='JUCE 8.0.12' and m['latency_compensation'] is False
    same_parameters(m['normalized_parameters'],case['parameters'])
    assert len(m['automation_events'])==1 and m['automation_events'][0]['frame']==p.NOOP
    same_parameters(m['automation_events'][0]['parameters'],case['events'][0]['parameters'])
    assert [str(x['id']) for x in m['actual_parameters']]==frozen['public_parameter_ids'][role]
    for name,value in case['parameters'].items():
        hits=[x for x in m['actual_parameters'] if x['id']==name or x['name']==name]
        assert len(hits)==1 and bits(hits[0]['normalized'])==bits(value)
    if role=='h2-arm64':assert all(bits(x['normalized'])==0 for x in m['actual_parameters'] if x['name'] in ('Bypass','Program'))
    assert {x['file'] for x in m['files']}==set(p.PROBES)
    assert {x.name for x in folder.glob('*.wav')}==set(p.PROBES) and not list(folder.glob('*.tmp*'))
    reports=[]
    for item in m['files']:
        assert item['frames']==p.FRAMES and item['latency_samples']==0
        assert Path(item['input']).resolve()==(Path(job['input'])/item['file']).resolve()
        a=checks.load(folder/item['file']);assert bits(item['peak'])==bits(np.max(np.abs(a)))
        reports.append(dict(file=item['file'],host_reported_latency_samples=item['latency_samples']))
    return dict(job=job['name'],manifest=str(path),sha256=p.sha(path),all_metadata_checks_pass=True,
        files=reports,reported_latency_not_a_measured_causal_onset=True)

def verify_role(role):
    check();verify_native();receipt=p.read(OUT/f'RENDER-{role}.json')
    assert receipt['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and receipt['outputs']==8
    assert receipt['native_lock_sha256']==p.sha(OUT/'NATIVE-h2.json');p.verify(receipt['files'])
    assert p.inventory(OUT/'renders'/role)==receipt['files']
    if role=='h2-arm64':
        assert receipt['native_parity_all8_exact'] is True and receipt['preflight_all_pass'] is True
    return receipt

def render(role):
    frozen,_=go(role);verify_native()
    if role=='reference':verify_role('h2-arm64')
    assert not (OUT/'renders'/role).exists();attempts=[]
    try:
      for job in p.jobs():
        command=['/usr/bin/arch','-arm64',frozen['bindings']['host'],'--plugin',
            frozen['bindings']['reference_bundle' if role=='reference' else 'h2_bundle'],
            '--input',job['input'],'--output',str(OUT/'renders'/role/job['name']),
            '--plan',job['reference_plan' if role=='reference' else 'own_plan'],
            '--sample-rate',str(p.RATE),'--block-size',str(p.BLOCK)]
        log=OUT/f'{role}-{job["name"]}.log'
        with log.open('x') as stream:result=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT)
        attempt=dict(job=job['name'],command=command,returncode=result.returncode,log=str(log),log_sha256=p.sha(log))
        p.dump(OUT/f'{role}-{job["name"]}-ATTEMPT.json',attempt);attempts.append(attempt)
        assert result.returncode==0,(role,job['name'])
      meta=[metadata(role,j,frozen) for j in p.jobs()];controls=checks.preflight(role)
      parity=all(checks.load(r['outputs'][role]).tobytes()==checks.load(r['outputs']['native-h2']).tobytes()
          for r in p.records()) if role=='h2-arm64' else None
      check();p.dump(OUT/f'RENDER-{role}.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
          native_lock_sha256=p.sha(OUT/'NATIVE-h2.json'),outputs=8,attempts=attempts,metadata=meta,
          preflight=controls,preflight_all_pass=controls['all_pass'],native_parity_all8_exact=parity,
          files=p.inventory(OUT/'renders'/role),no_compensation_alignment_or_model_change=True))
      if role=='h2-arm64':assert parity and controls['all_pass'],'Actual H2 preflight/parity failure blocks reference.'
    except Exception as error:failure(role,error);raise

def analyze():
    go('analyze');verify_native();verify_role('h2-arm64');verify_role('reference')
    folder=OUT/'analysis';folder.mkdir(exist_ok=False)
    try:
      primary=[];secondary=[]
      windows=dict(whole=(0,p.FRAMES),prime=(0,p.PRIME),pre_early=(p.PRIME,p.EARLY),
          early_probe=(p.EARLY,p.EARLY+p.LENGTH),between=(p.EARLY+p.LENGTH,p.LATE),
          late_probe=(p.LATE,p.LATE+p.LENGTH),extra_tail=(p.LATE+p.LENGTH,p.FRAMES))
      for row in p.records():
        a=checks.load(row['outputs']['h2-arm64']);b=checks.load(row['outputs']['reference'])
        primary.append(dict(key=row['key'],complete=metric(a,b),per_channel=[metric(a[:,c],b[:,c]) for c in range(2)],
            windows={name:metric(a[lo:hi],b[lo:hi]) for name,(lo,hi) in windows.items()}))
      for role in p.ROLES:
        print('analyze controls',role,flush=True)
        controls=checks.preflight(role);batches=[];matched_zero=[];timing_rows=[]
        for job in p.REPEATS:
          print('analyze diagnostics',role,job,flush=True)
          arrays={name:checks.load(OUT/'renders'/role/job/'quarter'/name) for name in p.PROBES}
          for name in p.PROBES:
            onset=p.LATE if name=='late.wav' else p.EARLY
            word_changes=np.any(arrays[name].view(np.uint32)!=arrays['zero.wav'].view(np.uint32),axis=1)
            indices=np.flatnonzero(word_changes)
            matched_zero.append(dict(job=job,probe=name,declared_first_input_pulse=onset if name!='zero.wav' else None,
                first_exact_word_difference_frame=int(indices[0]) if len(indices) else None,
                whole=metric(arrays[name],arrays['zero.wav']),
                before_declared_pulse=metric(arrays[name][:onset],arrays['zero.wav'][:onset]),
                differences_are_diagnostics_not_causal_transport_or_correction_traces=True))
          for name,onset in (('early.wav',p.EARLY),('late.wav',p.LATE)):
            timing_rows.append(dict(job=job,probe=name,diagnostic=timing(arrays[name],arrays['zero.wav'],onset)))
          c=checks.diagnostic('closure',arrays,folder/f'{role}-{job}-closure.csv.gz')
          t=checks.diagnostic('translation',arrays,folder/f'{role}-{job}-translation.csv.gz')
          batches.append(dict(job=job,closure=c,translation=t))
        cresolved=any(b['closure']['positive_nearest_zero_gap_count']>0 for b in batches)
        tresolved=any(b['translation']['positive_nearest_zero_gap_count']>0 for b in batches)
        tieonly=any(b[k]['tie_boundary_only_exclusion_count']>0 for b in batches for k in ('closure','translation'))
        secondary.append(dict(role=role,controls=controls,batches=batches,matched_zero_descriptive=matched_zero,
            timing=timing_rows,any_unexpected_significant_onset=any(r['diagnostic']['unexpected_significant_onset_offset'] for r in timing_rows),
            closure_positive_gap_resolved=cresolved,translation_positive_gap_resolved=tresolved,
            disposition=checks.interpretation(controls['all_pass'],cresolved,tresolved,tieonly),
            native_results_are_calibration_not_a_reference_internal_rounding_bound=role=='native-h2'))
      check();p.dump(folder/'RESULTS.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
          primary=primary,secondary=secondary,no_waveform_or_model_correction=True,
          primary_whole_raw_samples_original_levels_and_positions=True,
          no_fitted_shift_gain_trace_correction_coefficient_or_architecture_selection=True,
          closure_nonoverlap_limits_instantaneous_nonlinearity_sensitivity=True,
          right_guard_phase_private_background_state_and_hidden_rounding_remain_alternatives=True,
          full_sonic_identity_or_time_varying_coefficients_not_established=True))
    except Exception as error:failure('analysis',error);raise

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=('synthetic','native','_native-worker','h2-arm64','reference','analyze'))
    parser.add_argument('--job',choices=p.REPEATS);args=parser.parse_args()
    if args.stage=='_native-worker':
        if not args.job:parser.error('--job required')
        native_worker(args.job)
    elif args.stage in ('h2-arm64','reference'):render(args.stage)
    else:globals()[args.stage]()
