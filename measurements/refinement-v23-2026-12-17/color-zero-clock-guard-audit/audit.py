#!/usr/bin/env python3
"""Independent complete clock/guard audit; no producer imports or model execution."""
from pathlib import Path
import csv,hashlib,json,struct,sys,traceback
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;P=O.parent/'color-zero-clock-guard';A=O.parent/'color-zero-clock-period256-addendum'
N=480037;W={'conditioning':(0,192000),'middle_interval':(192000,384000),'tail':(384000,N)}
FULL={'complete':(0,N),**W};ROLES=('native','actual','reference');REPEATS=('repeat-a','repeat-b');COLORS=('c000','c025');CONTEXTS=('A','B','C')
def read(q):return json.loads(Path(q).read_text())
def sha(q):return hashlib.sha256(Path(q).read_bytes()).hexdigest()
def put(n,v):
    with(O/n).open('x')as f:json.dump(v,f,indent=2,allow_nan=False);f.write('\n')

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    frozen=read(O/'SOURCE-BEFORE.json')
    for path,h in frozen['metadata_files'].items():assert sha(path)==h,path
    assert sha(O/'audit.py')==frozen['audit_source_sha256']
    put('RUN-START.json',dict(source_before_sha256=sha(O/'SOURCE-BEFORE.json'),all_source_metadata_runtime_pins_checked_before_PCM=True,Root_GO_message_recorded=frozen['Root_GO']))
    import numpy as np
    import scipy
    from scipy.io import wavfile
    assert sys.version==frozen['runtime_identity']['version']and np.__version__==frozen['runtime_identity']['numpy_version']and scipy.__version__==frozen['runtime_identity']['scipy_version']
    fail=[];raw={};files={};primary=[];parity=[];repeats=[];cachechecks=[];contexts=[];firsts=[];selfchecks=[];latencies=[]
    def check(ok,label):
        if not ok:fail.append(label)
    def wave(path):
        path=str(path);assert sha(path)==frozen['payload_files'][path],path
        rate,a=wavfile.read(path);assert rate==96000 and a.dtype==np.float32 and a.shape==(N,2)and np.isfinite(a).all(),path
        files[path]=dict(file_sha256=frozen['payload_files'][path],raw_words_sha256=hashlib.sha256(a.tobytes()).hexdigest(),words=int(a.size),dtype='Float32')
        return np.ascontiguousarray(a)
    # Formula lineage: independently authored prior v15 audit; not imported.
    def metric(a,b):
        assert a.dtype==b.dtype==np.float32 and a.shape==b.shape and a.size
        d=a.astype(np.float64)-b.astype(np.float64);e=np.abs(d);u,v=a.view(np.uint32),b.view(np.uint32)
        rms=float(np.sqrt(np.mean(d*d)));rr=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
        ordered=lambda q:np.where(q&0x80000000,~q,q^0x80000000).astype(np.int64)
        return dict(samples=int(a.size),max_FS=float(e.max()),RMS_FS=rms,reference_RMS_FS=rr,relative_RMS=rms/rr if rr else(0. if rms==0 else None),relative_RMS_undefined=not rr and bool(rms),exact_words=int((u==v).sum()),byte_exact=a.tobytes()==b.tobytes(),maximum_ordered_Float_distance_including_zeros=int(np.abs(ordered(u)-ordered(v)).max()),count_above_1e_6=int((e>1e-6).sum()))
    def compare(a,b):return dict(complete=metric(a,b),per_channel=[metric(a[:,c],b[:,c])for c in(0,1)],fixed_windows={k:dict(stereo=metric(a[i:j],b[i:j]),per_channel=[metric(a[i:j,c],b[i:j,c])for c in(0,1)])for k,(i,j)in W.items()})
    def describe(a):return dict(samples=int(a.size),peak_FS=float(np.abs(a).max()),RMS_FS=float(np.sqrt(np.mean(a.astype(np.float64)**2))),numeric_nonzero=int(np.count_nonzero(a)))
    def first(mask):
        where=np.flatnonzero(mask);return int(where[0])if where.size else None
    def witness(a,n):return None if n is None else dict(frame=n,word=f'{int(a[n].view(np.uint32)):08x}',value=float(a[n]),binary64_exact=float(a[n]).hex())
    records=read(P/'RECORDS.json')['records'];jobs=read(P/'JOBS.json')['jobs'];assert len(records)==len(jobs)==12
    check([j['context']for j in jobs]==['A']*4+['B']*4+['C']*4,['all_jobs_A_before_B_before_C'])
    inputs={r['input']:wave(r['input'])for r in records}
    for row in records:
        a=inputs[row['input']];half=96 if row['context']=='A'else 97
        expected=np.where((np.arange(N,dtype=np.int64)//half)%2==0,2.**-6,-2.**-6).astype(np.float32)
        check(np.all(a[:,0].view(np.uint32)==0)and a[:,1].tobytes()==expected.tobytes(),[row['key'],'literal_LEFT_zero_RIGHT_generator'])
        check(row['block']==(64 if row['context']=='C'else 128),[row['key'],'host_block'])
        for role in ROLES:raw[role,row['context'],row['repeat'],row['color_case']]=wave(row['outputs'][role])
    check(len(inputs)==2 and len(raw)==36,['input_output_coverage'])
    index=lambda row:(row['context'],row['repeat'],row['color_case'])
    reported_primary={r['key']:r for r in read(P/'PRIMARY-SCORES.json')['rows']}
    reported_parity={r['key']:r for r in read(P/'RECEIPT-actual.json')['native_parity_rows']}
    for row in records:
        n,a,r=(raw[(role,*index(row))]for role in ROLES)
        got=dict(key=row['key'],context=row['context'],block=row['block'],actual_reference=compare(a,r),native_reference=compare(n,r))
        check(got==reported_primary[row['key']],[row['key'],'all_primary_full_channel_windows']);primary.append(got)
        got=dict(key=row['key'],**compare(a,n));check(got==reported_parity[row['key']]and got['complete']['byte_exact'],[row['key'],'actual_native_all_words_metrics']);parity.append(got)
    cache=read(P/'CACHE-CONTROLS.json')
    for role in ROLES:
        receipt=read(P/('RECEIPT-'+role+'.json'));control=read(P/'controls'/role/'RESULTS.json')
        expected_attempts=[j['name']for j in jobs]
        check([t['job']for t in receipt['attempts']]==expected_attempts,[role,'attempt_order_A4_before_BC'])
        check(len(receipt['A_cache_rows'])==4 and receipt['all4_Aoldcachewords_exact']is True,[role,'all_four_A_gate_flags'])
        reported_cache={r['job']:r for r in receipt['A_cache_rows']}
        for row in records:
            if row['context']!='A':continue
            pin=cache['outputs'][role][row['job']];old=wave(pin['path']);a=raw[role,*index(row)]
            got=dict(role=role,job=row['job'],prior=pin,**compare(a,old))
            check(got==reported_cache[row['job']]and got==read(P/('CACHE-CONTROL-'+role+'-'+row['job']+'.json'))and got['complete']['byte_exact'],[role,row['key'],'old_A_cache_all_words_metrics'])
            cachechecks.append(got)
        rep={(r['context'],r['color']):r for r in control['repeat_rows']}
        for context in CONTEXTS:
            for color in COLORS:
                got=dict(context=context,color=color,**compare(raw[role,context,'repeat-a',color],raw[role,context,'repeat-b',color]))
                check(got==rep[context,color]and got['complete']['byte_exact'],[role,context,color,'repeat_pair_full_words_metrics']);repeats.append(dict(role=role,**got))
        check(control['all_pass']is True and control['technical_gates']==dict(all12_finite_shape=True,six_AB_pairs_word_exact=True),[role,'technical_control_status'])
        for obs in control['observations']:
            a=raw[role,obs['context'],obs['repeat'],obs['color']];left=a[:,0]
            got=dict(complete=describe(a),per_channel=[describe(a[:,c])for c in(0,1)],fixed_windows={name:[describe(a[lo:hi,c])for c in(0,1)]for name,(lo,hi)in W.items()},first_LEFT16_words=[f'{int(x.view(np.uint32)):08x}'for x in left[:16]],last_LEFT16_words=[f'{int(x.view(np.uint32)):08x}'for x in left[-16:]],raw_first_numeric_nonzero=[first(a[:,c]!=0)for c in(0,1)],raw_first_nonzero_word=[first(a[:,c].view(np.uint32)!=0)for c in(0,1)],raw_first_significant=[first(np.abs(a[:,c])>=1e-12)for c in(0,1)],below_quarter_FS=bool(np.abs(a).max()<.25))
            check(all(got[k]==obs[k]for k in got),[role,obs['context'],obs['repeat'],obs['color'],'all_observation_metrics'])
        print('raw/primary/parity/cache/repeats checked',role,flush=True)
    reported_context={(r['role'],r['repeat'],r['color'],r['comparison']):r for r in read(P/'analysis/RESULTS.json')['context_contrasts']}
    reported_first={(r['role'],r['repeat'],r['color'],r['context'],r['control']):r for r in read(A/'analysis/FIRST-CONTEXT-DIFFERENCES.json')['rows']}
    for role in ROLES:
        for repeat in REPEATS:
            for color in COLORS:
                for context,control in [('B','A'),('C','B'),('C','A')]:
                    a=raw[role,context,repeat,color];b=raw[role,control,repeat,color]
                    got=dict(role=role,repeat=repeat,color=color,comparison=context+' minus '+control,**compare(a,b),descriptive_public_context_contrast_not_accuracy_improvement_or_private_clock=True)
                    check(got==reported_context[role,repeat,color,got['comparison']],[role,repeat,color,context,control,'complete_context_metrics']);contexts.append(got)
                    a,b=a[:,0],b[:,0];u,v=a.view(np.uint32),b.view(np.uint32);fw=first(u!=v);fn=first(a!=b)
                    got=dict(role=role,repeat=repeat,color=color,context=context,control=control,first_LEFT_word_difference_frame=fw,first_LEFT_numeric_difference_frame=fn,context_word_witness=witness(a,fw),control_word_witness=witness(b,fw),context_numeric_witness=witness(a,fn),control_numeric_witness=witness(b,fn),complete_word_null=fw is None,complete_numeric_null=fn is None,signed_zero_word_differences=int(np.count_nonzero((a==0)&(b==0)&(u!=v))),numeric_differing_samples=int(np.count_nonzero(a!=b)),word_differing_samples=int(np.count_nonzero(u!=v)),original_timestamps_no_lag_or_transport_latency_inference=True)
                    check(got==reported_first[role,repeat,color,context,control],[role,repeat,color,context,control,'all_LEFT_first_difference_witnesses']);firsts.append(got)
    def lagmetric(a,b):
        d=a.astype(np.float64)-b.astype(np.float64);u,v=a.view(np.uint32),b.view(np.uint32)
        return dict(samples=int(a.size),word_exact=a.tobytes()==b.tobytes(),equal_words=int(np.count_nonzero(u==v)),numeric_nonzero_differences=int(np.count_nonzero(d)),peak_FS=float(np.max(np.abs(d))),RMS_FS=float(np.sqrt(np.mean(d*d))),signed_zero_word_differences=int(np.count_nonzero((a==0)&(b==0)&(u!=v))))
    def lagpair(a,b):return dict(stereo=lagmetric(a,b),per_channel=[lagmetric(a[:,c],b[:,c])for c in(0,1)])
    supplemental=read(A/'analysis/RESULTS.json');assert supplemental['record_count']==36 and len(supplemental['records'])==36
    for row in supplemental['records']:
        declared=read(row['analysis_file']);check(sha(row['analysis_file'])==row['sha256'],[row['record'],'lag_file_sha'])
        record=next(r for r in records if r['key']==row['record']);a=raw[row['role'],*index(record)]
        calculated=[]
        for name,(lo,hi)in FULL.items():
            for lag in (32,64,128,192,194,256):
                later=a[lo+lag:hi];earlier=a[lo:hi-lag]
                negative=np.ascontiguousarray(earlier.view(np.uint32)^np.uint32(0x80000000)).view(np.float32)
                calculated.append(dict(window=name,fixed_positive_lag=lag,overlap_frames=hi-lo-lag,positive_self=lagpair(later,earlier),sign_negated_self=lagpair(later,negative),negative_operand_is_exact_Float32_signbit_flip=True,descriptive_overlap_not_aligned_accuracy_or_latency=True))
        check(calculated==declared['self_contrasts'],[row['role'],row['record'],'all_fixed_lag_and_signflip_overlap_metrics'])
        selfchecks.append(dict(role=row['role'],record=row['record'],all_24_window_lag_pairs_exact=True))
    phase_counts={}
    for label,path,periods in [('main',P/'analysis/LEFT-PHASE.csv',(32,64,128,192,194)),('addendum256',A/'analysis/LEFT-PHASE256.csv',(256,))]:
        count=0;seen=set()
        with path.open(newline='')as stream:
            for row in csv.DictReader(stream):
                period=int(row['period'])if label=='main'else 256;phase=int(row['phase'])if label=='main'else int(row['global_phase256'])
                key=(row['role'],row['context'],row['repeat'],row['color'],row['window'],period,phase)
                assert key not in seen;seen.add(key)
                lo,hi=FULL[row['window']];begin=lo+((phase-lo)%period);v=raw[key[:4]][begin:hi:period,0].astype(np.float64)
                got=dict(samples=int(len(v)),mean_FS=float(np.mean(v)),RMS_FS=float(np.sqrt(np.mean(v*v))),peak_FS=float(np.max(np.abs(v))))
                if label!='main':got.update(minimum_FS=float(np.min(v)),maximum_FS=float(np.max(v)),numeric_nonzero=int(np.count_nonzero(v)))
                check(all((int(row[k])if isinstance(value,int)else float(row[k]))==value for k,value in got.items()),[label,key,'phase_statistics']);count+=1
        expected={(role,context,repeat,color,window,period,phase)for role in ROLES for context in CONTEXTS for repeat in REPEATS for color in COLORS for window in FULL for period in periods for phase in range(period)}
        check(seen==expected,[label,'all_phase_rows_coverage']);phase_counts[label]=count
        print('phase table checked',label,count,flush=True)
    for role in ('actual','reference'):
        receipt=read(P/('RECEIPT-'+role+'.json'));reported={m['manifest']:m for m in receipt['metadata']}
        for row in records:
            path=Path(row['outputs'][role]).parent/'manifest.json';m=read(path);f=m['files'][0];meta=reported[str(path)];a=raw[role,*index(row)]
            check(sha(path)==meta['sha256']and len(m['files'])==1,[role,row['key'],'manifest_hash_singlefile'])
            check(m['sample_rate']==96000 and m['buffer_size']==row['block']and m['warmup_cycles']==0 and m['automation_events']==[]and m['latency_compensation']is False,[role,row['key'],'manifest_timing'])
            check(f['frames']==N and f['file']=='zero.wav'and f['input']==row['input']and struct.pack('<f',f['peak'])==struct.pack('<f',float(np.abs(a).max())),[role,row['key'],'manifest_file_peak'])
            expected=dict(probe='zero.wav',reported_latency_samples=f['latency_samples'],differs_from_prior_zero=f['latency_samples']!=0)
            check(meta['latency_observations']==[expected]and f['latency_samples']==0,[role,row['key'],'latency_fact']);latencies.append(dict(role=role,key=row['key'],**expected))
    stages=('inputs','native','actual','reference','analysis');lock=sha(P/'SOURCE-LOCK.json');freeze=sha(P/'FROZEN-BEFORE.json')
    for number,stage in enumerate(stages):
        receipt=read(P/('RECEIPT-'+stage+'.json'));runtime=read(P/('RUNTIME-'+stage+'.json'));go=read(P/('ROOT-GO-'+stage+'.json'))
        check(receipt['all_pass']is True and runtime['all_pass']is True and runtime['call_error']is None and runtime['post_error']is None and runtime['before']==runtime['after'],[stage,'stage_runtime_pass'])
        for value in(receipt,runtime,go):check(value['source_lock_sha256']==lock and value['source_freeze_sha256']==freeze,[stage,'freeze_lock_binding'])
        check(go['authorized']is True and go['stage']==stage and go['protocol_sha256']==sha(P/'PROTOCOL.json'),[stage,'GO_binding'])
        check(receipt['authorization_sha256']==sha(P/('AUTHORIZATION-'+stage+'.json'))and(P/('AUTHORIZATION-'+stage+'.json')).read_bytes()==(P/('ROOT-GO-'+stage+'.json')).read_bytes(),[stage,'authorization_copy'])
        check(go['prerequisites']=={s:dict(receipt_sha256=sha(P/('RECEIPT-'+s+'.json')),runtime_sha256=sha(P/('RUNTIME-'+s+'.json')))for s in stages[:number]},[stage,'prerequisite_order'])
        for path,h in receipt['files'].items():check(sha(path)==h,[stage,path,'artifact_hash'])
        if stage in ROLES:check(receipt['outputs']==12 and len(receipt['attempts'])==12 and all(t['returncode']==0 and t['error']is None for t in receipt['attempts']),[stage,'all_fresh_process_success'])
    complete=read(A/'COMPLETE.json');runtime=read(A/'RUNTIME.json');go=read(A/'ROOT-GO-analysis.json')
    check(complete['all_source_data_and_runtime_controls_pass']is True and runtime['all_pass']is True and runtime['call_error']is None and runtime['post_error']is None and runtime['before']==runtime['after'],['addendum','pass_status'])
    check(complete['source_lock_sha256']==sha(A/'SOURCE-LOCK.json')and complete['Root_GO_sha256']==sha(A/'ROOT-GO-analysis.json')and complete['runtime_sha256']==sha(A/'RUNTIME.json'),['addendum','receipt_links'])
    expected={s:dict(receipt_sha256=sha(P/('RECEIPT-'+s+'.json')),runtime_sha256=sha(P/('RUNTIME-'+s+'.json')))for s in stages}
    check(go['main_completed_stages']==complete['main_completed_stages']==runtime['main_completed_stages']==expected,['addendum','all_main_stages_bound'])
    for path,h in complete['files'].items():check(sha(path)==h,['addendum',path,'artifact_hash'])
    check(len(primary)==len(parity)==12 and len(repeats)==18 and len(cachechecks)==12 and len(contexts)==len(firsts)==len(selfchecks)==36 and len(latencies)==24,['complete_coverage_counts'])
    for path,h in frozen['metadata_files'].items():assert sha(path)==h,path
    put('AUDIT-RESULTS.json',dict(all_pass=not fail,failures=fail,source_before_sha256=sha(O/'SOURCE-BEFORE.json'),files=files,primary=primary,actual_native=parity,repeats=repeats,old_A_cache_checks=cachechecks,context_contrasts=contexts,first_LEFT_differences=firsts,self_lag_checks=selfchecks,phase_rows_recomputed=phase_counts,latencies=latencies,gate_ordering_supported_by_pinned_runner_source_and_ordered_attempts=True,no_producer_import_library_plugin_model_or_reference_execution=True,no_alignment_gain_delay_trim_or_numeric_correction=True,observations_not_private_clock_or_forcing_proof=True))
    assert not fail,fail[:5]
    print(json.dumps(dict(all_pass=True,raw_outputs=36,inputs=2,old_A_caches=12,primary=12,actual_native_exact=12,repeat_pairs=18,context_and_first_difference_rows=36,self_record_checks=36,phase_rows=phase_counts)),flush=True)

if __name__=='__main__':
    try:main()
    except BaseException as error:
        if not(O/'AUDIT-FAILURE.json').exists():put('AUDIT-FAILURE.json',dict(error=repr(error),traceback=traceback.format_exc(),no_automatic_retry=True))
        raise
