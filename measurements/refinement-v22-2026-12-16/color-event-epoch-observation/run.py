#!/usr/bin/env python3
"""Separate Root-gated inputs/native/actual/reference/analysis; no build or variant."""
from pathlib import Path
import argparse,ctypes,json,subprocess,sys,traceback
import prepare as p
OUT=p.OUT

def receipt_fields():return dict(source_lock_sha256=p.sha(OUT/'SOURCE-LOCK.json'),source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'))
def native_worker(jobname):
    refs=p.authorize('native');job=next(job for job in p.jobs()if job['name']==jobname)
    before=p.environment_check();error=None;after=None;post_error=None;files={}
    try:
        import numpy as np
        from scipy.io import wavfile
        import predicates as ck
        p.verify(p.read(OUT/'RECEIPT-inputs.json')['files'])
        folder=OUT/'renders/native'/jobname;assert not folder.exists()
        library=ctypes.CDLL(refs['native_library']['path']);function=library.render_schedule
        floats=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');integers=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
        function.argtypes=[ctypes.c_int,floats,floats,floats,ctypes.c_int,integers,floats,ctypes.c_int,ctypes.c_double];function.restype=ctypes.c_int
        for call in job['native_calls']:
          for probe in sorted(p.PROBES):
            samples=ck.load(Path(job['input'])/probe);result=np.full_like(samples,np.nan)
            destination=folder/call['case']/probe;destination.parent.mkdir(parents=True,exist_ok=True)
            try:
                status=function(p.FRAMES,samples,result,np.ascontiguousarray(call['initial'],np.float32),len(call['event_frames']),np.ascontiguousarray(call['event_frames'],np.int32),np.ascontiguousarray(call['event_values'],np.float32),job['block'],float(p.RATE))
                assert status==0 and np.isfinite(result).all(),(jobname,call['case'],probe,status)
            except BaseException:
                with destination.with_suffix('.failed.npy').open('xb')as stream:np.save(stream,result,allow_pickle=False)
                raise
            assert not destination.exists();wavfile.write(destination,p.RATE,result);assert ck.load(destination).tobytes()==result.tobytes()
        files=p.inventory(folder)
    except BaseException as caught:error=repr(caught);raise
    finally:
        try:after=p.environment_check();assert before==after
        except BaseException as caught:post_error=repr(caught)
        p.dump(OUT/('WORKER-'+jobname+'.json'),dict(**receipt_fields(),job=jobname,call_error=error,post_error=post_error,before=before,after=after,files=files or p.inventory(OUT/'renders/native'/jobname),
            all_pass=error is None and post_error is None,fresh_process_per_job=True,fresh_DSP_per_file=True,all_three_event_cuts_preserved=True))
        if post_error is not None:raise RuntimeError(post_error)

def native(refs):
    assert not(OUT/'renders/native').exists();attempts=[]
    for job in p.jobs():
        command=[sys.executable,'-B',str(OUT/'run.py'),'_native-worker','--job',job['name']]
        log=OUT/('native-'+job['name']+'.log');returncode=None;error=None
        try:
            with log.open('x')as stream:result=subprocess.run(command,cwd=OUT,stdout=stream,stderr=subprocess.STDOUT,timeout=600)
            returncode=result.returncode
        except BaseException as caught:error=repr(caught);raise
        finally:
            row=dict(job=job['name'],command=command,returncode=returncode,error=error,log=str(log),log_sha256=p.sha(log),retained_outputs=p.inventory(OUT/'renders/native'/job['name']))
            p.dump(OUT/('ATTEMPT-native-'+job['name']+'.json'),row);attempts.append(row)
        assert returncode==0,(job['name'],returncode)
        worker=p.read(OUT/('WORKER-'+job['name']+'.json'));assert worker['all_pass']is True;p.verify(worker['files'])
    import predicates as ck
    controls=ck.preflight('native')
    return dict(**receipt_fields(),all_pass=controls['all_pass'],outputs=p.COUNT,attempts=attempts,controls=controls,files=p.inventory(OUT/'renders/native'),predictions_frozen_before_actual_and_reference=True,no_build_or_new_model=True)

def bits(value):
    import struct
    return struct.pack('<f',value)
def same(left,right):assert list(left)==list(right)and all(bits(left[key])==bits(right[key])for key in left),(left,right)
def metadata(role,job,refs):
    import numpy as np
    import predicates as ck
    cases=p.read(job['reference_plan'if role=='reference'else'own_plan'])['cases'];result=[]
    for case in cases:
        folder=OUT/'renders'/role/job['name']/case['name'];path=folder/'manifest.json';manifest=p.read(path)
        assert Path(manifest['plugin']).resolve()==Path(refs['reference_bundle'if role=='reference'else'actual_bundle']).resolve()
        assert manifest['plugin_name']==('SausageFattener'if role=='reference'else'Fatstack')
        assert manifest['plugin_version']==('1.4.1.0'if role=='reference'else'0.2.9')
        assert manifest['sample_rate']==p.RATE and manifest['buffer_size']==job['block']and manifest['warmup_cycles']==0
        assert manifest['host']=='JUCE 8.0.12'and manifest['latency_compensation']is False
        same(manifest['normalized_parameters'],case['parameters'])
        assert len(manifest['automation_events'])==3
        for actual,event in zip(manifest['automation_events'],case['events']):assert actual['frame']==event['frame'];same(actual['parameters'],event['parameters'])
        assert[str(row['id'])for row in manifest['actual_parameters']]==refs['public_parameter_ids'][role]
        for name,value in case['parameters'].items():
            hits=[row for row in manifest['actual_parameters']if row['id']==name or row['name']==name]
            assert len(hits)==1 and bits(hits[0]['normalized'])==bits(value)
        if role=='actual':assert all(bits(row['normalized'])==bits(0.)for row in manifest['actual_parameters']if row['name']in('Bypass','Program'))
        assert[row['file']for row in manifest['files']]==sorted(p.PROBES)
        assert{path.name for path in folder.glob('*.wav')}==set(p.PROBES)and not list(folder.glob('*.tmp*'))
        for row in manifest['files']:
            assert row['frames']==p.FRAMES and row['latency_samples']==0
            assert Path(row['input']).resolve()==(Path(job['input'])/row['file']).resolve()
            samples=ck.load(folder/row['file']);assert bits(row['peak'])==bits(float(np.max(np.abs(samples))))
        result.append(dict(job=job['name'],case=case['name'],manifest=str(path),sha256=p.sha(path),all_checks_pass=True,declared_latency_samples=0,latency_not_measured_onset=True))
    return result

def actual_reference(role,refs):
    assert role in('actual','reference')and not(OUT/'renders'/role).exists();attempts=[]
    for job in p.jobs():
        command=['/usr/bin/arch','-arm64',refs['host_binary']['path'],'--plugin',refs['reference_bundle'if role=='reference'else'actual_bundle'],'--input',job['input'],'--output',str(OUT/'renders'/role/job['name']),'--plan',job['reference_plan'if role=='reference'else'own_plan'],'--sample-rate',str(p.RATE),'--block-size',str(job['block'])]
        log=OUT/(role+'-'+job['name']+'.log');returncode=None;error=None
        try:
            with log.open('x')as stream:result=subprocess.run(command,cwd=OUT,stdout=stream,stderr=subprocess.STDOUT,timeout=600)
            returncode=result.returncode
        except BaseException as caught:error=repr(caught);raise
        finally:
            row=dict(job=job['name'],command=command,returncode=returncode,error=error,log=str(log),log_sha256=p.sha(log),retained_outputs=p.inventory(OUT/'renders'/role/job['name']))
            p.dump(OUT/('ATTEMPT-'+role+'-'+job['name']+'.json'),row);attempts.append(row)
        assert returncode==0,(role,job['name'],returncode)
    meta=[row for job in p.jobs()for row in metadata(role,job,refs)]
    import predicates as ck
    parity=[]
    if role=='actual':
        for row in p.records():
            actual=ck.load(row['outputs']['actual']);native=ck.load(row['outputs']['native'])
            parity.append(dict(key=row['key'],complete=ck.metric(actual,native),word_exact=actual.tobytes()==native.tobytes()))
    raw_primary=None
    if role=='reference':
        import analysis
        primary=analysis.primary_scores();p.dump(OUT/'PRIMARY-SCORES.json',primary)
        raw_primary=dict(path=str(OUT/'PRIMARY-SCORES.json'),sha256=p.sha(OUT/'PRIMARY-SCORES.json'),preserved_even_if_instrument_gate_fails=True)
    controls=ck.preflight(role)
    exact=all(row['word_exact']for row in parity)if role=='actual'else None
    files=p.inventory(OUT/'renders'/role)
    if raw_primary:files[raw_primary['path']]=raw_primary['sha256']
    return dict(**receipt_fields(),all_pass=controls['all_pass']and(exact if role=='actual'else True),outputs=p.COUNT,attempts=attempts,metadata=meta,controls=controls,files=files,native_parity_all176_exact=exact,native_parity_rows=parity,raw_primary_scores=raw_primary,no_compensation_alignment_fit_or_new_reference_source=True)

def execute(stage):
    before=None;error=None;error_trace=None;post_error=None;value=None
    try:
        refs=p.authorize(stage);before=p.environment_check()
        with(OUT/('AUTHORIZATION-'+stage+'.json')).open('xb')as stream:stream.write((OUT/('ROOT-GO-'+stage+'.json')).read_bytes())
        if stage=='inputs':
            import inputs
            value=inputs.prepare_inputs()
        elif stage=='native':value=native(refs)
        elif stage in('actual','reference'):value=actual_reference(stage,refs)
        else:
            import analysis
            value=analysis.analyze_observations();value.update(receipt_fields())
        value['authorization_sha256']=p.sha(OUT/('AUTHORIZATION-'+stage+'.json'))
        p.dump(OUT/('RECEIPT-'+stage+'.json'),value)
        assert value['all_pass']is True,'Fixed stage controls failed; no later stage or gate waiver.'
    except BaseException as caught:error=repr(caught);error_trace=traceback.format_exc()
    finally:
        try:p.environment_finish(stage,before,error)
        except BaseException as caught:post_error=repr(caught)
        if error is not None or post_error is not None:
            path=OUT/('FAILURE-'+stage+'.json')
            if not path.exists():p.dump(path,dict(**receipt_fields(),stage=stage,call_error=error,traceback=error_trace,post_error=post_error,retained_outputs=p.inventory(OUT/'renders'),no_automatic_retry_variant_or_criterion_change=True))
    if error is not None or post_error is not None:raise RuntimeError((stage,error,post_error))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('inputs','native','actual','reference','analysis','_native-worker'));parser.add_argument('--job');args=parser.parse_args()
    if args.stage=='_native-worker':
        assert args.job in[job['name']for job in p.jobs()];native_worker(args.job)
    else:execute(args.stage)
