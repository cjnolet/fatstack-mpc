"""Staged ONE-H3 known994 and prediction-first48 executor. No automatic GO."""
from pathlib import Path
import argparse
import os
import subprocess
import sys
import audio_common as c

OUT=c.OUT


def child(command,log,timeout=1200):
    code=error=None
    try:
        with log.open('x')as f:code=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,timeout=timeout).returncode
    except BaseException as caught:error=repr(caught)
    finally:c.dump(log.with_suffix('.attempt.json'),{'command':command,'returncode':code,'error':error,
        'log_sha256':c.sha(log)if log.exists()else None,'partial_files_preserved_no_retry':True})
    assert code==0 and error is None,(code,error)
def inventory(folder):return {str(p):c.sha(p)for p in sorted(folder.rglob('*'))if p.is_file()}
def disk_preflight(stage):
    known_bytes=sum(r['row']['frames']*2*4+4096 for r in c.rows('known'))
    fresh_bytes=sum(r['row']['frames']*2*4+4096 for r in c.rows('fresh'))
    input_bytes=sum((p+286650)*2*4+4096 for p in c.read(OUT/'FRESH-48.json')['prefixes'])
    bound=known_bytes+3*fresh_bytes+input_bytes+(1<<30)
    stat=os.statvfs(OUT);available=stat.f_bavail*stat.f_frsize
    value={'stage':stage,'available_bytes':available,'prospective_entire_native_and_reference_panel_bound_bytes':bound,
        'native_successes_keep_one_exact_NPY_not_duplicate_WAV':True,'one_GiB_resource_headroom_included':True,
        'no_actual_plugin_build_or_copy':True,'all_pass':available>=bound}
    c.dump(OUT/('DISK-'+stage+'.json'),value)
    assert value['all_pass'],value
def build():
    plan=c.read(OUT/'AUDIO-BUILD-COMMAND.json');library=Path(plan['output'])
    assert not library.exists();child(plan['command'],OUT/'BUILD-H3.raw.log')
    c.dump(OUT/'BUILD-H3.json',{'library':{'path':str(library),'sha256':c.sha(library)},
        'model_sha256':c.sha(c.STUDY/'h3/model.cpp'),'bridge_sha256':c.sha(c.STUDY/'h3/bridge.cpp'),
        'command':plan['command'],'same_H2_strict_FP_headers_and_bridge':True})
    return {str(p):c.sha(p)for p in(library,OUT/'BUILD-H3.json',OUT/'BUILD-H3.raw.log',OUT/'BUILD-H3.raw.attempt.json')},True
def inputs():
    import numpy as np
    from scipy.io import wavfile
    semantics=c.read(OUT/'INPUT-SEMANTICS.json');source=semantics['source']
    old={'rate':44100,'frames':639674};original=c.load(source,old)
    assert np.all(original[:353024].view(np.uint32)==0)
    folder=OUT/'inputs';folder.mkdir(exist_ok=False);outputs={}
    for prefix in semantics['prefixes']:
        row={'rate':44100,'frames':prefix+286650}
        x=np.concatenate((np.zeros((prefix,2),np.float32),original[353024:]),axis=0)
        item=c.save(folder/('p'+str(prefix))/'probe.wav',row,x)
        observed=c.load(item,row)
        assert np.all(observed[:prefix].view(np.uint32)==0) and observed[prefix:].tobytes()==original[353024:].tobytes()
        outputs[str(prefix)]=item
    c.dump(OUT/'INPUTS-FROZEN.json',{'by_prefix':outputs,'source':source,'literal_suffix_words_preserved':True})
    return {**inventory(folder),str(OUT/'INPUTS-FROZEN.json'):c.sha(OUT/'INPUTS-FROZEN.json')},True
def pairs(rows):
    import numpy as np
    lookup={(x['row']['prefix'],x['row']['kind'],x['row']['repeat']):x for x in rows};checks=[]
    for prefix in c.read(OUT/'FRESH-48.json')['prefixes']:
        for arm in c.read(OUT/'FRESH-48.json')['arms']:
            a,b=lookup[prefix,arm,'A'],lookup[prefix,arm,'B']
            exact=c.load(a['output'],a['row']).tobytes()==c.load(b['output'],b['row']).tobytes()
            checks.append({'prefix':prefix,'arm':arm,'complete_words_exact':exact})
    assert len(checks)==24;return checks
