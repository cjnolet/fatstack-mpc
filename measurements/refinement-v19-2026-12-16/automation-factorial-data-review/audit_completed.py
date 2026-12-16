#!/usr/bin/env python3
"""Independent closed-data audit. No producer imports, model or rendering calls."""
from pathlib import Path
import csv,hashlib,json,math,struct,sys,time
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
STUDY=OUT.parent/'automation-factorial'
N=639674
RATE=44100
ARMS=('original','fatness_color_held','fatness_gain_held','color_gain_held','all_controls_held')
REPEATS=('A','B')
LOCK='a0fecf215e6cb5c916a9fbd8fe024119134461c0530aba2f5e3658e656c20b7e'
ISSUES=[]
PARTITIONS=[]
CACHE={}

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def read(path):return json.loads(Path(path).read_text())
def write(name,value):
    with (OUT/name).open('x') as f:
        if isinstance(value,str):f.write(value)
        else:f.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def words(values):return [f"0x{struct.unpack('<I',struct.pack('<f',float(x)))[0]:08x}" for x in values]
def compare(actual,expected,path=''):
    if type(expected) is dict:
        if not isinstance(actual,dict) or set(actual)!=set(expected):
            ISSUES.append({'path':path,'kind':'keys','actual':list(actual) if isinstance(actual,dict) else str(type(actual)),'expected':list(expected)});return
        for key in expected:compare(actual[key],expected[key],path+'/'+str(key))
    elif type(expected) is list:
        if not isinstance(actual,list) or len(actual)!=len(expected):ISSUES.append({'path':path,'kind':'length'});return
        for i,(a,b) in enumerate(zip(actual,expected)):compare(a,b,path+'/'+str(i))
    elif isinstance(expected,float):
        exact=any(token in path for token in ('max_absolute_error_fs','peak_abs_fs','input_value_fs','h0_value_fs','reference_value_fs','signed_error_fs','absolute_error_fs'))
        tol=0. if exact else (1e-12+1e-12*abs(expected) if '/value' in path else 1e-30+1e-12*abs(expected))
        if not isinstance(actual,(int,float)) or not math.isfinite(actual) or abs(actual-expected)>tol:
            ISSUES.append({'path':path,'kind':'float','actual':actual,'expected':expected,'allowance':tol})
    elif actual!=expected:ISSUES.append({'path':path,'kind':'exact','actual':actual,'expected':expected})
def load(path):
    path=str(path)
    if path not in CACHE:
        rate,x=wavfile.read(path)
        assert rate==RATE and x.dtype==np.float32 and x.shape==(N,2) and np.isfinite(x).all(),path
        CACHE[path]=x
    return CACHE[path]
def energy_rms(x):
    z=np.asarray(x,dtype=np.float64)
    return math.sqrt(float(np.sum(z*z,dtype=np.float64))/z.size)
def db(x,reason='zero_linear_value'):
    return {'value':20.*math.log10(x) if x else None,'undefined_reason':None if x else reason}
def calculate(a,b,x=None):
    assert a.dtype==b.dtype==np.float32 and a.shape==b.shape and a.size
    aa=a.astype(np.float64);bb=b.astype(np.float64);delta=aa-bb
    wdiff=a.view(np.uint32)!=b.view(np.uint32)
    er=energy_rms(delta);rr=energy_rms(bb)
    result={'sample_word_count':int(a.size),'max_absolute_error_fs':float(np.max(np.abs(delta))),
      'error_rms_fs':er,'mean_signed_error_fs':float(np.sum(delta,dtype=np.float64))/delta.size,
      'numeric_nonzero_error_count':int(np.count_nonzero(delta)),
      'different_float32_word_count':int(np.count_nonzero(wdiff)),
      'signed_zero_only_difference_count':int(np.count_nonzero(wdiff&(a==0)&(b==0))),
      'word_exact':not bool(np.any(wdiff)),'reference_rms_fs':rr,'h0_rms_fs':energy_rms(aa),
      'reference_peak_abs_fs':float(np.max(np.abs(bb))),'h0_peak_abs_fs':float(np.max(np.abs(aa))),
      'error_to_reference_rms_db_when_defined':db(er/rr) if rr else db(0.,'zero_reference_rms')}
    for label in ('reference','h0'):
        result[label+'_rms_dbfs']=db(result[label+'_rms_fs'])
        result[label+'_peak_dbfs']=db(result[label+'_peak_abs_fs'])
    if x is not None:
        result['input_rms_fs']=energy_rms(x);result['input_peak_abs_fs']=float(np.max(np.abs(x.astype(np.float64))))
        result['input_rms_dbfs']=db(result['input_rms_fs']);result['input_peak_dbfs']=db(result['input_peak_abs_fs'])
    assert result['different_float32_word_count']==result['numeric_nonzero_error_count']+result['signed_zero_only_difference_count']
    return result

