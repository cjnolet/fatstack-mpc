#!/usr/bin/env python3
"""Independent completed static audit; no producer import, cells or new render."""
from pathlib import Path
import hashlib,json,math,struct,zipfile,io,sys
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
STUDY=OUT.parent/'static-history-diagnostic-jsonfix'
ROLES=('actual_h0','reference')
HIST=('cold','silent-first')
GAINS=('quarter','eighth')
PROBES=('zero.wav','positive_full.wav','negative_full.wav','positive_half.wav','negative_half.wav')
PREFIX={'cold':0,'silent-first':768000}
SUFFIX=256421
ONSET=240000
END=256384
ISSUES=[]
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
        exact=any(token in path.lower() for token in ('max_abs_fs','max_absolute_error_fs','peak_abs_fs','input_value_fs','h0_value_fs','reference_value_fs','signed_error_fs','absolute_error_fs','derived_signed_value_fs','/input_fs','/actual_h0_fs','/reference_fs','/values_fs'))
        tol=0. if exact else (1e-12+1e-12*abs(expected) if '/value' in path else 1e-30+1e-12*abs(expected))
        if not isinstance(actual,(int,float)) or not math.isfinite(actual) or abs(actual-expected)>tol:
            ISSUES.append({'path':path,'kind':'float','actual':actual,'expected':expected,'allowance':tol})
    elif actual!=expected:ISSUES.append({'path':path,'kind':'exact','actual':actual,'expected':expected})


def word(x):return words([x])[0]
def rms(x):
    z=np.asarray(x,dtype=np.float64)
    return math.sqrt(float(np.sum(z*z,dtype=np.float64))/z.size)
def db(x):return {'value':20.*math.log10(x) if x else None,'undefined_reason':None if x else 'zero_linear_value'}
def describe(x):
    z=np.asarray(x,dtype=np.float64);peak=float(np.max(np.abs(z)));r=rms(z)
    return {'sample_words':int(z.size),'max_abs_FS':peak,'RMS_FS':r,'mean_signed_FS':float(np.sum(z,dtype=np.float64))/z.size,'numeric_nonzero_count':int(np.count_nonzero(z)),'RMS_dBFS':db(r),'peak_dBFS':db(peak)}
def load(path,frames):
    if path not in CACHE:
        rate,a=wavfile.read(path);assert rate==96000 and a.dtype==np.float32 and a.shape==(frames,2) and np.isfinite(a).all(),path
        CACHE[path]=np.ascontiguousarray(a)
    return CACHE[path]
def raw_pair(a,b,x,start,stop):
    aa,bb,xx=a[start:stop],b[start:stop],x[start:stop]
    delta=aa.astype(np.float64)-bb.astype(np.float64);au=aa.view(np.uint32);bu=bb.view(np.uint32)
    def score(u,v,q,e,uw,vw):
        rr=rms(v);er=rms(e)
        return {'error':describe(e),'actual_h0':describe(u),'reference':describe(v),'input':describe(q),'word_exact':bool(np.array_equal(uw,vw)),'different_uint32_words':int(np.count_nonzero(uw!=vw)),'signed_zero_only_mismatches':int(np.count_nonzero((uw!=vw)&(u==0)&(v==0))),'count_abs_error_above_original_1e_minus6':int(np.count_nonzero(np.abs(e)>1e-6)),'passes_original_1e_minus6_max_criterion':float(np.max(np.abs(e)))<=1e-6,'relative_RMS':er/rr if rr else None,'relative_RMS_dB':db(er/rr) if rr else {'value':None,'undefined_reason':'zero_reference_RMS'},'relative_RMS_undefined_reason':None if rr else 'zero_reference_RMS'}
    def at(flat):
        n,ch=map(int,np.unravel_index(flat,delta.shape))
        return {'absolute_frame':start+n,'channel':ch,'signed_error_FS':float(delta[n,ch]),'input_word':word(xx[n,ch]),'actual_h0_word':word(aa[n,ch]),'reference_word':word(bb[n,ch]),'input_FS':float(xx[n,ch]),'actual_h0_FS':float(aa[n,ch]),'reference_FS':float(bb[n,ch])}
    mask=au!=bu
    return {'begin':start,'end':stop,'pooled_stereo':score(aa,bb,xx,delta,au,bu),'per_channel':[score(aa[:,ch],bb[:,ch],xx[:,ch],delta[:,ch],au[:,ch],bu[:,ch]) for ch in (0,1)],'first_word_mismatch':at(int(np.argmax(mask))) if np.any(mask) else None,'first_maximum_error':at(int(np.argmax(np.abs(delta))))}
