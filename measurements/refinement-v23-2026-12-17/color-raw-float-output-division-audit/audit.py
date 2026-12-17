#!/usr/bin/env python3
"""Independent full-stereo known-data audit; no producer imports or model runs."""
from pathlib import Path
import hashlib,json,math,sys
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;P=O.parent/'color-raw-float-output-division-continuation'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def put(n,v):
    with(O/n).open('x')as f:json.dump(v,f,indent=2,allow_nan=False);f.write('\n')
frozen=read(O/'SOURCE-BEFORE.json')
for path,h in frozen['files'].items():assert sha(path)==h,path
assert sha(P/'SOURCE-FROZEN.json')=='46e292697b8e4c9141c3d06437ee39ef8ec26652f4493f1cc8db088959434be7'
put('RUN-START.json',dict(source_before_sha256=sha(O/'SOURCE-BEFORE.json'),all_source_and_metadata_pins_verified_before_PCM=True))
import numpy as np
import scipy
from scipy.io import wavfile
items=read(P/'RECORDS.json')['records'];assert len(items)==6
screen=read(P/'SCREEN-RESULTS.json');parity=read(P/'BASELINE-PARITY.json')
candidate={r['key']:r for r in screen['rows']};baseline={r['key']:r for r in parity['rows']}
keys={i['record']['key']for i in items};assert len(keys)==6 and set(candidate)==set(baseline)==keys
pins=read(P/'DATA-PINS.json')['files'];fail=[];files={};results=[]
def check(ok,context):
    if not ok:fail.append(context)
def load(path,r,h):
    assert sha(path)==h,path
    rate,a=wavfile.read(path)
    assert rate==r['rate'] and a.dtype==np.float32 and a.shape==(r['frames'],2)and np.isfinite(a).all(),path
    files[path]=dict(sha256=h,raw_audio_sha256=hashlib.sha256(a.tobytes()).hexdigest(),frames=len(a),rate=rate,words=int(a.size))
    return a
def metric(a,b):
    if not a.size:return dict(words=0)
    d=a.astype(np.float64)-b.astype(np.float64);e=np.abs(d)
    rms=float(np.sqrt(np.mean(d*d)));rr=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    u,v=a.view(np.uint32),b.view(np.uint32)
    ordered=lambda q:np.where(q&0x80000000,~q,q^0x80000000).astype(np.int64)
    peak=float(e.max())
    return dict(peak_FS=peak,rms_FS=rms,reference_rms_FS=rr,
        relative_rms_db=20*math.log10(rms/rr)if rms and rr else None,equal_words=int((u==v).sum()),words=int(a.size),
        bitwise_exact=a.tobytes()==b.tobytes(),peak_pass=peak<=1e-6,count_above_1e_minus6=int((e>1e-6).sum()),
        maximum_ordered_Float_distance=int(np.abs(ordered(u)-ordered(v)).max()),
        peak_at_frame_channel=[int(n)for n in np.unravel_index(np.argmax(e),e.shape)])
def score(a,b,r):
    split=min(r['frames'],r['prefix']+round(.1*r['rate']))
    windows=dict(prefix=(0,r['prefix']),first100ms=(r['prefix'],split),post100ms=(split,r['frames']))
    return dict(all=metric(a,b),per_channel=[metric(a[:,ch],b[:,ch])for ch in (0,1)],
        windows={name:metric(a[start:stop],b[start:stop])for name,(start,stop)in windows.items()})