def context(arm,frame):
    current=arm['native_initial_values'];event=None
    for index,e in enumerate(arm['events']):
        if e['frame']>frame:break
        current=e['native_values'];event={'index_one_based':index+1,'frame':e['frame'],'offset_frames':frame-e['frame']}
    return {'most_recent_declared_event':event,'public_normalized_vector_Output_Fatness_Color_Gain':current,'public_normalized_float32_words':words(current)}
def witness(a,b,x,begin,arm,channels):
    error=a.astype(np.float64)-b.astype(np.float64)
    def item(index):
        frame,col=map(int,np.unravel_index(index,error.shape));absolute=begin+frame
        return {'absolute_frame':absolute,'channel':channels[col],'input_value_fs':float(x[frame,col]),
          'h0_value_fs':float(a[frame,col]),'reference_value_fs':float(b[frame,col]),
          'signed_error_fs':float(error[frame,col]),'absolute_error_fs':abs(float(error[frame,col])),**context(arm,absolute)}
    def first(mask):return item(int(np.argmax(mask))) if bool(np.any(mask)) else None
    return {'first_maximum_absolute_error':item(int(np.argmax(np.abs(error)))),
      'first_numeric_mismatch':first(error!=0),'first_word_mismatch':first(a.view(np.uint32)!=b.view(np.uint32))}
def partition(a,b,x,start,stop,arm):
    aa,bb,xx=a[start:stop],b[start:stop],x[start:stop]
    result={'begin_inclusive':start,'end_exclusive':stop,'pooled_stereo':calculate(aa,bb,xx),
      'pooled_stereo_witnesses':witness(aa,bb,xx,start,arm,[0,1]),'per_channel':[]}
    for ch in (0,1):
        result['per_channel'].append({'channel':ch,'metrics':calculate(aa[:,ch],bb[:,ch],xx[:,ch]),
          'witnesses':witness(aa[:,ch:ch+1],bb[:,ch:ch+1],xx[:,ch:ch+1],start,arm,[ch])})
    return result

def pair(a,b):return {'pooled_stereo':calculate(a,b),'per_channel':[calculate(a[:,c],b[:,c]) for c in (0,1)]}
def output(role,repeat,arm):return STUDY/'renders'/role/repeat/arm/'probe.wav'
def flatten(repeat,arm,kind,name,p):
    for channel,m,w in [('pooled',p['pooled_stereo'],p['pooled_stereo_witnesses'])]+[(str(v['channel']),v['metrics'],v['witnesses']) for v in p['per_channel']]:
        peak=w['first_maximum_absolute_error']
        PARTITIONS.append({'repeat':repeat,'arm':arm,'population':kind,'partition':name,'channel':channel,
          'begin':p['begin_inclusive'],'end':p['end_exclusive'],**m,
          'peak_frame':peak['absolute_frame'],'peak_channel':peak['channel'],'peak_signed_error_fs':peak['signed_error_fs'],
          'peak_event_context':peak['most_recent_declared_event'],'peak_public_words':peak['public_normalized_float32_words']})