def derive(cold,silent):
    answer={'background_B':silent['zero.wav']-cold['zero.wav']}
    for name in PROBES:answer['raw_history_T/'+name]=silent[name]-cold[name]
    ds={}
    for h,ys in [('cold',cold),('silent-first',silent)]:
        ds[h]={name:ys[name]-ys['zero.wav'] for name in PROBES[1:]}
        for name,d in ds[h].items():answer[h+'/D/'+name]=d
        of=(ys['positive_full.wav']-ys['negative_full.wav'])/2
        oh=(ys['positive_half.wav']-ys['negative_half.wav'])/2
        answer.update({h+'/odd_full':of,h+'/odd_half':oh,h+'/even_full':(ys['positive_full.wav']+ys['negative_full.wav'])/2-ys['zero.wav'],h+'/even_half':(ys['positive_half.wav']+ys['negative_half.wav'])/2-ys['zero.wav'],h+'/positive_level_closure':ds[h]['positive_full.wav']-2*ds[h]['positive_half.wav'],h+'/negative_level_closure':ds[h]['negative_full.wav']-2*ds[h]['negative_half.wav'],h+'/odd_level_closure':of-2*oh})
    for name in PROBES[1:]:
        dd=ds['silent-first'][name]-ds['cold'][name]
        answer['history_delta_D/'+name]=dd
        answer['decomposition_rounding_residual/'+name]=(answer['raw_history_T/'+name]-answer['background_B'])-dd
    return answer