def numeric(m):return m['peak_pass']and(m['rms_FS']==0 or(m['reference_rms_FS']>0 and m['rms_FS']/m['reference_rms_FS']<=1e-5))
for item in items:
    r=item['record'];key=r['key'];old=baseline[key];new=candidate[key]
    load(r['input'],r,pins[r['input']]);ref=load(r['reference'],r,pins[r['reference']])
    check(pins[r['reference']]==r['reference_sha256'],[key,'reference_hash_metadata'])
    cache=load(item['accepted_H2_cache']['path'],r,item['accepted_H2_cache']['sha256'])
    check(files[item['accepted_H2_cache']['path']]['raw_audio_sha256']==item['accepted_H2_cache']['raw_audio_sha256'],[key,'cache_raw_hash'])
    measured={}
    for role,entry,outputpins in [('baseline',old,parity['outputs']),('candidate',new,screen['outputs'])]:
        a=load(entry['output'],r,entry['sha256']);got=score(a,ref,r);measured[role]=got
        check(got==entry['after'],[key,role,'full_channel_window_metric_dictionary'])
        check(files[entry['output']]['raw_audio_sha256']==entry['raw_audio_sha256'],[key,role,'raw_hash'])
        check(outputpins[entry['output']]==entry['sha256'],[key,role,'output_hash_list'])
        check((a.tobytes()==cache.tobytes())==entry['full_words_exact_H2_cache'],[key,role,'full_cache_flag'])
        check((got==item['accepted_H2_score'])==entry['original_score_exact'],[key,role,'original_score_exact_flag'])
        check(entry['before']==item['accepted_H2_score'],[key,role,'before_accepted_H2_dictionary'])
        if role=='baseline':
            check(a.tobytes()==cache.tobytes(),[key,'baseline_full_H2_cache_word_equality'])
            check(got==item['accepted_H2_score'],[key,'baseline_all_original_metrics_exact'])
    b,c=measured['baseline']['all'],measured['candidate']['all']
    gates=dict(no_strict_full_peak_regression=c['peak_FS']<=b['peak_FS'],no_strict_full_RMS_regression=c['rms_FS']<=b['rms_FS'],
        no_old_exact_loss=not b['bitwise_exact']or c['bitwise_exact'],no_old_numeric_pass_loss=not numeric(b)or numeric(c),
        no_old_peak_pass_loss=not b['peak_pass']or c['peak_pass'])
    check(new['C25_target']==old['C25_target']==item['C25_target'],[key,'target_classification'])
    if item['C25_target']:
        gates.update(C25_full_peak_at_least_one_percent_improved=c['peak_FS']<=.99*b['peak_FS'],C25_full_RMS_at_least_one_percent_improved=c['rms_FS']<=.99*b['rms_FS'])
    check(gates==new['gates'],[key,'all_gate_values'])
    results.append(dict(key=key,C25_target=item['C25_target'],**measured,gates=gates))
    print('independent record',len(results),'/6',flush=True)
passed=all(all(r['gates'].values())for r in results)
check(screen['all_fixed_screen_gates_pass']==passed,["screen_complete_conjunction"])
check(parity['all_six_full_words_exact_H2_cache']and parity['all_six_original_scores_exact'],['baseline_receipt_all_pass_flags'])
check(not passed,['expected_immutable_rejection_not_false_pass'])
check(screen['promotion_authorized']is False and screen['sonic_identity_established']is False,['no_promotion_or_identity_claim'])
audit=read(P/'STAGE-AUDIT-candidate.json');failure=read(P/'STAGE-FAILURE-candidate.json')
check(audit['original_stage_error']=="AssertionError('Screen failure ends this isolated graph; no variants or relaxed gates.')",['expected_scientific_stage_assertion'])
check(audit['final_source_runtime_audit_passed']is True and audit['final_audit_error']is None,['candidate_final_source_runtime_audit'])
check(failure['stage_audit_sha256']==sha(P/'STAGE-AUDIT-candidate.json'),['failure_receipt_audit_pin'])
for stage in ['build-baseline','baseline','build-candidate']:
    a=read(P/('STAGE-AUDIT-'+stage+'.json'))
    check(a['original_stage_error']is None and a['final_source_runtime_audit_passed']is True and a['final_audit_error']is None,[stage,'pass_disposition'])
for path,h in frozen['files'].items():assert sha(path)==h,path
failgates=[dict(key=r['key'],failed_gate=k)for r in results for k,v in r['gates'].items()if not v]
put('AUDIT-RESULTS.json',dict(independent_recomputation_pass=not fail,failures=fail,scientific_screen_pass=passed,candidate_remains_REJECTED=True,
    source_before_sha256=sha(O/'SOURCE-BEFORE.json'),python=sys.version,numpy=np.__version__,scipy=scipy.__version__,
    records=6,roles=['baseline','candidate'],rows=results,files=files,all_failed_gates=failgates,
    all_full_stereo_channel_declared_windows_and_tails_retained=True,no_alignment_normalization_gain_fit_delay_trim_or_audio_correction=True,
    baseline_cache_words_and_all_original_metrics_exact=True,no_producer_import_library_load_new_model_or_reference_execution=True))
assert not fail,fail
print(json.dumps(dict(independent_audit_pass=True,scientific_screen_pass=passed,failed_gates=failgates)),flush=True)
