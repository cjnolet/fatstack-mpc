#!/usr/bin/env python3
"""Independent Root GO for inputs, native, actual, reference and analysis."""
from pathlib import Path
import argparse, ctypes, struct, subprocess, sys, traceback
import prepare as p

def check_job(job):
    assert len(job['probes'])==len(job['native_calls'])==1
    assert {q.name for q in Path(job['input']).iterdir()}==set(job['probes'])
    for field in ('own_plan','reference_plan'):
        cases=p.read(job[field])['cases'];assert len(cases)==1
        assert cases[0]['events']==[] and cases[0]['name']==job['native_calls'][0]['case']
    assert job['native_calls'][0]['event_frames']==job['native_calls'][0]['event_values']==[]

def native_worker(jobname):
    refs=p.authorize('native',worker=True);job=next(j for j in p.jobs() if j['name']==jobname);check_job(job)
    assert not (p.OUT/('WORKER-'+jobname+'.json')).exists()
    before=p.environment_check();error=post_error=None;after=None
    try:
        import numpy as np
        from scipy.io import wavfile
        import experiment as x
        p.verify(p.read(p.OUT/'RECEIPT-inputs.json')['files'])
        folder=p.OUT/'renders/native'/jobname;assert not folder.exists()
        library=ctypes.CDLL(refs['native_library']['path']);function=library.render_schedule
        floats=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
        function.argtypes=[ctypes.c_int,floats,floats,floats,ctypes.c_int,ints,floats,ctypes.c_int,ctypes.c_double];function.restype=ctypes.c_int
        for call in job['native_calls']:
            for probe in job['probes']:
                a=x.load(Path(job['input'])/probe);result=np.full_like(a,np.nan)
                destination=folder/call['case']/probe;destination.parent.mkdir(parents=True,exist_ok=True)
                try:
                    status=function(p.FRAMES,a,result,np.ascontiguousarray(call['initial'],np.float32),0,np.empty(0,np.int32),np.empty(0,np.float32),job['block'],float(p.RATE))
                    assert status==0 and np.isfinite(result).all(),(jobname,call['case'],probe,status)
                except BaseException:
                    with destination.with_suffix('.failed.npy').open('xb') as f:np.save(f,result,allow_pickle=False)
                    raise
                assert not destination.exists();wavfile.write(destination,p.RATE,result)
                assert x.load(destination).tobytes()==result.tobytes()
    except BaseException as caught:error=repr(caught);raise
    finally:
        try:after=p.environment_check();assert before==after
        except BaseException as caught:post_error=repr(caught)
        p.dump(p.OUT/('WORKER-'+jobname+'.json'),dict(**p.bindings(),job=jobname,call_error=error,post_error=post_error,before=before,after=after,
            files=p.inventory(p.OUT/'renders/native'/jobname),all_pass=error is None and post_error is None,fresh_process=True,fresh_DSP_per_file=True,no_events=True))
        if post_error is not None:raise RuntimeError(post_error)

def cache_control(role,job):
    if job['context']!='A':return None
    import experiment as x
    pins=p.read(p.OUT/'CACHE-CONTROLS.json');pin=pins['outputs'][role][job['name']]
    assert p.sha(pin['path'])==pin['sha256']
    actual=x.load(p.OUT/'renders'/role/job['name']/job['color_case']/'zero.wav');prior=x.load(pin['path'])
    row=dict(role=role,job=job['name'],prior=pin,**x.comparisons(actual,prior))
    p.dump(p.OUT/('CACHE-CONTROL-'+role+'-'+job['name']+'.json'),row)
    assert row['complete']['byte_exact'],'Old A cache mismatch blocks B/C; no tolerance fallback.'
    return row