def predictions():
    assert not(OUT/'renders/reference').exists()
    assert not(OUT/'renders/predictions').exists()
    inputs=c.read(OUT/'INPUTS-FROZEN.json')['by_prefix'];results={};checks={}
    for role in('h2','h3'):
        library,fn=c.native(role);results[role]=[]
        for record in c.rows('fresh'):
            row=record['row'];x=c.load(inputs[str(row['prefix'])],row)
            item=c.render(fn,record,x,OUT/'renders/predictions'/role/record['key'])
            results[role].append({**record,'output':item})
        checks[role]=pairs(results[role])
    equality=[];known={r['row']['key']:r for r in c.rows('known')if r['panel']=='prefix48'}
    for a,b in zip(results['h2'],results['h3']):
        assert a['key']==b['key'];row=a['row']
        h2,h3=c.load(a['output'],row),c.load(b['output'],row)
        exact=h2.tobytes()==h3.tobytes();cache=True
        if row['prefix']==0:cache=h2.tobytes()==c.load(known[a['key']]['h2'],row).tobytes()
        equality.append({'key':a['key'],'required_preservation':a['require_H3_H2_complete_words'],
            'H2_H3_complete_words_exact':exact,'H2_known_prefix0_control_words_exact':cache})
    passed=all(x['complete_words_exact']for a in checks.values()for x in a)and all(
        (not x['required_preservation']or x['H2_H3_complete_words_exact'])and x['H2_known_prefix0_control_words_exact']for x in equality)
    c.dump(OUT/'PREDICTIONS-FROZEN.json',{'roles':results,'A_B_pairs':checks,'H2_H3_controls':equality,
        'all_pass':passed,'all96_complete_predictions_frozen_before_any_new_reference':True,
        'no_new_reference_directory':not(OUT/'renders/reference').exists()})
    return {**inventory(OUT/'renders/predictions'),str(OUT/'PREDICTIONS-FROZEN.json'):c.sha(OUT/'PREDICTIONS-FROZEN.json')},passed
def compare(record,h3,h2,ref,x,modules,adopt=False):
    before=c.score(record,h2,ref,x,modules);after=c.score(record,h3,ref,x,modules)
    if adopt:assert c.full(record,before)==record['h2_full_metric'],record['key']
    bp,br,rr,be=c.fields(record,before);ap,ar,_,ae=c.fields(record,after)
    exact=h3.tobytes()==h2.tobytes();minimum=record['minimum_full_improvement']
    gate={'no_strict_peak_regression':ap<=bp,'no_strict_RMS_regression':ar<=br,
        'no_old_peak_pass_loss':not(bp<=1e-6)or ap<=1e-6,
        'no_old_numeric_pass_loss':not c.numeric(bp,br,rr)or c.numeric(ap,ar,rr),
        'no_old_exact_record_loss':not be or ae,
        'required_H2_output_words_preserved':not record['require_H3_H2_complete_words']or exact,
        'prospective_full_peak_improvement':minimum is None or ap<=(1-minimum)*bp,
        'prospective_full_RMS_improvement':minimum is None or ar<=(1-minimum)*br}
    return {'key':record['key'],'panel':record['panel'],'row':record['row'],'before':before,'after':after,
        'before_RMS':br,'after_RMS':ar,'gates':gate,'all_record_gates_pass':all(gate.values()),
        'H3_H2_complete_words_exact':exact,'minimum_full_improvement':minimum}
