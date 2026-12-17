"""Independent twelve-record audit. No producer imports or executable loads."""
from pathlib import Path
import hashlib, importlib.metadata, json, math, platform, struct, subprocess, sys, traceback
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
PRODUCER=OUT.parent/'callback-and-active-feedback-floor'
STAGES=('build-baseline','baseline','build-candidate','candidate')
MODEL='callback-active-feedback-floor'
SCREEN_FAILURE='Screen failure ends this isolated graph; no variants or relaxed gates.'
def read(p):return json.loads(Path(p).read_text())
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def dump(p,d):
    with Path(p).open('x') as f:f.write(json.dumps(d,indent=2,allow_nan=False)+'\n')
def verify(files):
    for path,digest in files.items():assert sha(path)==digest,path
def pin(pin):assert sha(pin['path'])==pin['sha256'];return read(pin['path'])

def controls():
    lock=read(PRODUCER/'SOURCE-LOCK.json');verify(lock['files']);verify(lock['external_source_files'])
    freeze=read(PRODUCER/'SOURCE-FROZEN.json');fsha=sha(PRODUCER/'SOURCE-FROZEN.json')
    assert freeze['source_lock_sha256']==sha(PRODUCER/'SOURCE-LOCK.json')
    review=pin(freeze['independent_review'])
    assert review['all_required_source_controls_pass'] is True
    assert review['source_lock_sha256']==sha(PRODUCER/'SOURCE-LOCK.json') and review['protocol_sha256']==sha(PRODUCER/'PROTOCOL.json')
    clock=pin(freeze['clock_guard_evidence_review']);assert clock['all_required_clock_evidence_reviewed'] is True;verify(clock['files'])
    assert freeze['candidate_sha256']==sha(PRODUCER/'models'/MODEL/'model.cpp')
    head=read(PRODUCER/'HEAD-BINDING.json')
    observed=subprocess.check_output(['/usr/bin/git','-C',head['canonical'],'rev-parse','HEAD'],text=True).strip()
    assert observed==head['canonical_head_observed_read_only']=='e5ca2137289f1c07e018ded9d94fc9cdd44d66e1'
    verify(head['canonical_files'])
    for name,mode in head['canonical_file_modes'].items():assert Path(name).stat().st_mode&0o7777==mode
    verify(read(lock['toolchain_metadata']['path'])['files'])
    runtime=read(lock['python_runtime_metadata']['path']);verify(runtime['files'])
    identity=dict(executable=str(Path(sys.executable).resolve()),version=sys.version,machine=platform.machine(),pointer_bits=struct.calcsize('P')*8,
        numpy_version=importlib.metadata.version('numpy'),scipy_version=importlib.metadata.version('scipy'))
    assert identity==runtime['identity']
    for folder,expected in runtime['package_file_sets'].items():
        assert sorted(str(p.resolve()) for p in Path(folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')==expected
    verify(read(PRODUCER/'DATA-PINS.json')['files'])
    audits={};gos={};compiles={}
    for stage in STAGES:
        go=read(PRODUCER/('ROOT-GO-'+stage+'.json'));assert go['stage']==stage and go['authorized'] is True
        assert go['source_freeze_sha256']==fsha and go['source_lock_sha256']==sha(PRODUCER/'SOURCE-LOCK.json') and go['protocol_sha256']==sha(PRODUCER/'PROTOCOL.json')
        audit=read(PRODUCER/('STAGE-AUDIT-'+stage+'.json'))
        assert audit['stage']==stage and audit['source_freeze_sha256']==fsha
        assert audit['final_source_runtime_audit_passed'] is True and audit['final_audit_error'] is None
        if stage!='candidate':
            assert audit['original_stage_error'] is None
            assert not (PRODUCER/('STAGE-FAILURE-'+stage+'.json')).exists() and not (PRODUCER/(stage+'-FAILURE.json')).exists()
        gos[stage]=go;audits[stage]=audit
    commands=read(PRODUCER/'BUILD-COMMANDS.json')['commands']
    for name,stage in [('baseline','build-baseline'),(MODEL,'build-candidate')]:
        path=PRODUCER/('COMPILE-'+name+'.json');receipt=read(path)
        assert receipt['model']==name and receipt['source_freeze_sha256']==fsha and receipt['returncode']==0
        assert receipt['error'] is None and receipt['timed_out'] is False
        assert receipt['model_sha256']==sha(PRODUCER/'models'/name/'model.cpp')
        assert receipt['bridge_sha256']==sha(PRODUCER/'models'/name/'bridge.cpp')
        assert receipt['library_sha256']==sha(receipt['library']) and receipt['log_sha256']==sha(receipt['log'])
        assert receipt['command']==commands[name] and receipt['root_GO_sha256']==sha(PRODUCER/('ROOT-GO-'+stage+'.json'))
        compiles[name]=receipt
    assert gos['baseline']['compile_receipt_sha256']==sha(PRODUCER/'COMPILE-baseline.json')
    assert gos['candidate']['compile_receipt_sha256']==sha(PRODUCER/('COMPILE-'+MODEL+'.json'))
    parity=read(PRODUCER/'BASELINE-PARITY.json');screen=read(PRODUCER/'SCREEN-RESULTS.json')
    assert parity['source_freeze_sha256']==screen['source_freeze_sha256']==fsha
    assert parity['compile_receipt_sha256']==sha(PRODUCER/'COMPILE-baseline.json') and parity['root_GO_sha256']==sha(PRODUCER/'ROOT-GO-baseline.json')
    assert screen['compile_receipt_sha256']==sha(PRODUCER/('COMPILE-'+MODEL+'.json'))
    assert screen['baseline_parity_sha256']==sha(PRODUCER/'BASELINE-PARITY.json')
    for stage in ('build-candidate','candidate'):assert gos[stage]['baseline_parity_sha256']==sha(PRODUCER/'BASELINE-PARITY.json')
    verify(parity['outputs']);verify(screen['outputs'])
    for stage,report in [('baseline',parity),('candidate',screen)]:
        assert {str(p.resolve()) for p in (PRODUCER/'renders'/stage).rglob('*.wav')}==set(report['outputs'])
    return dict(source_freeze_sha256=fsha,source_lock_sha256=sha(PRODUCER/'SOURCE-LOCK.json'),protocol_sha256=sha(PRODUCER/'PROTOCOL.json'),
        parity_sha256=sha(PRODUCER/'BASELINE-PARITY.json'),screen_sha256=sha(PRODUCER/'SCREEN-RESULTS.json'),head=observed,runtime=identity,
        audit_sha256={s:sha(PRODUCER/('STAGE-AUDIT-'+s+'.json')) for s in STAGES},GO_sha256={s:sha(PRODUCER/('ROOT-GO-'+s+'.json')) for s in STAGES})

def run():
    if sys.flags.optimize:raise RuntimeError('Assertions required')
    own=read(OUT/'SOURCE-LOCK.json');verify(own['files']);verify(own['external_source_metadata'])
    auth=read(OUT/'AUTHORIZATION.json');assert auth['Root_authorized_audit'] is True
    assert auth['auditor_source_lock_sha256']==sha(OUT/'SOURCE-LOCK.json')
    assert auth['screen_sha256']==sha(PRODUCER/'SCREEN-RESULTS.json') and auth['source_freeze_sha256']==sha(PRODUCER/'SOURCE-FROZEN.json')
    for name in ('ATTEMPT.json','FAILURE.json','RUNTIME.json','COMPLETE.json','RESULTS.json'):assert not (OUT/name).exists(),'No retry: '+name
    dump(OUT/'ATTEMPT.json',dict(authorization_sha256=sha(OUT/'AUTHORIZATION.json'),source_lock_sha256=sha(OUT/'SOURCE-LOCK.json')))
    before=after=None;error=post_error=None;rows=[];mismatches=[];outcome=None
    try:
        before=controls()
        import numpy as np
        from scipy.io import wavfile
        records=read(PRODUCER/'RECORDS.json')['records'];parity=read(PRODUCER/'BASELINE-PARITY.json');screen=read(PRODUCER/'SCREEN-RESULTS.json')
        assert len(records)==12 and sum(bool(r['C0_target']) for r in records)==6
        assert sum(r['score_schema']=='fresh_polarity_complete' for r in records)==6
        assert sum(r['score_schema']=='historical_H2' for r in records)==6
        keys={r['record']['key'] for r in records};assert len(keys)==12
        maps=[]
        for report in (parity,screen):
            assert report['records']==len(report['rows'])==12 and {r['key'] for r in report['rows']}==keys
            maps.append({r['key']:r for r in report['rows']})
        def load(path,desc):
            rate,a=wavfile.read(path)
            assert rate==desc['rate'] and a.dtype==np.float32 and a.shape==(desc['frames'],2) and np.isfinite(a).all(),path
            return np.ascontiguousarray(a)
        def core(a,b):
            ad=a.astype(np.float64);bd=b.astype(np.float64);delta=ad-bd;absolute=np.abs(delta)
            rms=float(np.sqrt(np.mean(np.square(delta))));ref=float(np.sqrt(np.mean(np.square(bd))))
            aw=a.view(np.uint32);bw=b.view(np.uint32)
            def order(bits):
                positive=(bits&np.uint32(0x80000000))==0;v=np.empty(bits.shape,np.int64)
                v[positive]=(bits[positive]^np.uint32(0x80000000)).astype(np.int64)
                v[~positive]=np.bitwise_not(bits[~positive]).astype(np.int64)
                return v
            peak=float(np.max(absolute));equal=int(np.sum(aw==bw,dtype=np.int64));distance=int(np.max(np.abs(order(aw)-order(bw))))
            location=list(map(int,np.unravel_index(int(np.argmax(absolute)),absolute.shape)))
            return peak,rms,ref,equal,distance,int(np.sum(absolute>1e-6,dtype=np.int64)),location,a.tobytes()==b.tobytes()
        def historical_metric(a,b):
            peak,rms,ref,equal,distance,above,location,exact=core(a,b)
            return dict(peak_FS=peak,rms_FS=rms,reference_rms_FS=ref,relative_rms_db=20*math.log10(rms/ref) if rms and ref else None,
                equal_words=equal,words=int(a.size),bitwise_exact=exact,peak_pass=peak<=1e-6,count_above_1e_minus6=above,
                maximum_ordered_Float_distance=distance,peak_at_frame_channel=location)
        def fresh_metric(a,b):
            peak,rms,ref,equal,distance,above,location,exact=core(a,b)
            return dict(samples=int(a.size),max_FS=peak,RMS_FS=rms,reference_RMS_FS=ref,relative_RMS=rms/ref if ref else (0. if rms==0 else None),
                relative_RMS_undefined=not ref and bool(rms),exact_words=equal,byte_exact=exact,maximum_ordered_Float_distance_including_zeros=distance,count_above_1e_6=above)
        def scores(a,b,item):
            desc=item['record']
            if item['score_schema']=='fresh_polarity_complete':
                assert desc['frames']==480037
                return dict(complete=fresh_metric(a,b),per_channel=[fresh_metric(a[:,k],b[:,k]) for k in (0,1)],
                    fixed_windows={n:dict(stereo=fresh_metric(a[lo:hi],b[lo:hi]),per_channel=[fresh_metric(a[lo:hi,k],b[lo:hi,k]) for k in (0,1)])
                        for n,lo,hi in [('conditioning',0,192000),('broadband',192000,384000),('tail',384000,480037)]})
            assert item['score_schema']=='historical_H2' and desc['suite']=='benchmark822'
            prefix=desc['prefix'];split=min(desc['frames'],prefix+round(.1*desc['rate']))
            return dict(all=historical_metric(a,b),per_channel=[historical_metric(a[:,k],b[:,k]) for k in (0,1)],
                windows={n:historical_metric(a[lo:hi],b[lo:hi]) if hi>lo else {'words':0} for n,lo,hi in [('prefix',0,prefix),('first100ms',prefix,split),('post100ms',split,desc['frames'])]})
        def compare(actual,expected,path):
            if type(actual)!=type(expected):
                mismatches.append(dict(path=path,actual=actual,expected=expected));return
            if isinstance(expected,dict):
                if set(actual)!=set(expected):mismatches.append(dict(path=path,actual_keys=sorted(actual),expected_keys=sorted(expected)))
                for k in set(actual)&set(expected):compare(actual[k],expected[k],path+'.'+k)
            elif isinstance(expected,list):
                if len(actual)!=len(expected):mismatches.append(dict(path=path,actual_length=len(actual),expected_length=len(expected)))
                for n,(a,b) in enumerate(zip(actual,expected)):compare(a,b,path+f'[{n}]')
            elif actual!=expected:mismatches.append(dict(path=path,actual=actual,expected=expected))
        def full(score):
            if 'all' in score:return score['all']
            s=score['complete'];return dict(peak_FS=s['max_FS'],rms_FS=s['RMS_FS'],reference_rms_FS=s['reference_RMS_FS'],bitwise_exact=s['byte_exact'],peak_pass=s['max_FS']<=1e-6)
        def numeric(s):return s['peak_pass'] and (s['rms_FS']==0 or (s['reference_rms_FS']>0 and s['rms_FS']/s['reference_rms_FS']<=1e-5))
        for item in records:
            desc=item['record'];key=desc['key'];base,changed=(m[key] for m in maps)
            reference=load(desc['reference'],desc);cache=load(item['accepted_H2_cache']['path'],desc)
            computed=[];raw=[]
            for stage,reported in [('baseline',base),('candidate',changed)]:
                assert reported['C0_target']==item['C0_target'] and reported['sha256']==sha(reported['output'])
                assert reported['output']==str(PRODUCER/'renders'/stage/key)
                assert (parity if stage=='baseline' else screen)['outputs'][reported['output']]==reported['sha256']
                audio=load(reported['output'],desc);digest=hashlib.sha256(audio.tobytes()).hexdigest();cache_digest=hashlib.sha256(cache.tobytes()).hexdigest()
                assert digest==reported['raw_audio_sha256'] and cache_digest==reported['cache_raw_audio_sha256']
                if 'raw_audio_sha256' in item['accepted_H2_cache']:assert cache_digest==item['accepted_H2_cache']['raw_audio_sha256']
                assert sha(item['accepted_H2_cache']['path'])==item['accepted_H2_cache']['sha256']
                score=scores(audio,reference,item);computed.append(score);raw.append(dict(stage=stage,container_sha256=reported['sha256'],raw_sha256=digest,stereo_words=int(audio.size)))
                compare(reported['before'],item['accepted_H2_score'],key+'.'+stage+'.before')
                compare(score,reported['after'],key+'.'+stage+'.all_metrics')
                compare(audio.tobytes()==cache.tobytes(),reported['full_words_exact_H2_cache'],key+'.'+stage+'.cache_word_flag')
                compare(score==item['accepted_H2_score'],reported['original_score_exact'],key+'.'+stage+'.score_exact_flag')
                if stage=='baseline':
                    assert audio.tobytes()==cache.tobytes()
                    compare(score,item['accepted_H2_score'],key+'.baseline.original_score')
            old,new=map(full,computed)
            gates=dict(no_strict_full_peak_regression=new['peak_FS']<=old['peak_FS'],no_strict_full_RMS_regression=new['rms_FS']<=old['rms_FS'],
                no_old_exact_loss=not old['bitwise_exact'] or new['bitwise_exact'],no_old_numeric_pass_loss=not numeric(old) or numeric(new),no_old_peak_pass_loss=not old['peak_pass'] or new['peak_pass'])
            if item['C0_target']:gates.update(C0_full_peak_at_least_one_percent_improved=new['peak_FS']<=.99*old['peak_FS'],C0_full_RMS_at_least_one_percent_improved=new['rms_FS']<=.99*old['rms_FS'])
            compare(gates,changed['gates'],key+'.gates')
            rows.append(dict(key=key,C0_target=item['C0_target'],score_schema=item['score_schema'],outputs=raw,baseline=computed[0],candidate=computed[1],gates=gates))
        assert parity['all_twelve_full_words_exact_H2_cache'] is True and parity['all_twelve_original_scores_exact'] is True
        outcome=all(all(r['gates'].values()) for r in rows);compare(outcome,screen['all_fixed_screen_gates_pass'],'screen.all_fixed_screen_gates_pass')
        audit=read(PRODUCER/'STAGE-AUDIT-candidate.json')
        if outcome:
            assert audit['original_stage_error'] is None
            assert not (PRODUCER/'candidate-FAILURE.json').exists() and not (PRODUCER/'STAGE-FAILURE-candidate.json').exists()
        else:
            failure=read(PRODUCER/'candidate-FAILURE.json');stage_failure=read(PRODUCER/'STAGE-FAILURE-candidate.json')
            expected=repr(AssertionError(SCREEN_FAILURE))
            assert audit['original_stage_error']==failure['error']==stage_failure['original_stage_error']==expected
            assert stage_failure['stage_audit_sha256']==sha(PRODUCER/'STAGE-AUDIT-candidate.json')
            for k,v in audit.items():assert stage_failure[k]==v
            assert failure['completed_rows']==screen['rows'] and failure['completed_output_files']==screen['outputs']
            assert failure['current_record']==records[-1]['record']['key']
        failed_counts={name:sum(not r['gates'].get(name,True) for r in rows) for name in sorted({k for r in rows for k in r['gates']})}
        dump(OUT/'RESULTS.json',dict(rows=rows,records=12,outputs_audited=24,all_metrics_exact=len(mismatches)==0,mismatches=mismatches,
            failed_gate_counts=failed_counts,failed_gates=sum(failed_counts.values()),scientific_screen_pass=outcome,
            candidate_source_runtime_final_audit_pass=True,scientific_failure_separate_from_technical_audit=True,
            no_model_load_producer_metric_import_new_run_threshold_revision_or_identity_claim=True))
        assert not mismatches,'Independent metric or metadata discrepancies retained'
    except BaseException as exc:error=repr(exc);dump(OUT/'FAILURE.json',dict(error=error,traceback=traceback.format_exc(),completed_rows=rows,mismatches=mismatches))
    finally:
        try:verify(own['files']);verify(own['external_source_metadata']);after=controls();assert before==after
        except BaseException as exc:post_error=repr(exc)
        dump(OUT/'RUNTIME.json',dict(before=before,after=after,call_error=error,post_error=post_error,all_pass=error is None and post_error is None))
    if error is not None or post_error is not None:raise RuntimeError((error,post_error))
    dump(OUT/'COMPLETE.json',dict(independent_audit_pass=True,records=12,outputs=24,scientific_screen_pass=outcome,
        source_lock_sha256=sha(OUT/'SOURCE-LOCK.json'),authorization_sha256=sha(OUT/'AUTHORIZATION.json'),producer_source_freeze_sha256=sha(PRODUCER/'SOURCE-FROZEN.json'),
        results_sha256=sha(OUT/'RESULTS.json'),runtime_sha256=sha(OUT/'RUNTIME.json')))

if __name__=='__main__':run()