def native(refs):
    assert not (p.OUT/'renders/native').exists();attempts=[];cache=[]
    for job in p.jobs():
        check_job(job)
        if job['context']!='A':assert len(cache)==4 and all(r['complete']['byte_exact'] for r in cache)
        command=[sys.executable,'-B',str(p.OUT/'run.py'),'_native-worker','--job',job['name']]
        log=p.OUT/('native-'+job['name']+'.log');returncode=error=None
        try:
            with log.open('x') as stream:r=subprocess.run(command,cwd=p.OUT,stdout=stream,stderr=subprocess.STDOUT,timeout=600)
            returncode=r.returncode
        except BaseException as caught:error=repr(caught);raise
        finally:
            row=dict(job=job['name'],command=command,returncode=returncode,error=error,log=str(log),log_sha256=p.sha(log),retained_outputs=p.inventory(p.OUT/'renders/native'/job['name']))
            p.dump(p.OUT/('ATTEMPT-native-'+job['name']+'.json'),row);attempts.append(row)
        assert returncode==0
        worker=p.read(p.OUT/('WORKER-'+job['name']+'.json'));assert worker['all_pass'] is True;p.verify(worker['files'])
        checked=cache_control('native',job)
        if checked is not None:cache.append(checked)
        if job['context']=='A':assert len(cache)<=4
        else:assert len(cache)==4 and all(r['complete']['byte_exact'] for r in cache)
    import experiment as x
    controls=x.technical_controls('native')
    return dict(**p.bindings(),all_pass=controls['all_pass'],outputs=12,attempts=attempts,technical_controls=controls,files=p.inventory(p.OUT/'renders/native'),predictions_frozen_before_actual_and_reference=True,all4_Aoldcachewords_exact=len(cache)==4 and all(r['complete']['byte_exact'] for r in cache),A_cache_rows=cache)

def word(v):return struct.pack('<f',v)
def same(a,b):assert list(a)==list(b) and all(word(a[k])==word(b[k]) for k in a),(a,b)

def metadata(role,job,refs):
    import numpy as np
    import experiment as x
    plan=p.read(job['reference_plan' if role=='reference' else 'own_plan'])['cases'];rows=[]
    for case in plan:
        folder=p.OUT/'renders'/role/job['name']/case['name'];path=folder/'manifest.json';m=p.read(path)
        assert Path(m['plugin']).resolve()==Path(refs['reference_bundle' if role=='reference' else 'actual_bundle']).resolve()
        assert m['plugin_name']==('SausageFattener' if role=='reference' else 'Fatstack')
        assert m['plugin_version']==('1.4.1.0' if role=='reference' else '0.2.9') and m['host']=='JUCE 8.0.12'
        assert m['sample_rate']==p.RATE and m['buffer_size']==job['block'] and m['warmup_cycles']==0 and m['latency_compensation'] is False
        same(m['normalized_parameters'],case['parameters']);assert m['automation_events']==[]
        assert [str(v['id']) for v in m['actual_parameters']]==refs['public_parameter_ids'][role]
        for name,value in case['parameters'].items():
            hits=[v for v in m['actual_parameters'] if str(v['id'])==name or v['name']==name]
            assert len(hits)==1 and word(hits[0]['normalized'])==word(value)
        if role=='actual':assert all(word(v['normalized'])==word(0.) for v in m['actual_parameters'] if v['name'] in ('Bypass','Program'))
        assert [v['file'] for v in m['files']]==job['probes']
        assert {v.name for v in folder.glob('*.wav')}==set(job['probes']) and not list(folder.glob('*.tmp*'))
        latency=[]
        for f in m['files']:
            assert f['frames']==p.FRAMES and Path(f['input']).resolve()==(Path(job['input'])/f['file']).resolve()
            a=x.load(folder/f['file']);assert word(f['peak'])==word(float(np.max(np.abs(a))))
            assert isinstance(f['latency_samples'],int) and f['latency_samples']>=0
            latency.append(dict(probe=f['file'],reported_latency_samples=f['latency_samples'],differs_from_prior_zero=f['latency_samples']!=0))
        rows.append(dict(repeat=job['name'],case=case['name'],manifest=str(path),sha256=p.sha(path),all_technical_checks_pass=True,
            latency_observations=latency,no_latency_compensation_or_inferred_lag=True))
    return rows