def main():
    assert not (OUT/'INPUTS-BEFORE.json').exists() and not (OUT/'DATA-REVIEW.json').exists()
    # Root declared these artifacts complete before this independent audit.
    rawpath=STUDY/'analysis/RESULTS.json';rawsha=sha(rawpath)
    assert rawsha=='bc1568e3e22421864f39668adc174b205e663fd38c9c1dea4993ade928869422'
    source_freeze_sha=sha(STUDY/'FROZEN-BEFORE.json');assert source_freeze_sha=='334f64e23dc1492d66c508f26d8a5af0f9dd3cde06db18a73608ccb4fea985d5'
    assert sha(STUDY/'SOURCE-INPUT-PLAN-LOCK.json')==LOCK
    raw=read(rawpath);proposal=read(STUDY/'PROPOSAL.json');references=read(STUDY/'REFERENCES.json');artifacts=read(references['artifact_lock']['path']);input_path=Path(references['input_file']['path'])
    receipts={stage:read(STUDY/f'RECEIPT-{stage}.json') for stage in ('synthetic','native','actual','reference','analyze')}
    receipt_hashes={stage:sha(STUDY/f'RECEIPT-{stage}.json') for stage in receipts}
    pins={str(rawpath):rawsha,str(STUDY/'FROZEN-BEFORE.json'):source_freeze_sha,str(STUDY/'SOURCE-INPUT-PLAN-LOCK.json'):LOCK,
      str(STUDY/'PROPOSAL.json'):sha(STUDY/'PROPOSAL.json'),references['artifact_lock']['path']:sha(references['artifact_lock']['path']),str(STUDY/'REFERENCES.json'):sha(STUDY/'REFERENCES.json'),
      str(OUT/'METHOD-DECLARATION.json'):sha(OUT/'METHOD-DECLARATION.json'),str(Path(__file__)):sha(__file__)}
    for stage,r in receipts.items():
        assert r['stage']==stage and r['source_freeze_sha256']==source_freeze_sha and r['source_input_plan_lock_sha256']==LOCK
        pins[str(STUDY/f'RECEIPT-{stage}.json')]=receipt_hashes[stage]
        for path,digest in r['files'].items():assert sha(path)==digest,path;pins[path]=digest
        authorization=STUDY/f'AUTHORIZATION-{stage}.json';assert sha(authorization)==r['authorization_sha256'];pins[str(authorization)]=sha(authorization)
        auth=read(authorization);assert auth['stage']==stage and auth['authorized'] is True and auth['source_freeze_sha256']==source_freeze_sha and auth['source_input_plan_lock_sha256']==LOCK
        for dep,digest in auth['dependency_receipt_sha256'].items():assert digest==receipt_hashes[dep]
    assert raw['source_freeze_sha256']==source_freeze_sha and raw['source_input_plan_lock_sha256']==LOCK
    assert receipts['analyze']['raw_results_sha256']==rawsha and receipts['analyze']['primary_pairs']==10
    assert receipts['synthetic']['all_pass'] and len(receipts['synthetic']['controls']['checks'])==14
    assert all(receipts['synthetic']['controls']['checks'].values())
    for role in ('native','actual','reference'):
        assert receipts[role]['outputs']==10
        inventory={str(q.resolve()):sha(q) for q in (STUDY/'renders'/role).rglob('*') if q.is_file()}
        assert inventory==receipts[role]['output_inventory']
    assert raw['native_controls']==receipts['native'] and raw['actual_controls']==receipts['actual'] and raw['reference_controls']==receipts['reference']
    for path in [input_path,Path(proposal['original_record']['cached_h0']['path']),Path(proposal['original_record']['cached_reference']['path'])]:
        expected=read(STUDY/'SOURCE-INPUT-PLAN-LOCK.json')['files'].get(str(path),references['file_pins'].get(str(path),artifacts['pins'].get(str(path))))
        assert expected and sha(path)==expected; pins[str(path)]=expected
    for role in ('native','actual','reference'):
        for repeat in REPEATS:
            for arm in ARMS:assert str(output(role,repeat,arm)) in pins
    write('INPUTS-BEFORE.json',{'status':'CLOSED_COMPLETED_INPUTS_HASH_BOUND_BEFORE_SAMPLE_LOAD','files':pins,'role_receipt_sha256':receipt_hashes,'results_sha256':rawsha,'source_freeze_sha256':source_freeze_sha,'source_input_plan_lock_sha256':LOCK,'sample_load_not_started':True,'no_new_render':True})
    x=load(input_path);armmap={a['id']:a for a in proposal['schedule']['arms_fixed_order']}
    assert [(r['repeat'],r['arm']) for r in raw['primary_pairs']]==[(r,a) for r in REPEATS for a in ARMS]
    primary=[]
    for item in raw['primary_pairs']:
        repeat,arm=item['repeat'],item['arm'];a=load(output('actual',repeat,arm));b=load(output('reference',repeat,arm));spec=armmap[arm]
        full=partition(a,b,x,0,N,spec);compare(full,item['raw']['full'],f'{repeat}/{arm}/full');flatten(repeat,arm,'primary','full',full)
        recomputed={'repeat':repeat,'arm':arm,'full':full,'fixed_windows':{},'fixed_event_intervals':{}}
        for section,definition in [('fixed_windows','fixed_windows_half_open'),('fixed_event_intervals','fixed_event_intervals_half_open')]:
            assert list(item['raw'][section])==[w['id'] for w in proposal['analysis'][definition]]
            for w in proposal['analysis'][definition]:
                q=partition(a,b,x,w['begin'],w['end'],spec);compare(q,item['raw'][section][w['id']],f'{repeat}/{arm}/{section}/{w["id"]}');flatten(repeat,arm,section,w['id'],q);recomputed[section][w['id']]=q
        primary.append(recomputed)
        print('audited',repeat,arm,flush=True)
    control_rows={}
    def comparison(name,a,b,expected):
        result=pair(a,b);compare(result,expected,'controls/'+name);control_rows[name]=result;return result
    original=proposal['original_record'];gate_native=True
    for row in receipts['native']['original_cache_comparisons']:
        q=comparison('native-cache-'+row['repeat'],load(output('native',row['repeat'],'original')),load(original['cached_h0']['path']),row['raw']);gate_native &= q['pooled_stereo']['word_exact']
    gate_actual=True
    for row in receipts['actual']['all_ten_actual_native_parity']:
        q=comparison('actual-native-'+row['repeat']+'-'+row['arm'],load(output('actual',row['repeat'],row['arm'])),load(output('native',row['repeat'],row['arm'])),row['raw']);assert row['pass']==q['pooled_stereo']['word_exact'];gate_actual &= q['pooled_stereo']['word_exact']
    gate_repeat=True
    for row in receipts['reference']['reference_A_B_word_comparisons']:
        q=comparison('reference-repeat-'+row['arm'],load(output('reference','A',row['arm'])),load(output('reference','B',row['arm'])),row['raw']);gate_repeat &= q['pooled_stereo']['word_exact']
    gate_cache=True
    for row in receipts['reference']['reference_original_cache_comparisons']:
        q=comparison('reference-cache-'+row['repeat'],load(output('reference',row['repeat'],'original')),load(original['cached_reference']['path']),row['raw']);passed=q['pooled_stereo']['max_absolute_error_fs']<=1e-9;assert row['pass']==passed;gate_cache &= passed
    for role,field in [('native','native_A_B_descriptive_pairs'),('actual','A_B_descriptive_pairs'),('reference','A_B_descriptive_pairs')]:
        for row in receipts[role][field]:comparison(role+'-repeat-descriptive-'+row['arm'],load(output(role,'A',row['arm'])),load(output(role,'B',row['arm'])),row['raw'])
    gates={'native_original_cache_both_word_exact':bool(gate_native),'all10_actual_native_word_exact':bool(gate_actual),'all5_reference_repeat_pairs_word_exact':bool(gate_repeat),'both_original_reference_cache_max_at_most_1e_minus9':bool(gate_cache)}
    assert receipts['native']['all_pass']==bool(gate_native) and receipts['actual']['all_pass']==bool(gate_actual)
    assert receipts['reference']['all_pass']==bool(gate_repeat and gate_cache)
    assert raw['localization_controls_pass']==all(gates.values())
    full_rows=[];contrasts=[]
    by={(q['repeat'],q['arm']):q for q in primary}
    for q in primary:
        m=q['full']['pooled_stereo'];w=q['full']['pooled_stereo_witnesses']['first_maximum_absolute_error']
        full_rows.append({'repeat':q['repeat'],'arm':q['arm'],**m,'peak_frame':w['absolute_frame'],'peak_channel':w['channel'],'peak_time_seconds':w['absolute_frame']/RATE,'peak_signed_error_fs':w['signed_error_fs'],'peak_event_context':w['most_recent_declared_event']})
    for repeat in REPEATS:
        origin=by[(repeat,'original')]['full']['pooled_stereo']
        for arm in ARMS[1:]:
            m=by[(repeat,arm)]['full']['pooled_stereo'];contrasts.append({'repeat':repeat,'arm':arm,'peak_error_delta_FS_vs_original':m['max_absolute_error_fs']-origin['max_absolute_error_fs'],'RMS_error_delta_FS_vs_original':m['error_rms_fs']-origin['error_rms_fs'],'diagnostic_contrast_only_not_private_signal_or_fix':True})
    neutral_first100ms={repeat:bool(by[(repeat,'all_controls_held')]['fixed_windows']['first_20ms_after_declared_live']['pooled_stereo']['word_exact'] and by[(repeat,'all_controls_held')]['fixed_windows']['20_to_100ms_after_declared_live']['pooled_stereo']['word_exact']) for repeat in REPEATS}
    write('RECOMPUTED-METRICS.json',{'primary_pairs':primary,'closed_control_pairs':control_rows,'all_full_windows_events_channels_retained':True})
    write('SUMMARY.json',{'status':'INDEPENDENT_CLOSED_DATA_AUDIT_PASS' if not ISSUES else 'INDEPENDENT_AUDIT_MISMATCHES_RETAINED','controls':gates,'localization_controls_pass':all(gates.values()),'full_primary_rows':full_rows,'allheld_neutral_first100ms_bothchannels_word_exact_by_repeat':neutral_first100ms,'all8_held_vs_original_complete_error_contrasts':contrasts,'metric_or_witness_mismatches':ISSUES,'partition_metric_rows':len(PARTITIONS),'no_new_render_or_producer_import':True,'private_attribution_limits':proposal['interpretation_limits']})
    def csvfile(name,rows):
        with (OUT/name).open('x',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader()
            writer.writerows({k:json.dumps(v,separators=(',',':')) if isinstance(v,(dict,list)) else v for k,v in r.items()} for r in rows)
    csvfile('FULL10.csv',full_rows);csvfile('ALL-PARTITIONS.csv',PARTITIONS);csvfile('CONTRASTS.csv',contrasts)
    lines=['# Automation localization: independent completed-data review','',f'All10 full stereo pairs and all540 full/window/event/channel metric rows were independently recomputed. Recorded metric/witness mismatches: {len(ISSUES)}. No producer analysis module was imported and no new audio was rendered.','', '| Repeat | Arm | Full peak error FS | Full RMS error FS | Error/reference RMS dB | Peak frame/channel |','| --- | --- | ---: | ---: | ---: | --- |']
    for r in full_rows:lines.append(f"| {r['repeat']} | {r['arm']} | {r['max_absolute_error_fs']:.10g} | {r['error_rms_fs']:.10g} | {r['error_to_reference_rms_db_when_defined']['value']:.8g} | {r['peak_frame']}/{r['peak_channel']} |")
    lines+=['','All-held neutral first100ms both channels word-exact by repeat: '+str(neutral_first100ms),'', 'Native/cache, all10actual/native, all5reference-repeat and both1e-9reference-cache gates were independently recomputed from recorded WAV samples; see SUMMARY.json for every result.','', 'The all-held neutral control and each two-held trajectory remain complete-chain public-control interventions. First100ms neutrality and every remaining residual are reported from full fixed windows; changed drive/startup/process context prevents a unique HP/smoother/private-stage attribution. Every repeat, channel, window and event interval is retained.','', 'These four factorial hold combinations complete the missing public-control masks alongside a new original anchor. No arm is selected as a product fix. All samples retain original positions/levels and complete EOF; no alignment, trim, fitted gain/delay, normalization or floor subtraction.','']
    write('REPORT.md','\n'.join(lines))
    for path,digest in pins.items():assert sha(path)==digest,('input changed during review',path)
    files={str(q):sha(q) for q in sorted(OUT.iterdir()) if q.is_file()}
    write('DATA-REVIEW.json',{'status':'PASS_INDEPENDENT_CLOSED_DATA_REVIEW' if not ISSUES else 'FAIL_INDEPENDENT_CLOSED_DATA_REVIEW','all_independent_data_checks_pass':not ISSUES,'source_input_plan_lock_sha256':LOCK,'automation_source_freeze_sha256':source_freeze_sha,'analysis_results_sha256':rawsha,'role_receipt_sha256':receipt_hashes,'files':files,'all10_primary_pairs_all_fixed_windows_events_channels_recomputed':True,'partition_metric_rows':len(PARTITIONS),'allheld_neutral_first100ms_bothchannels_word_exact_by_repeat':neutral_first100ms,'closed_control_gates':gates,'metric_witness_mismatch_count':len(ISSUES),'all_inputs_hash_unchanged_after_review':True,'no_new_render_model_fit_source_core_Git_device_or_V18_change':True,'all_raw_and_failed_scientific_results_remain_unchanged':True})
    print(json.dumps({'data_review_sha256':sha(OUT/'DATA-REVIEW.json'),'results_sha256':rawsha,'mismatches':len(ISSUES),'gates':gates,'neutral_first100ms':neutral_first100ms,'full_rows':[{k:r[k] for k in ('repeat','arm','max_absolute_error_fs','error_rms_fs','peak_frame','peak_channel')} for r in full_rows]},indent=2))
    assert not ISSUES,'Independent recomputation mismatch; all diagnostics retained, no retry.'
if __name__=='__main__':
    try:main()
    except Exception as error:
        path=OUT/'FAILURE.json'
        if not path.exists():write('FAILURE.json',{'error':repr(error),'mismatches_so_far':ISSUES,'all_partial_outputs_retained':True,'no_automatic_retry_or_relaxation':True})
        raise
