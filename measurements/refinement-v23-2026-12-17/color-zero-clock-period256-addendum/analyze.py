"""Predeclared additive clock-period diagnostic. Never changes main packet."""
from pathlib import Path
import csv, hashlib, importlib.util, json, sys, traceback
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
MAIN=OUT.parent/'color-zero-clock-guard'
STAGES=('inputs','native','actual','reference','analysis')
ROLES=('native','actual','reference')
LAGS=(32,64,128,192,194,256)
WINDOWS={'complete':(0,480037),'conditioning':(0,192000),'middle_interval':(192000,384000),'tail':(384000,480037)}
def read(p):return json.loads(Path(p).read_text())
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def dump(p,d):
    with Path(p).open('x') as f:f.write(json.dumps(d,indent=2,allow_nan=False)+'\n')
def verify(files):
    for name,digest in files.items():assert sha(name)==digest,name
def stage_bindings():
    return {s:{'receipt_sha256':sha(MAIN/('RECEIPT-'+s+'.json')),'runtime_sha256':sha(MAIN/('RUNTIME-'+s+'.json'))} for s in STAGES}

def main():
    if sys.flags.optimize:raise RuntimeError('Assertions required; -O/-OO forbidden')
    lock=read(OUT/'SOURCE-LOCK.json');verify(lock['files'])
    for name in ('ATTEMPT.json','FAILURE.json','COMPLETE.json','RUNTIME.json','analysis'):
        assert not (OUT/name).exists(),'One attempt only: '+name
    go=read(OUT/'ROOT-GO-analysis.json')
    assert go['authorized'] is True and go['stage']=='analysis'
    for key,path in [('source_lock_sha256',OUT/'SOURCE-LOCK.json'),('plan_sha256',OUT/'PLAN.md'),('first_difference_plan_sha256',OUT/'FIRST-DIFFERENCE-PLAN.md'),('main_source_lock_sha256',MAIN/'SOURCE-LOCK.json'),('main_source_freeze_sha256',MAIN/'FROZEN-BEFORE.json')]:
        assert go[key]==sha(path)
    assert go['main_completed_stages']==stage_bindings()
    dump(OUT/'ATTEMPT.json',dict(source_lock_sha256=sha(OUT/'SOURCE-LOCK.json'),Root_GO_sha256=sha(OUT/'ROOT-GO-analysis.json'),main_completed_stages=go['main_completed_stages']))
    p=None;before=after=None;error=post_error=None;error_trace=None;completed=[]
    try:
        # Only the explicitly pinned stdlib-only main prepare is imported here.
        # Its ordinary analysis authorization is not reused or called.
        spec=importlib.util.spec_from_file_location('clock_main_prepare',MAIN/'prepare.py')
        p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
        p.source_check();before=p.environment_check()
        for stage in STAGES:p.passed(stage)
        assert go['main_completed_stages']==stage_bindings()
        dump(OUT/'RUNTIME-BEFORE.json',dict(environment=before,main_completed_stages=stage_bindings()))
        import numpy as np
        from scipy.io import wavfile
        folder=OUT/'analysis';folder.mkdir(exist_ok=False);left_by_context={}
        def metric(a,b):
            assert a.dtype==b.dtype==np.float32 and a.shape==b.shape and a.size
            d=a.astype(np.float64)-b.astype(np.float64)
            return dict(samples=int(a.size),word_exact=a.tobytes()==b.tobytes(),equal_words=int(np.count_nonzero(a.view(np.uint32)==b.view(np.uint32))),
                numeric_nonzero_differences=int(np.count_nonzero(d)),peak_FS=float(np.max(np.abs(d))),RMS_FS=float(np.sqrt(np.mean(d*d))),
                signed_zero_word_differences=int(np.count_nonzero((a==0)&(b==0)&(a.view(np.uint32)!=b.view(np.uint32)))))
        def pair(a,b):return dict(stereo=metric(a,b),per_channel=[metric(a[:,c],b[:,c]) for c in (0,1)])
        fields=['role','record','context','repeat','color','window','global_phase256','samples','mean_FS','RMS_FS','peak_FS','minimum_FS','maximum_FS','numeric_nonzero']
        with (folder/'LEFT-PHASE256.csv').open('x',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
            for role in ROLES:
                receipt=p.passed(role)
                for row in p.records():
                    path=row['outputs'][role];assert sha(path)==receipt['files'][path]
                    rate,a=wavfile.read(path)
                    assert rate==96000 and a.dtype==np.float32 and a.shape==(480037,2) and np.isfinite(a).all()
                    a=np.ascontiguousarray(a);self_rows=[]
                    left_by_context[role,row['context'],row['repeat'],row['color_case']]=np.ascontiguousarray(a[:,0])
                    for window,(lo,hi) in WINDOWS.items():
                        for phase in range(256):
                            begin=lo+((phase-lo)%256);v=a[begin:hi:256,0].astype(np.float64)
                            assert len(v)>0
                            writer.writerow(dict(role=role,record=row['key'],context=row['context'],repeat=row['repeat'],color=row['color_case'],window=window,global_phase256=phase,
                                samples=int(len(v)),mean_FS=float(np.mean(v)),RMS_FS=float(np.sqrt(np.mean(v*v))),peak_FS=float(np.max(np.abs(v))),minimum_FS=float(np.min(v)),maximum_FS=float(np.max(v)),numeric_nonzero=int(np.count_nonzero(v))))
                        for lag in LAGS:
                            assert hi-lo>lag
                            later=a[lo+lag:hi];earlier=a[lo:hi-lag]
                            negated=np.ascontiguousarray(earlier.view(np.uint32)^np.uint32(0x80000000)).view(np.float32)
                            self_rows.append(dict(window=window,fixed_positive_lag=lag,overlap_frames=hi-lo-lag,
                                positive_self=pair(later,earlier),sign_negated_self=pair(later,negated),
                                negative_operand_is_exact_Float32_signbit_flip=True,descriptive_overlap_not_aligned_accuracy_or_latency=True))
                    item=dict(role=role,record=row['key'],context=row['context'],repeat=row['repeat'],color=row['color_case'],source_path=path,source_sha256=receipt['files'][path],self_contrasts=self_rows)
                    filename=role+'-'+row['job']+'.json';dump(folder/filename,item)
                    completed.append(dict(role=role,record=row['key'],analysis_file=str(folder/filename),sha256=sha(folder/filename)))
        assert len(completed)==36
        first_differences=[]
        def first(mask):
            found=np.flatnonzero(mask);return int(found[0]) if len(found) else None
        def sample(a,n):
            return None if n is None else dict(frame=n,word=f'{int(a[n].view(np.uint32)):08x}',value=float(a[n]),binary64_exact=float(a[n]).hex())
        for role in ROLES:
            for repeat in ('repeat-a','repeat-b'):
                for color in ('c000','c025'):
                    for context,control in (('B','A'),('C','B'),('C','A')):
                        a=left_by_context[role,context,repeat,color];b=left_by_context[role,control,repeat,color]
                        aw,bw=a.view(np.uint32),b.view(np.uint32)
                        first_word=first(aw!=bw);first_numeric=first(a!=b)
                        first_differences.append(dict(role=role,repeat=repeat,color=color,context=context,control=control,
                            first_LEFT_word_difference_frame=first_word,first_LEFT_numeric_difference_frame=first_numeric,
                            context_word_witness=sample(a,first_word),control_word_witness=sample(b,first_word),
                            context_numeric_witness=sample(a,first_numeric),control_numeric_witness=sample(b,first_numeric),
                            complete_word_null=first_word is None,complete_numeric_null=first_numeric is None,
                            signed_zero_word_differences=int(np.count_nonzero((a==0)&(b==0)&(aw!=bw))),
                            numeric_differing_samples=int(np.count_nonzero(a!=b)),word_differing_samples=int(np.count_nonzero(aw!=bw)),
                            original_timestamps_no_lag_or_transport_latency_inference=True))
        assert len(first_differences)==36
        dump(folder/'FIRST-CONTEXT-DIFFERENCES.json',dict(rows=first_differences,full_LEFT_records_only=True,first_difference_plan_sha256=sha(OUT/'FIRST-DIFFERENCE-PLAN.md')))
        dump(folder/'RESULTS.json',dict(records=completed,record_count=36,LEFT_global_phase_period=256,fixed_lags=list(LAGS),fixed_windows=WINDOWS,
            all_roles_contexts_colors_repeats_and_overlaps_retained=True,no_winner_lag_latency_alignment_gain_fit_grid_or_correction=True,
            phase_or_lag_null_not_private_clock_or_forcing_identification=True,main_accuracy_and_sources_unchanged=True))
    except BaseException as exc:
        error=repr(exc);error_trace=traceback.format_exc()
    finally:
        try:
            verify(lock['files'])
            if p is None:raise RuntimeError('Main environment unavailable; original failure retained')
            p.source_check();after=p.environment_check()
            for stage in STAGES:p.passed(stage)
            assert before==after and go['main_completed_stages']==stage_bindings()
        except BaseException as exc:post_error=repr(exc)
        dump(OUT/'RUNTIME.json',dict(before=before,after=after,call_error=error,call_traceback=error_trace,post_error=post_error,
            completed_records=completed,all_pass=error is None and post_error is None,main_completed_stages=go['main_completed_stages']))
        if error is not None or post_error is not None:
            dump(OUT/'FAILURE.json',dict(call_error=error,call_traceback=error_trace,post_error=post_error,completed_records=completed,no_retry_or_alternate_lag=True))
    if error is not None or post_error is not None:raise RuntimeError((error,post_error))
    dump(OUT/'COMPLETE.json',dict(source_lock_sha256=sha(OUT/'SOURCE-LOCK.json'),Root_GO_sha256=sha(OUT/'ROOT-GO-analysis.json'),
        main_completed_stages=stage_bindings(),all_source_data_and_runtime_controls_pass=True,records=36,
        files={str(q):sha(q) for q in sorted((OUT/'analysis').iterdir()) if q.is_file()},runtime_sha256=sha(OUT/'RUNTIME.json'),
        no_new_audio_model_input_or_product_work=True))

if __name__=='__main__':main()