def actual_reference(role,refs):
    assert role in ('actual','reference') and not (p.OUT/'renders'/role).exists();attempts=[];cache=[]
    for job in p.jobs():
        check_job(job)
        if job['context']!='A':assert len(cache)==4 and all(r['complete']['byte_exact'] for r in cache)
        command=['/usr/bin/arch','-arm64',refs['host_binary']['path'],'--plugin',refs['reference_bundle' if role=='reference' else 'actual_bundle'],
            '--input',job['input'],'--output',str(p.OUT/'renders'/role/job['name']),'--plan',job['reference_plan' if role=='reference' else 'own_plan'],
            '--sample-rate',str(p.RATE),'--block-size',str(job['block'])]
        log=p.OUT/(role+'-'+job['name']+'.log');returncode=error=None
        try:
            with log.open('x') as stream:r=subprocess.run(command,cwd=p.OUT,stdout=stream,stderr=subprocess.STDOUT,timeout=600)
            returncode=r.returncode
        except BaseException as caught:error=repr(caught);raise
        finally:
            row=dict(job=job['name'],command=command,returncode=returncode,error=error,log=str(log),log_sha256=p.sha(log),retained_outputs=p.inventory(p.OUT/'renders'/role/job['name']))
            p.dump(p.OUT/('ATTEMPT-'+role+'-'+job['name']+'.json'),row);attempts.append(row)
        assert returncode==0
        if job['context']=='A':
            metadata(role,job,refs)
            cache.append(cache_control(role,job))
        else:assert len(cache)==4 and all(r['complete']['byte_exact'] for r in cache)
    import experiment as x
    primary=None
    if role=='reference':
        p.dump(p.OUT/'PRIMARY-SCORES.json',x.primary_scores());primary=dict(path=str(p.OUT/'PRIMARY-SCORES.json'),sha256=p.sha(p.OUT/'PRIMARY-SCORES.json'),retained_before_observation_controls=True)
    meta=[r for job in p.jobs() for r in metadata(role,job,refs)]
    parity=[]
    if role=='actual':
        for row in p.records():parity.append(dict(key=row['key'],**x.comparisons(x.load(row['outputs']['actual']),x.load(row['outputs']['native']))))
    exact=all(row['complete']['byte_exact'] for row in parity) if role=='actual' else None
    controls=x.technical_controls(role);files=p.inventory(p.OUT/'renders'/role)
    if primary:files[primary['path']]=primary['sha256']
    return dict(**p.bindings(),all_pass=controls['all_pass'] and (exact if role=='actual' else True),outputs=12,attempts=attempts,metadata=meta,
        technical_controls=controls,files=files,all12_native_words_exact=exact,native_parity_rows=parity,raw_primary_scores=primary,
        observational_zero_onset_RIGHT_headroom_or_even_findings_not_used_as_failure_gates=True,all4_Aoldcachewords_exact=len(cache)==4 and all(r['complete']['byte_exact'] for r in cache),A_cache_rows=cache)

def execute(stage):
    before=None;error=error_trace=post_error=None
    try:
        refs=p.authorize(stage);before=p.environment_check()
        with (p.OUT/('AUTHORIZATION-'+stage+'.json')).open('xb') as f:f.write((p.OUT/('ROOT-GO-'+stage+'.json')).read_bytes())
        if stage=='native':value=native(refs)
        elif stage in ('actual','reference'):value=actual_reference(stage,refs)
        else:
            import experiment as x
            value=x.inputs() if stage=='inputs' else x.analyze()
        value['authorization_sha256']=p.sha(p.OUT/('AUTHORIZATION-'+stage+'.json'))
        p.dump(p.OUT/('RECEIPT-'+stage+'.json'),value)
        assert value['all_pass'] is True,'Technical stage failure retained; no automatic retry.'
    except BaseException as caught:error=repr(caught);error_trace=traceback.format_exc()
    finally:
        try:p.environment_finish(stage,before,error)
        except BaseException as caught:post_error=repr(caught)
        if error is not None or post_error is not None:
            path=p.OUT/('FAILURE-'+stage+'.json')
            if not path.exists():p.dump(path,dict(**p.bindings(),stage=stage,call_error=error,traceback=error_trace,post_error=post_error,
                retained_outputs=p.inventory(p.OUT/'renders'),no_automatic_retry_variant_or_criterion_change=True))
    if error is not None or post_error is not None:raise RuntimeError((stage,error,post_error))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=p.STAGES+('_native-worker',));parser.add_argument('--job');args=parser.parse_args()
    if args.stage=='_native-worker':
        assert args.job in [j['name'] for j in p.jobs()];native_worker(args.job)
    else:execute(args.stage)
