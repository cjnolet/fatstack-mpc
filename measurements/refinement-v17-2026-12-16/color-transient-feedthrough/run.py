#!/usr/bin/env python3
"""Frozen staged public-audio executor. No build, fit, alignment or production edit."""
from pathlib import Path
import argparse,ctypes,json,subprocess,sys
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
import prepare as p
import predicates as ck
import scalar_math as sm
OUT=p.OUT;COUNT=1776
def check():
    f=p.read(OUT/'FROZEN-BEFORE.json');p.verify(f['files'])
    assert f['records_per_role']==COUNT and f['shared_inputs']==148
    assert p.sha(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==p.RAW_SHA
    return f
def go(stage):
    f=check();a=p.read(OUT/'ROOT-GO.json')
    assert a['frozen_before_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and stage in a['stages']
    review=Path(a['independent_source_review']['path'])
    assert p.sha(review)==a['independent_source_review']['sha256']
    reviewed=p.read(review)
    assert reviewed['all_required_source_controls_pass'] is True
    assert reviewed['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json')
    if stage!='synthetic':
        s=p.read(OUT/'SYNTHETIC-RESULTS.json')
        assert p.sha(OUT/'SYNTHETIC-RESULTS.json')==a['synthetic_receipt_sha256']
        assert s['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and s['all_pass']
    if stage in ('h0-arm64','reference','analyze'):
        assert a['native_h0_receipt_sha256']==p.sha(OUT/'NATIVE-h0.json')
    if stage in ('reference','analyze'):
        assert a['h0_actual_receipt_sha256']==p.sha(OUT/'RENDER-h0-arm64.json')
    if stage=='analyze':assert a['reference_receipt_sha256']==p.sha(OUT/'RENDER-reference.json')
    return f,a
def snapshot_go(stage):
    source=OUT/'ROOT-GO.json';destination=OUT/f'AUTHORIZATION-{stage}.json'
    with destination.open('xb') as stream:stream.write(source.read_bytes())
    return p.sha(destination)
def fail(stage,error):
    path=OUT/f'{stage}-FAILURE.json'
    if not path.exists():p.dump(path,dict(stage=stage,error=repr(error),
        partial_outputs_preserved=True,no_automatic_retry_variant_or_correction=True))
def native_receipt(role):return OUT/('NATIVE-h0.json' if role=='native-h0' else 'NATIVE-negative-control.json')
def library(role,f,a):
    if role=='native-h0':return Path(f['bindings']['native_h2'])
    # Optional archived failed H1 only; no discovery, compile or default execution.
    binding=a['archived_negative_control'];receipt=Path(binding['compile_receipt_file'])
    assert p.sha(receipt)==binding['compile_receipt_sha256']
    build=p.read(receipt);path=Path(binding['library_file'])
    expected=p.V16/'current-corrector-runtime/current-corrector/render.dylib'
    assert path.resolve()==expected.resolve()==Path(build['library_file']).resolve()
    assert p.sha(path)==binding['library_sha256']==build['library_sha256']
    assert build['source_sha256']=='0987871d4e063ea1161576e9294b57bf117b24c75259e1dd39632805569eeb19'
    source_review=Path(binding['source_review_file'])
    assert p.sha(source_review)==binding['source_review_sha256']=='ae078b852d2a69c9a621d11559dac1b9ac186725e9f5cf5c0d7f16e6c60f9865'
    rejection=Path(binding['broad_rejection_file'])
    assert p.sha(rejection)==binding['broad_rejection_sha256']
    assert p.read(rejection)['all_known_data_gates_pass'] is False
    return path

def synthetic():
    go('synthetic');authorization=snapshot_go('synthetic')
    controls=sm.synthetic()
    curve=[dict(age=i,within_unit_binade=True,proxy_word=f'{0x3f800000+i+1:08x}') for i in range(-1,128)]
    assert all(r['constant_raw_word_increment'] is True for r in sm.increment_rows(curve))
    changed=[dict(r) for r in curve];changed[5]['proxy_word']=f'{0x3f800007:08x}'
    assert sm.increment_rows(changed)[0]['constant_raw_word_increment'] is False
    changed[5]['within_unit_binade']=False
    assert sm.increment_rows(changed)[0]['constant_raw_word_increment'] is None
    zero=np.zeros((16,2),np.float32);pulse=zero.copy();pulse[5,0]=np.float32(2.**-20)
    probe_timing=ck.timing(pulse,zero,5)
    assert probe_timing['first_significant_offset']==0 and probe_timing['per_channel'][0]['first_significant_offset']==0
    assert probe_timing['full_stereo_prefix']['byte_exact'] and probe_timing['peak_offset']==0
    for block in p.BLOCKS:
        calls=p.calls(block);chunks=p.chunks(block)
        assert calls[0]['begin']==0 and calls[-1]['end']==p.FRAMES
        assert all(0<c['end']-c['begin']<=block for c in calls)
        assert all(0<end-begin<=64 for begin,end,_ in chunks)
        assert all(any(c['begin']==event for c in calls) for event in (p.NOOP,p.STEP))
        assert all(sum(begin<=p.STEP+age<end for begin,end,_ in chunks)==1 for age in p.AGES)
    check();p.dump(OUT/'SYNTHETIC-RESULTS.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
        authorization_sha256=authorization,all_pass=controls['all_pass'],scalar_controls=controls,
        callback_chunk_and_event_metadata_controls_pass=True,no_DSP_plugin_or_actual_audio_read=True))

def native_worker(role,jobname):
    f,a=go(role);job=next(j for j in p.jobs() if j['name']==jobname);libpath=library(role,f,a);libhash=p.sha(libpath)
    destination=OUT/'renders'/role/jobname;assert not destination.exists()
    lib=ctypes.CDLL(str(libpath));fn=lib.render_schedule
    fs=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ins=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    fn.argtypes=[ctypes.c_int,fs,fs,fs,ctypes.c_int,ins,fs,ctypes.c_int,ctypes.c_double];fn.restype=ctypes.c_int
    for call in job['native_calls']:
      for index,probe in enumerate(sorted(p.PROBES)):
        x=ck.load(Path(job['input'])/probe);y=np.full_like(x,np.nan)
        status=fn(p.FRAMES,x,y,np.ascontiguousarray(call['initial'],np.float32),2,
            np.ascontiguousarray(call['event_frames'],np.int32),np.ascontiguousarray(call['event_values'],np.float32),
            job['block'],float(p.RATE))
        assert status==0 and np.isfinite(y).all(),(jobname,call['case'],probe,status)
        path=destination/call['case']/probe;path.parent.mkdir(parents=True,exist_ok=True);assert not path.exists()
        wavfile.write(path,p.RATE,y);assert ck.load(path).tobytes()==y.tobytes()
        if index%32==0:print(role,jobname,call['case'],index,'/',len(p.PROBES),flush=True)
    check();assert p.sha(libpath)==libhash
    p.dump(OUT/f'{role}-{jobname}-WORKER.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
        role=role,job=jobname,library_file=str(libpath),library_sha256=libhash,
        fresh_process_for_job=True,fresh_DSP_per_file=True,case_order=['quarter','eighth'],
        lexical_probe_order=sorted(p.PROBES),events_applied_before_callback=True,files=p.inventory(destination)))

def native(role):
    f,a=go(role);libpath=library(role,f,a);authorization=snapshot_go(role)
    assert not (OUT/'renders'/role).exists();attempts=[]
    try:
      for job in p.jobs():
        command=[sys.executable,'-B',str(OUT/'run.py'),'_native-worker','--role',role,'--job',job['name']]
        log=OUT/f'{role}-{job["name"]}.log'
        with log.open('x') as stream:result=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT)
        attempt=dict(job=job['name'],command=command,returncode=result.returncode,log_file=str(log),log_sha256=p.sha(log))
        p.dump(OUT/f'{role}-{job["name"]}-ATTEMPT.json',attempt);attempts.append(attempt)
        assert result.returncode==0,(role,job['name'])
        print(role,job['name'],'finished',flush=True)
      controls=ck.preflight(role);check()
      p.dump(native_receipt(role),dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
          authorization_sha256=authorization,role=role,outputs=COUNT,attempts=attempts,
          library_file=str(libpath),library_sha256=p.sha(libpath),files=p.inventory(OUT/'renders'/role),
          preflight=controls,preflight_all_pass=controls['all_pass'],
          optional_failed_model_negative_control_only=role==p.OPTIONAL_ROLE,no_build_or_actual_host_run=True))
      if role=='native-h0':assert controls['all_pass'],'H0 native instrument failure blocks actual/reference stages.'
    except Exception as error:fail(role,error);raise