def group_means(results):
    import numpy as np
    def mean(rows):
        before=float(np.mean([r['before_RMS']for r in rows]));after=float(np.mean([r['after_RMS']for r in rows]))
        return {'records':len(rows),'before_mean_RMS':before,'after_mean_RMS':after,'nonincrease':after<=before}
    fields=('suite','kind','family','rate','history','block','scalar');groups=[{'group':'all',**mean(results)}]
    for field in('panel',)+fields:
        values=sorted({r[field]if field=='panel'else r['row'][field]for r in results},key=str)
        for value in values:
            rows=[r for r in results if(r[field]if field=='panel'else r['row'][field])==value]
            groups.append({'field':field,'value':value,**mean(rows)})
    for key in sorted({tuple(r['row'][f]for f in fields)for r in results},key=str):
        groups.append({'cohort':dict(zip(fields,key)),**mean([r for r in results if tuple(r['row'][f]for f in fields)==key])})
    automation=[r for r in results if r['row']['family']=='automation']
    if automation:
        groups.append({'group':'automation',**mean(automation)})
        for selected_name,selected in [('all_panels',automation),('original_known930',[r for r in automation if r['panel']=='known930'])]:
            if not selected:continue
            auto_fields=('rate','history','block','case')
            def value(r,f):return r['row'].get('case',r['row']['kind'])if f=='case'else r['row'][f]
            for field in auto_fields:
                for item in sorted({value(r,field)for r in selected},key=str):
                    groups.append({'automation_scope':selected_name,'field':field,'value':item,
                        **mean([r for r in selected if value(r,field)==item])})
            for key in sorted({tuple(value(r,f)for f in auto_fields)for r in selected},key=str):
                groups.append({'automation_scope':selected_name,'joint_group':dict(zip(auto_fields,key)),
                    **mean([r for r in selected if tuple(value(r,f)for f in auto_fields)==key])})
    return groups
def known():
    assert not(OUT/'renders/known').exists()
    modules=c.metric_modules();library,fn=c.native('h3');results=[]
    for record in c.rows('known'):
        row=record['row'];x=c.load(record['input'],row);ref=c.load(record['reference'],row);h2=c.load(record['h2'],row)
        output=c.render(fn,record,x,OUT/'renders/known'/record['key']);h3=c.load(output,row)
        results.append({**compare(record,h3,h2,ref,x,modules,True),'output':output})
    assert len(results)==994;groups=group_means(results)
    passed=all(r['all_record_gates_pass']for r in results)and all(g['nonincrease']for g in groups)
    c.dump(OUT/'KNOWN-RESULTS.json',{'rows':results,'mean_groups':groups,'all_pass':passed,
        'all994_complete_recordings_and_failures_retained':True,'no_H2_automation_strict_mean_improvement_gate':True})
    return {**inventory(OUT/'renders/known'),str(OUT/'KNOWN-RESULTS.json'):c.sha(OUT/'KNOWN-RESULTS.json')},passed
def verify_reference(record,path):
    import struct
    row=record['row'];manifest=c.read(path.parent/'manifest.json')
    plan=next(x for x in c.read(record['plans']['reference']['path'])['cases']if x['name']==row['kind'])
    lock=c.read(c.prepared()['reference_artifact_lock']['path']);bundle=lock['bindings']['reference_bundle']
    word=lambda v:struct.pack('<f',v)
    assert Path(manifest['plugin']).resolve()==Path(bundle).resolve()
    assert manifest['plugin_name']=='SausageFattener'and manifest['plugin_version']=='1.4.1.0'
    assert manifest['sample_rate']==44100 and manifest['buffer_size']==128 and manifest['warmup_cycles']==0
    assert manifest['host']=='JUCE 8.0.12'and manifest['latency_compensation']is False
    assert list(manifest['normalized_parameters'])==list(plan['parameters'])
    assert all(word(manifest['normalized_parameters'][k])==word(v)for k,v in plan['parameters'].items())
    assert len(manifest['automation_events'])==len(plan['events'])==11
    for a,e in zip(manifest['automation_events'],plan['events']):
        assert a['frame']==e['frame']and list(a['parameters'])==list(e['parameters'])
        assert all(word(a['parameters'][k])==word(v)for k,v in e['parameters'].items())
    assert [str(p['id'])for p in manifest['actual_parameters']]==lock['public_parameter_ids']['reference']
    for k,v in plan['parameters'].items():
        hit=[p for p in manifest['actual_parameters']if p['name']==k or str(p['id'])==k]
        assert len(hit)==1 and word(hit[0]['normalized'])==word(v)
    assert len(manifest['files'])==1;entry=manifest['files'][0]
    assert entry['file']=='probe.wav'and entry['frames']==row['frames']and entry['latency_samples']==0
    assert Path(entry['input']).resolve()==Path(record['input_path']).resolve()
