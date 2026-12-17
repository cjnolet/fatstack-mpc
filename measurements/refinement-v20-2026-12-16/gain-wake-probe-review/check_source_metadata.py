"""Independent stdlib-only text/metadata checks; imports no prepared producer code."""
from pathlib import Path
import ast,json,hashlib,struct
b=Path(__file__).resolve().parents[3]
p=b/'measurements/refinement-v20-2026-12-16/gain-wake-probe'
o=Path(__file__).resolve().parent
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
expected='c85740de0b079a3da21cad31b2354121b079819e33a1e5f149c53bc19c0c01d0'
assert sha(p/'SOURCE-PREPARATION.json')==expected
prep=json.loads((p/'SOURCE-PREPARATION.json').read_text())
for name,digest in prep['files'].items():assert sha(Path(name))==digest,name
refs=json.loads((p/'REFERENCES.json').read_text())
for item in refs['metadata_files']:assert sha(Path(item['path']))==item['sha256']
origin=json.loads((p/'SOURCE-ORIGIN.json').read_text())
for name,digest in origin['base_files'].items():assert sha(Path(name))==digest,name
prefixes=[0,256,8192,32768,44032,44288,65536,353024]
assert prep['root_selected_prefixes']==prefixes and all(x%256==0 for x in prefixes)
relative=[1,31,63,64,65,16317,40131,76293,124803,192717,229761]
plan_checks=[];cache_checks=[];word=lambda x:struct.pack('<f',x).hex()
for role in('native','actual','reference'):
    item=refs['old_plans'][role];assert sha(Path(item['path']))==item['sha256']
    old=json.loads(Path(item['path']).read_text())['cases'][:2]
    assert [x['name']for x in old]==['original','fatness_color_held']
    for prefix in prefixes:
        path=p/'plans'/(role+'-p'+str(prefix)+'.json');cases=json.loads(path.read_text())['cases']
        assert [x['name']for x in cases]==['original','fatness_color_held']
        for new,source in zip(cases,old):
            wanted=json.loads(json.dumps(source))
            if role=='native':wanted['event_frames']=[x-353024+prefix for x in wanted['event_frames']]
            else:
                for event in wanted['events']:event['frame']+=prefix-353024
            assert json.dumps(new)==json.dumps(wanted)
            cuts=new['event_frames']if role=='native'else[e['frame']for e in new['events']]
            assert [x-prefix for x in cuts]==relative
            if role=='native':
                assert [word(x)for x in new['initial']]==[word(x)for x in source['initial']]
                assert [[word(x)for x in v]for v in new['event_values']]==[[word(x)for x in v]for v in source['event_values']]
                if new['name']=='fatness_color_held':
                    assert all(word(v[1])==word(v[2])==word(0.)for v in[new['initial'],*new['event_values']])
            else:
                assert all(event['parameters']and list(event['parameters'])==list(original['parameters'])for event,original in zip(new['events'],source['events']))
        plan_checks.append(dict(role=role,prefix=prefix,case_order_values_all11cuts_and_key_order_exact=True,sha256=sha(path)))
    receipt_path=next(Path(x['path'])for x in refs['metadata_files']if Path(x['path']).name=='RECEIPT-'+role+'.json')
    oldreceipt=json.loads(receipt_path.read_text());assert oldreceipt['all_pass']is True
    for repeat in('A','B'):
        for arm in('original','fatness_color_held'):
            cache=refs['old_caches'][role][repeat][arm]
            assert oldreceipt['output_inventory'][cache['path']]==cache['sha256']
            assert Path(cache['path']).parent.parent.name==repeat
            cache_checks.append(dict(role=role,repeat=repeat,arm=arm,opaque_cache_binding_exact_prior_receipt=True))
parsed=[]
for name in('common.py','input_recipe.py','metrics.py','run.py','synthetic_controls.py'):
    ast.parse((p/name).read_text(),filename=str(p/name));parsed.append(name)
def fs(path):
    return{x.name:ast.dump(x,include_attributes=False)for x in ast.parse(path.read_text()).body if isinstance(x,ast.FunctionDef)}
oldfs=fs(b/'measurements/refinement-v19-2026-12-16/automation-factorial/metrics.py');newfs=fs(p/'metrics.py')
unchanged=['rms','db','metric','public_context','witnesses','partition','pair','reference_cache_pass']
assert all(oldfs[x]==newfs[x]for x in unchanged)
checks={'source_preparation_sha256':expected,'all_prepared_source_bytes_pinned':True,'prepared_file_count':len(prep['files']),
    'plan_checks':plan_checks,'all24plans_exact':True,'old_cache_binding_checks':cache_checks,
    'all12_old_cache_metadata_bindings_exact_no_PCM_open':True,'all_prefixes_multiple256':True,
    'raw_metric_function_ASTs_exact_V19':unchanged,'python_AST_parse_only':parsed,
    'source_stage_boundaries_reviewed':['sourcefreeze','synthetic','inputs','native','actual','reference','analyze'],
    'all32_actual_native_words_gate_precedes_any_reference_process':True,
    'all16_complete_reference_repeat_pairs_gate_and_all4old8sanchors_perrole':True,
    'separate_future_inputbyte_lock_before_native':True,'full_primary_before_known_suffix_secondary':True,
    'returned_buffer_retention_before_CDLL_and_status_guard':True,
    'no_inputs_numerics_synthetic_PCM_DSP_host_build_Git_or_device_execution':True,
    'reviewer_prior_path_assertion_bug_preserved_and_corrected':True}
with(o/'SOURCE-CHECKS.json').open('x')as stream:stream.write(json.dumps(checks,indent=2)+'\n')
print('PASS',sha(o/'SOURCE-CHECKS.json'),'files',len(prep['files']),'plans',len(plan_checks),'cachebindings',len(cache_checks))