def verify_native(role='native-h0'):
    check();receipt=p.read(native_receipt(role))
    assert receipt['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and receipt['outputs']==COUNT
    p.verify(receipt['files']);p.verify(receipt['preflight']['files'])
    assert p.inventory(OUT/'renders'/role)==receipt['files']
    if role=='native-h0':assert receipt['preflight_all_pass'] is True
    return receipt
def bits(x):return int(np.float32(x).view(np.uint32))
def same(a,b):assert set(a)==set(b) and all(bits(a[k])==bits(b[k]) for k in a),(a,b)
def metadata(role,job,f):
    output=[];cases=p.read(job['reference_plan' if role=='reference' else 'own_plan'])['cases']
    for case in cases:
        folder=OUT/'renders'/role/job['name']/case['name'];file=folder/'manifest.json';m=p.read(file)
        expected=f['bindings']['reference_bundle' if role=='reference' else 'h2_bundle']
        assert Path(m['plugin']).resolve()==Path(expected).resolve()
        assert m['plugin_name']==('SausageFattener' if role=='reference' else 'Fatstack')
        assert m['plugin_version']==('1.4.1.0' if role=='reference' else '0.2.9')
        assert m['sample_rate']==p.RATE and m['buffer_size']==job['block'] and m['warmup_cycles']==0
        assert m['host']=='JUCE 8.0.12' and m['latency_compensation'] is False
        same(m['normalized_parameters'],case['parameters'])
        assert len(m['automation_events'])==2
        for actual,event in zip(m['automation_events'],case['events']):
            assert actual['frame']==event['frame'];same(actual['parameters'],event['parameters'])
        assert [str(x['id']) for x in m['actual_parameters']]==f['public_parameter_ids']['reference' if role=='reference' else 'h2-arm64']
        for name,value in case['parameters'].items():
            hits=[x for x in m['actual_parameters'] if x['id']==name or x['name']==name]
            assert len(hits)==1 and bits(hits[0]['normalized'])==bits(value)
        if role=='h0-arm64':assert all(bits(x['normalized'])==0 for x in m['actual_parameters'] if x['name'] in ('Bypass','Program'))
        assert [x['file'] for x in m['files']]==sorted(p.PROBES)
        assert {x.name for x in folder.glob('*.wav')}==set(p.PROBES) and not list(folder.glob('*.tmp*'))
        for item in m['files']:
            assert item['frames']==p.FRAMES and item['latency_samples']==0
            assert Path(item['input']).resolve()==(Path(job['input'])/item['file']).resolve()
            a=ck.load(folder/item['file']);assert bits(item['peak'])==bits(np.max(np.abs(a)))
        output.append(dict(job=job['name'],case=case['name'],manifest_file=str(file),sha256=p.sha(file),
            all_metadata_checks_pass=True,host_reported_latency_samples=0,
            reported_latency_is_not_a_measured_onset=True,lexical_files_fresh_instance_each=True))
    return output

def verify_role(role):
    check();verify_native();receipt=p.read(OUT/f'RENDER-{role}.json')
    assert receipt['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and receipt['outputs']==COUNT
    assert receipt['native_h0_receipt_sha256']==p.sha(OUT/'NATIVE-h0.json')
    p.verify(receipt['files']);p.verify(receipt['preflight']['files'])
    assert p.inventory(OUT/'renders'/role)==receipt['files']
    if role=='h0-arm64':assert receipt['native_parity_all1776_exact'] is True and receipt['preflight_all_pass'] is True
    return receipt

def render(role):
    f,a=go(role);verify_native()
    if role=='reference':verify_role('h0-arm64')
    authorization=snapshot_go(role);assert not (OUT/'renders'/role).exists();attempts=[]
    try:
      for job in p.jobs():
        command=['/usr/bin/arch','-arm64',f['bindings']['host'],'--plugin',
            f['bindings']['reference_bundle' if role=='reference' else 'h2_bundle'],
            '--input',job['input'],'--output',str(OUT/'renders'/role/job['name']),
            '--plan',job['reference_plan' if role=='reference' else 'own_plan'],
            '--sample-rate',str(p.RATE),'--block-size',str(job['block'])]
        log=OUT/f'{role}-{job["name"]}.log'
        with log.open('x') as stream:result=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT)
        attempt=dict(job=job['name'],command=command,returncode=result.returncode,log_file=str(log),log_sha256=p.sha(log))
        p.dump(OUT/f'{role}-{job["name"]}-ATTEMPT.json',attempt);attempts.append(attempt)
        assert result.returncode==0,(role,job['name'])
        print(role,job['name'],'finished',flush=True)
      meta=[row for job in p.jobs() for row in metadata(role,job,f)]
      parity=True if role=='h0-arm64' else None;parity_rows=[]
      if role=='h0-arm64':
        for row in p.records():
            a,b=ck.load(row['outputs'][role]),ck.load(row['outputs']['native-h0'])
            exact=a.tobytes()==b.tobytes();parity &= exact
            parity_rows.append(dict(key=row['key'],word_exact=exact,words=int(a.size)))
      controls=ck.preflight(role);check()
      p.dump(OUT/f'RENDER-{role}.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
          authorization_sha256=authorization,native_h0_receipt_sha256=p.sha(OUT/'NATIVE-h0.json'),
          outputs=COUNT,attempts=attempts,metadata=meta,native_parity_all1776_exact=parity,
          native_parity_rows=parity_rows,preflight=controls,preflight_all_pass=controls['all_pass'],
          files=p.inventory(OUT/'renders'/role),no_compensation_fit_alignment_or_correction=True))
      if role=='h0-arm64':assert parity and controls['all_pass'],'H0 actual parity/instrument failure blocks reference.'
    except Exception as error:fail(role,error);raise