def reference():
    p=c.prepared();lock=c.read(p['reference_artifact_lock']['path']);bundle=lock['bindings']['reference_bundle']
    c.verify(lock['bundle_inventories'][bundle]);rows=[];folder=OUT/'reference-attempts';folder.mkdir(exist_ok=False)
    for item in c.read(OUT/'REFERENCE-COMMANDS.json')['commands']:
        child(item['command'],folder/('p'+str(item['prefix'])+'-'+item['repeat']+'.log'))
    known={r['row']['key']:r for r in c.rows('known')if r['panel']=='prefix48'};cache_checks=[]
    for record in c.rows('fresh'):
        row=record['row'];path=OUT/'renders/reference'/record['key'];verify_reference(record,path)
        output={'path':str(path),'sha256':c.sha(path),'format':'wav'};x=c.load(output,row)
        if row['prefix']==0:cache_checks.append({'key':record['key'],'complete_words_exact':x.tobytes()==c.load(known[record['key']]['reference'],row).tobytes()})
        rows.append({**record,'output':output})
    checks=pairs(rows);c.verify(lock['bundle_inventories'][bundle])
    passed=all(x['complete_words_exact']for x in checks+cache_checks)and len(cache_checks)==6
    c.dump(OUT/'REFERENCE-FROZEN.json',{'rows':rows,'A_B_pairs':checks,'known_prefix0_controls':cache_checks,
        'all_pass':passed,'no_1e_minus9_fallback':True,'prediction_lock_sha256':c.sha(OUT/'PREDICTIONS-FROZEN.json')})
    return {**inventory(OUT/'renders/reference'),**inventory(folder),str(OUT/'REFERENCE-FROZEN.json'):c.sha(OUT/'REFERENCE-FROZEN.json')},passed
def assess():
    modules=c.metric_modules();pred=c.read(OUT/'PREDICTIONS-FROZEN.json')['roles']
    h2={r['key']:r for r in pred['h2']};h3={r['key']:r for r in pred['h3']}
    references={r['key']:r for r in c.read(OUT/'REFERENCE-FROZEN.json')['rows']};inputs=c.read(OUT/'INPUTS-FROZEN.json')['by_prefix'];results=[]
    for record in c.rows('fresh'):
        row=record['row'];key=record['key'];x=c.load(inputs[str(row['prefix'])],row)
        results.append(compare(record,c.load(h3[key]['output'],row),c.load(h2[key]['output'],row),
            c.load(references[key]['output'],row),x,modules))
    assert len(results)==48;groups=group_means(results)
    passed=all(r['all_record_gates_pass']for r in results)and all(g['nonincrease']for g in groups)
    c.dump(OUT/'FRESH-RESULTS.json',{'rows':results,'mean_groups':groups,'all_pass':passed,
        'all48_complete_outputs_and_failures_retained':True,'no_fit_align_trim_normalization_or_new_graph':True,
        'research_only_performance_budget_not_established':True})
    return {str(OUT/'FRESH-RESULTS.json'):c.sha(OUT/'FRESH-RESULTS.json')},passed
def main(stage):
    assert not c.receipt(stage).exists()
    c.authorize(stage);before=c.check();files={};passed=False;error=post_error=None;after=None
    try:
        disk_preflight(stage)
        files,passed=globals()[stage]()
    except BaseException as caught:error=repr(caught)
    finally:
        try:after=c.check();assert before==after
        except BaseException as caught:post_error=repr(caught)
        c.dump(c.receipt(stage),{'stage':'audio-'+stage,'source_freeze_sha256':c.sha(OUT/'AUDIO-SOURCE-FROZEN.json'),
            'before':before,'after':after,'files':files,'scientific_gates_pass':passed,'error':error,'post_error':post_error,
            'all_pass':passed and error is None and post_error is None,'partial_outputs_preserved_no_retry':True})
    assert passed and error is None and post_error is None,(stage,passed,error,post_error)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=c.STAGES)
    main(parser.parse_args().stage)