def main():
    assert not (OUT/'BOUND-COMPLETED.json').exists()
    files={name:STUDY/'analysis'/name for name in ('RESULTS.json','DIAGNOSTICS.json','LOCAL-CONTRASTS.zip','COMPLETE.json')}
    top={str(path):sha(path) for path in files.values()}
    assert sha(STUDY/'FROZEN-BEFORE.json')=='a159ea900393ca71ddc3a50c19e3a198508181b70b8322646a5c4df76220bcd7'
    assert top[str(files['COMPLETE.json'])]=='db1df5e2e0428fb125ec232b50287e9608cbfa9ef2d6264cd3e434b0210b3d3e'
    write('BOUND-COMPLETED.json',{'files':top,'source_freeze_sha256':sha(STUDY/'FROZEN-BEFORE.json'),'audit_source_sha256':sha(__file__),'method_sha256':sha(OUT/'METHOD-DECLARATION.json'),'before_JSON_PCM_or_ZIP_array_load':True})
    raw=read(files['RESULTS.json']);diag=read(files['DIAGNOSTICS.json']);complete=read(files['COMPLETE.json'])
    assert complete['raw_primary_results_sha256']==sha(files['RESULTS.json']) and complete['diagnostics_sha256']==sha(files['DIAGNOSTICS.json']) and complete['local_archive_sha256']==sha(files['LOCAL-CONTRASTS.zip'])
    rows=read(STUDY/'RECORDS-METADATA.json')['records'];assert len(rows)==20
    lookup={(r['history'],r['scalar'],r['probe']):r for r in rows}
    pins=dict(top)
    for r in rows:
        for role in ('input',*ROLES):pins[r[role]['path']]=r[role]['declared_sha256']
    for path,digest in pins.items():assert sha(path)==digest,path
    write('INPUTS-BEFORE-PCM.json',{'files':pins,'all40output_and10input_hashes_verified_before_decoder':True,'no_new_render':True})
    outputs={};inputs={}
    for r in rows:
        inputs[r['input']['path']]=load(r['input']['path'],r['frames'])
        for role in ROLES:outputs[role,r['history'],r['scalar'],r['probe']]=load(r[role]['path'],r['frames'])
    primary_lookup={r['key']:r for r in raw['primary_pairs']};assert len(primary_lookup)==20
    controls={r['key']:r for r in raw['controls']};assert len(controls)==20
    recomputed_primary=[]
    for r in rows:
        h,g,p=r['history'],r['scalar'],r['probe'];x=inputs[r['input']['path']];a=outputs['actual_h0',h,g,p];b=outputs['reference',h,g,p]
        pre=PREFIX[h];cold=inputs[lookup['cold',g,p]['input']['path']];zx=inputs[lookup[h,g,'zero.wav']['input']['path']]
        amp={'zero.wav':0.,'positive_full.wav':2.**-17,'negative_full.wav':-2.**-17,'positive_half.wav':2.**-18,'negative_half.wav':-2.**-18}[p]
        nz=np.flatnonzero(x[:,0]);checks={'input_suffix_words_exact':bool(np.array_equal(x[pre:].view(np.uint32),cold.view(np.uint32))),'input_right_invariant':bool(np.array_equal(x[:,1].view(np.uint32),zx[:,1].view(np.uint32))),'input_left_exact_declared_pulse':nz.tolist()==([] if amp==0 else [r['onset']]) and (amp==0 or word(x[r['onset'],0])==word(amp))}
        for role in ROLES:
            y=outputs[role,h,g,p];z=outputs[role,h,g,'zero.wav']
            checks[role+'_preonset_words_exact_to_zero']=bool(np.array_equal(y[:r['onset']].view(np.uint32),z[:r['onset']].view(np.uint32)))
            checks[role+'_complete_right_words_exact_to_zero']=bool(np.array_equal(y[:,1].view(np.uint32),z[:,1].view(np.uint32)))
        compare({'key':r['key'],'checks':checks,'all_pass':all(checks.values())},controls[r['key']],'controls/'+r['key'])
        got={'key':r['key'],'full':raw_pair(a,b,x,0,r['frames']),'fixed_windows':{},'cold_empty_prefix_status':'empty_by_design' if pre==0 else None}
        windows=[('prime',pre,pre+24000),('postprime_before_noop',pre+24000,pre+168000),('noop_to_pulse',pre+168000,pre+ONSET),('original_probe_response',pre+ONSET,pre+END),('extra_tail',pre+END,r['frames']),('declared_complete_suffix',pre,r['frames'])]
        if pre:windows.append(('stored_silent_prefix',0,pre))
        for name,lo,hi in windows:got['fixed_windows'][name]=raw_pair(a,b,x,lo,hi)
        compare(got,primary_lookup[r['key']],'primary/'+r['key']);recomputed_primary.append(got)
    diagnostic_lookup={(d['role'],d['scalar'],d['contrast']):d for d in diag['contrasts']}
    assert len(diagnostic_lookup)==144
    all_descriptions=[];first=[];archive_checks=[]
    windows=[('complete_suffix',0,SUFFIX),('prime',0,24000),('postprime_before_noop',24000,168000),('noop_to_pulse',168000,ONSET),('original_probe_response',ONSET,END),('extra_tail',END,SUFFIX)]
    with zipfile.ZipFile(files['LOCAL-CONTRASTS.zip']) as archive:
        expected_entries=set()
        for role in ROLES:
            for gain in GAINS:
                original={h:{p:outputs[role,h,gain,p][PREFIX[h]:] for p in PROBES} for h in HIST}
                lifted={h:{p:v.astype(np.float64) for p,v in q.items()} for h,q in original.items()}
                for h in HIST:
                    first.append({'role':role,'scalar':gain,'history':h,'relative_suffix_frame':ONSET,'absolute_frame':PREFIX[h]+ONSET,'input_probes':{p:{'uint32_words':words(inputs[lookup[h,gain,p]['input']['path']][PREFIX[h]+ONSET]),'values_FS':[float(v) for v in inputs[lookup[h,gain,p]['input']['path']][PREFIX[h]+ONSET]]} for p in PROBES},'probes':{p:{'uint32_words':words(v[ONSET]),'values_FS':[float(x) for x in v[ONSET]]} for p,v in original[h].items()}})
                contrasts=derive(lifted['cold'],lifted['silent-first']);assert len(contrasts)==36
                for name,values in contrasts.items():
                    got_windows={}
                    for window,lo,hi in windows:
                        part=values[lo:hi];n,ch=map(int,np.unravel_index(int(np.argmax(np.abs(part))),part.shape));n+=lo
                        mask=part!=0
                        if np.any(mask):
                            flat=int(np.argmax(mask));fn,fc=map(int,np.unravel_index(flat,part.shape));fn+=lo
                            first_coord={'relative_suffix_frame':fn,'channel':fc,'cold_original_frame':fn,'silent_original_frame':768000+fn,'derived_signed_value_FS':float(values[fn,fc])}
                        else:flat=None;first_coord=None
                        got_windows[window]={'begin_relative_suffix':lo,'end_relative_suffix':hi,'pooled_stereo':describe(part),'per_channel':[describe(part[:,k]) for k in (0,1)],'first_nonzero_flat_offset':flat,'first_nonzero_coordinate':first_coord,'first_peak':{'relative_suffix_frame':n,'channel':ch,'cold_original_frame':n,'silent_original_frame':768000+n,'derived_signed_value_FS':float(values[n,ch]),'source_words':{h:{p:words(z[n]) for p,z in q.items()} for h,q in original.items()}}}
                    got={'role':role,'scalar':gain,'contrast':name,'windows':got_windows};compare(got,diagnostic_lookup[role,gain,name],f'diagnostics/{role}/{gain}/{name}');all_descriptions.append(got)
                    entry=f'{role}/{gain}/{name}.npy';expected_entries.add(entry)
                    z=np.load(io.BytesIO(archive.read(entry)),allow_pickle=False);assert z.dtype==np.float64 and z.shape==(16421,2)
                    exact=bool(np.array_equal(z.view(np.uint64),np.ascontiguousarray(values[ONSET:]).view(np.uint64)))
                    if not exact:ISSUES.append({'path':entry,'kind':'Float64_tail_word_mismatch'})
                    archive_checks.append({'entry':entry,'all16421x2_Float64_words_exact':exact,'last37x2_words_exact':bool(np.array_equal(z[-37:].view(np.uint64),values[-37:].view(np.uint64)))})
                print('audited contrasts',role,gain,flush=True)
        assert set(archive.namelist())==expected_entries
    compare(first,diag['onset_first_words'],'onset_first_words')
    assert raw['all_localization_controls_pass']==diag['all_localization_controls_pass']==diag['interpretation_eligible']==complete['all_localization_controls_pass']==all(r['all_pass'] for r in raw['controls'])
    failures=[r['key'] for r in recomputed_primary if not r['full']['pooled_stereo']['passes_original_1e_minus6_max_criterion']]
    brief=[]
    for role in ROLES:
        for gain in GAINS:
            def peak(name):return diagnostic_lookup[role,gain,name]['windows']['complete_suffix']['pooled_stereo']['max_abs_FS']
            onset={r['history']:r for r in first if r['role']==role and r['scalar']==gain}
            brief.append({'role':role,'gain':gain,'cold_positive_full_left_onset_word':onset['cold']['probes']['positive_full.wav']['uint32_words'][0],'silent_positive_full_left_onset_word':onset['silent-first']['probes']['positive_full.wav']['uint32_words'][0],'cold_negative_full_left_onset_word':onset['cold']['probes']['negative_full.wav']['uint32_words'][0],'silent_negative_full_left_onset_word':onset['silent-first']['probes']['negative_full.wav']['uint32_words'][0],'background_B_peak_FS':peak('background_B'),'positive_full_history_delta_D_peak_FS':peak('history_delta_D/positive_full.wav'),'negative_full_history_delta_D_peak_FS':peak('history_delta_D/negative_full.wav')})
    write('RECOMPUTED-PRIMARY.json',{'pairs':recomputed_primary,'original_1e_minus6_failures':failures})
    write('RECOMPUTED-CONTRASTS.json',{'contrasts':all_descriptions,'onset_first_words':first,'archive_checks':archive_checks})
    write('SUMMARY.json',{'primary_pairs':20,'primary_failures_at_original_1e_minus6':len(failures),'contrast_families':144,'fixed_contrast_windows':864,'lossless_tail_arrays_verified':len(archive_checks),'source_word_and_metric_mismatches':ISSUES,'summary_rows':brief,'localization_controls_pass':raw['all_localization_controls_pass'],'no_new_render_model_private_cell_or_threshold_choice':True})
    lines=['# Static-history diagnostic: independent completed-data review','',f'All20 primary pairs and all fixed raw windows were recomputed; {len(failures)}/20 retain their original1e-6FS raw failure. All144 contrast families,864 contrast windows and every16421x2 archived Float64 tail match. Metric/source-word mismatches: {len(ISSUES)}.','', '| Role / Gain | Positive-full LEFT onset cold → silent | Background B peak FS | History ΔD positive-full peak FS |','| --- | --- | ---: | ---: |']
    for r in brief:lines.append(f"| {r['role']} / {r['gain']} | `{r['cold_positive_full_left_onset_word']}` → `{r['silent_positive_full_left_onset_word']}` | {r['background_B_peak_FS']:.10g} | {r['positive_full_history_delta_D_peak_FS']:.10g} |")
    lines+=['', 'The reference has a small stored history-conditioned matched-zero response difference beyond the changed raw background under these fixed probes; H0 onset equality does not establish complete-tail equality. Sign/half/gain observations and all extra-tail samples remain in the unfiltered outputs.','', 'These are public output diagnostics from one stored acquisition per history. Output rounding, state/forcing and process/acquisition context remain possible mechanisms; there is no exact-cell/private-model decision, fitted response, normalization, corrected audio or new algorithm selected. All full raw failures remain failures.','']
    write('REPORT.md','\n'.join(lines))
    for path,digest in pins.items():assert sha(path)==digest,('input changed',path)
    outputs_pins={str(q):sha(q) for q in sorted(OUT.iterdir()) if q.is_file()}
    write('DATA-REVIEW.json',{'status':'PASS_INDEPENDENT_CLOSED_STATIC_DATA_AUDIT' if not ISSUES else 'FAIL_INDEPENDENT_CLOSED_STATIC_DATA_AUDIT','all_independent_data_checks_pass':not ISSUES,'source_freeze_sha256':sha(STUDY/'FROZEN-BEFORE.json'),'producer_complete_sha256':sha(files['COMPLETE.json']),'producer_results_sha256':sha(files['RESULTS.json']),'producer_diagnostics_sha256':sha(files['DIAGNOSTICS.json']),'producer_zip_sha256':sha(files['LOCAL-CONTRASTS.zip']),'files':outputs_pins,'all20full_pairs_and_fixed_raw_partitions_recomputed':True,'all144contrast_families_all864windows_and_tail_arrays_recomputed':True,'every_archived_Float64_word_and_last37tail_frames_exact':all(x['all16421x2_Float64_words_exact'] and x['last37x2_words_exact'] for x in archive_checks),'mismatch_count':len(ISSUES),'raw_failures_unchanged':len(failures),'no_producer_import_new_render_model_cell_fit_Git_device_or_V18_change':True})
    print(json.dumps({'review_sha256':sha(OUT/'DATA-REVIEW.json'),'mismatches':len(ISSUES),'raw_failures':len(failures),'summary':brief},indent=2))
    assert not ISSUES,'Independent mismatch retained; no automatic retry.'
if __name__=='__main__':
    try:main()
    except Exception as error:
        if not (OUT/'FAILURE.json').exists():write('FAILURE.json',{'error':repr(error),'mismatches_so_far':ISSUES,'all_partial_artifacts_preserved':True,'no_retry_or_tolerance_change':True})
        raise