def analyze():
    f,a=go('analyze');verify_native();verify_role('h0-arm64');reference=verify_role('reference')
    authorization=snapshot_go('analyze');folder=OUT/'analysis';folder.mkdir(exist_ok=False)
    roles=list(p.ROLES)
    if a.get('include_archived_negative_control',False):
        assert a['negative_control_receipt_sha256']==p.sha(native_receipt(p.OPTIONAL_ROLE))
        verify_native(p.OPTIONAL_ROLE);roles.append(p.OPTIONAL_ROLE)
    try:
      primary=[];negative=[]
      for index,row in enumerate(p.records()):
        if index%32==0:print('raw analysis',index,'/',COUNT,flush=True)
        baseline=ck.load(row['outputs']['h0-arm64']);observed=ck.load(row['outputs']['reference'])
        pulse=row['pulse_frame'];windows=dict(prime=(0,p.PRIME),settled_pre_step=(p.PRIME,p.STEP),post_step=(p.STEP,p.FRAMES))
        if pulse is not None:
            windows.update(full_prefix=(0,pulse),response=(pulse,pulse+p.RESPONSE),
                extra_tail=(pulse+p.RESPONSE,pulse+p.RESPONSE+p.EXTRA))
        primary.append(dict(key=row['key'],block=row['block'],repeat=row['repeat'],scalar=row['scalar'],age=row['age'],
            complete=ck.metric(baseline,observed),per_channel=[ck.metric(baseline[:,c],observed[:,c]) for c in range(2)],
            windows={name:ck.metric(baseline[lo:hi],observed[lo:hi]) for name,(lo,hi) in windows.items()}))
        if p.OPTIONAL_ROLE in roles:
            predicted=ck.load(row['outputs'][p.OPTIONAL_ROLE]);negative.append(dict(key=row['key'],complete=ck.metric(predicted,observed)))
      curves=[]
      for role in roles:
        receipt=p.read(native_receipt(role)) if role.startswith('native-') else p.read(OUT/f'RENDER-{role}.json')
        detail=p.read(receipt['preflight']['details_file']);eligible=detail['all_pass']
        reasons=[name for name,passed in detail['gates'].items() if not passed]
        for job in p.jobs():
          for scalar,*_ in p.SCALARS:
            rows=sorted([r for r in detail['first_sample_rows'] if r['job']==job['name'] and r['scalar']==scalar],key=lambda r:r['age'])
            assert len(rows)==147
            anchor=rows[0];at_zero=rows[1]
            assert anchor['age']==-1 and at_zero['age']==0
            prestep=dict(prestep_age=-1,poststep_age=0,
                proxy_value_difference=at_zero['proxy_value']-anchor['proxy_value'],
                raw_proxy_word_increment=(int(at_zero['proxy_word'],16)-int(anchor['proxy_word'],16))
                    if at_zero['proxy_word'] is not None and anchor['proxy_word'] is not None else None,
                both_in_unit_binade=at_zero['within_unit_binade'] and anchor['within_unit_binade'])
            curves.append(dict(role=role,job=job['name'],block=job['block'],repeat=job['repeat'],scalar=scalar,
                all_causal_timecurve_interpretation_eligible=eligible,global_ineligibility_reasons=reasons,
                raw_rows_retained_even_when_ineligible=rows,dense_increment_descriptions=sm.increment_rows(rows),
                explicit_prestep_to_age_zero=prestep,
                first_proxy_not_private_b0=True,no_fitted_delta_precision_clock_or_coefficient=True))
      crossblock=[]
      for role in roles:
       for repeat in p.REPEATS:
        for scalar,*_ in p.SCALARS:
         for left,right in ((64,127),(64,128)):
            aa=next(c for c in curves if c['role']==role and c['repeat']==repeat and c['scalar']==scalar and c['block']==left)
            bb=next(c for c in curves if c['role']==role and c['repeat']==repeat and c['scalar']==scalar and c['block']==right)
            pairs=[]
            for u,v in zip(aa['raw_rows_retained_even_when_ineligible'],bb['raw_rows_retained_even_when_ineligible']):
                assert u['age']==v['age']
                pairs.append(dict(age=u['age'],left_proxy_word=u['proxy_word'],right_proxy_word=v['proxy_word'],
                    proxy_words_available=u['proxy_word'] is not None and v['proxy_word'] is not None,
                    proxy_words_equal=u['proxy_word']==v['proxy_word'] if u['proxy_word'] is not None and v['proxy_word'] is not None else None,
                    raw_proxy_value_difference=u['proxy_value']-v['proxy_value']))
            changed=[r['age'] for r in pairs if r['proxy_words_equal'] is False]
            crossblock.append(dict(role=role,repeat=repeat,scalar=scalar,blocks=[left,right],all147_ages=pairs,
                first_differing_age=changed[0] if changed else None,proxy_word_difference_count=len(changed),
                unavailable_proxy_word_pair_count=sum(not r['proxy_words_available'] for r in pairs),
                maximum_absolute_public_proxy_difference=max(abs(r['raw_proxy_value_difference']) for r in pairs),
                causal_interpretation_eligible=aa['all_causal_timecurve_interpretation_eligible'] and bb['all_causal_timecurve_interpretation_eligible'],
                no_output_alignment_fit_or_private_clock_inference=True))
      check()
      p.dump(folder/'RESULTS.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),authorization_sha256=authorization,
          primary=primary,optional_archived_failed_negative_control_raw_scores=negative,curves=curves,
          fixed_cross_host_block_public_proxy_comparisons=crossblock,
          charts_are_separate_from_immutable_raw_scores=True,
          reference_instrument_pass=reference['preflight_all_pass'],all_original_stereo_samples_preserved=True,
          no_output_alignment_gainfit_tracecorrection_LUT_model_variant_or_private_architecture_selection=True))
      charts_ok=False
      try:
        import plots
        figures=plots.render(curves,folder)
        p.dump(folder/'PLOTS.json',dict(files=figures,raw_results_sha256=p.sha(folder/'RESULTS.json')))
        charts_ok=True
      except Exception as chart_error:
        p.dump(folder/'PLOTS-FAILURE.json',dict(error=repr(chart_error),raw_results_preserved=True,
            raw_results_sha256=p.sha(folder/'RESULTS.json'),partial_charts_retained=True,no_numerical_retune=True))
      check();p.dump(folder/'ANALYSIS-COMPLETE.json',dict(raw_results_file=str(folder/'RESULTS.json'),
          raw_results_sha256=p.sha(folder/'RESULTS.json'),raw_analysis_complete=True,charts_complete=charts_ok,
          all_saved_analysis_files=p.inventory(folder),no_model_or_waveform_correction=True))
    except Exception as error:fail('analyze',error);raise

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=('synthetic','native-h0','native-negative-control','_native-worker','h0-arm64','reference','analyze'))
    parser.add_argument('--role',choices=('native-h0','native-negative-control'));parser.add_argument('--job')
    args=parser.parse_args()
    if args.stage=='_native-worker':
        assert args.role is not None and args.job in [j['name'] for j in p.jobs()]
        native_worker(args.role,args.job)
    elif args.stage.startswith('native-'):native(args.stage)
    elif args.stage in ('h0-arm64','reference'):render(args.stage)
    else:globals()[args.stage]()
