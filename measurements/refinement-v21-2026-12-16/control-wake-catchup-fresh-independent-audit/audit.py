"""Fresh48 independent full-record audit using frozen independent equations."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
STUDY=OUT.parent/'control-wake-catchup/executor'


def read(path):return json.loads(Path(path).read_text())
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb')as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def dump(path,value):
    with Path(path).open('x')as f:f.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def independent():
    pin=read(OUT/'SOURCE-FROZEN.json')['independent_equations']
    assert sha(pin['path'])==pin['sha256']
    spec=importlib.util.spec_from_file_location('frozen_independent_known_equations',pin['path'])
    obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj


def main():
    f=read(OUT/'SOURCE-FROZEN.json');go=read(OUT/'ROOT-GO.json')
    assert go['authorized']is True and go['Root_delegated_fresh48_analysis_GO']is True
    assert go['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
    i=independent();failures=i.verify(f['files'],'fresh audit source/metadata')
    frozen=read(STUDY/'AUDIO-SOURCE-FROZEN.json');failures+=i.verify(frozen['files'],'all59 source/metadata pins')
    assets={}
    for stage in('build','inputs','predictions','known','reference','assess'):
        receipt=read(STUDY/('AUDIO-'+stage.upper()+'.json'))
        assert receipt['all_pass']is True and receipt['error']is None and receipt['post_error']is None
        assert receipt['before']==receipt['after']and receipt['source_freeze_sha256']==sha(STUDY/'AUDIO-SOURCE-FROZEN.json')
        if stage!='known':failures+=i.verify(receipt['files'],'fresh dependency '+stage)
    records=read(STUDY/'FRESH-48.json')['records'];results=read(STUDY/'FRESH-RESULTS.json')
    pred=read(STUDY/'PREDICTIONS-FROZEN.json');reference=read(STUDY/'REFERENCE-FROZEN.json')
    assert pred['all_pass']is True and reference['all_pass']is True
    assert pred['all96_complete_predictions_frozen_before_any_new_reference']is True
    refgo=read(STUDY/'ROOT-GO-audio-reference.json')
    assert refgo['dependency_receipt_sha256']['predictions']==sha(STUDY/'AUDIO-PREDICTIONS.json')
    assert reference['prediction_lock_sha256']==sha(STUDY/'PREDICTIONS-FROZEN.json')
    assert len(records)==len(results['rows'])==48
    byrole={role:{r['key']:r for r in rows}for role,rows in pred['roles'].items()}
    byrole['reference']={r['key']:r for r in reference['rows']}
    for role,lookup in byrole.items():
        assert len(lookup)==48
        for entry in lookup.values():assets[entry['output']['path']]=entry['output']['sha256']
    known={r['row']['key']:r for r in read(STUDY/'KNOWN-994-v2.json')['records']if r['panel']=='prefix48'and r['row']['prefix']==0}
    for entry in known.values():
        for name in('reference','h2'):assets[entry[name]['path']]=entry[name]['sha256']
    failures+=i.verify(assets,'all fresh H2/H3/reference assets + known prefix0 cache assets')
    dump(OUT/'CONTROLS.json',{'all_pass':not failures,'byte_failures':failures,'unique_assets':len(assets),
        'all_file_pins_checked_before_any_PCM_decode_or_NPY_load':True,'prediction_first_receipt_chain_pass':True})
    assert not failures,'Byte controls failed; stop before decoding.'
    import numpy as np
    pairs=[];anchor_controls=[]
    for role,lookup in byrole.items():
        for prefix in read(STUDY/'FRESH-48.json')['prefixes']:
            for arm in read(STUDY/'FRESH-48.json')['arms']:
                a,b=[lookup['p'+str(prefix)+'/'+repeat+'/'+arm+'/probe.wav']for repeat in('A','B')]
                exact=bool(np.array_equal(i.load(a['output'],a['row']).view(np.uint32),i.load(b['output'],b['row']).view(np.uint32)))
                pairs.append({'role':role,'prefix':prefix,'arm':arm,'complete_words_exact':exact})
                i.discrepancy('AB '+role+'/'+str(prefix)+'/'+arm,'word exact',exact,True)
        for key,entry in known.items():
            if role not in('reference','h2'):continue
            fresh=lookup[key];expected=entry['reference'if role=='reference'else'h2']
            exact=i.load(fresh['output'],fresh['row']).tobytes()==i.load(expected,entry['row']).tobytes()
            anchor_controls.append({'role':role,'key':key,'complete_words_exact':exact})
            i.discrepancy('anchor '+role+'/'+key,'word exact',exact,True)
    assert len(pairs)==72 and len(anchor_controls)==12
    rows=[]
    assert [r['key']for r in records]==[r['key']for r in results['rows']]
    for record,old in zip(records,results['rows']):
        key=record['key'];row=record['row'];start=len(i.issues)
        i.discrepancy(key,'row metadata',row,old['row'])
        ref=i.load(byrole['reference'][key]['output'],row)
        h2=i.load(byrole['h2'][key]['output'],row);h3=i.load(byrole['h3'][key]['output'],row)
        computed={}
        for name,values in(('before',h2),('after',h3)):
            computed[name]=i.metric(values,ref)
            i.metric_compare(key+'/'+name+'/stereo',computed[name],i.normalize(record,i.stored_full(record,old[name])))
            for ch in range(2):
                own=i.metric(values[:,ch],ref[:,ch]);computed[name]['channel'+str(ch)]=own
                i.metric_compare(key+'/'+name+'/channel'+str(ch),own,i.normalize(record,i.stored_full(record,old[name],ch)))
        exact=h3.tobytes()==h2.tobytes();gates=i.gates(record,computed['before'],computed['after'],exact)
        i.discrepancy(key,'all gates',gates,old['gates'])
        i.discrepancy(key,'all_record_gates_pass',all(gates.values()),old['all_record_gates_pass'])
        i.discrepancy(key,'H3_H2_complete_words_exact',exact,old['H3_H2_complete_words_exact'])
        i.discrepancy(key,'before_RMS',computed['before']['RMS'],old['before_RMS'])
        i.discrepancy(key,'after_RMS',computed['after']['RMS'],old['after_RMS'])
        rows.append({'key':key,'panel':record['panel'],'row':row,'before':computed['before'],'after':computed['after'],
            'gates':gates,'all_record_gates_pass':all(gates.values()),'H3_H2_complete_words_exact':exact,
            'required_preservation':record['require_H3_H2_complete_words'],'minimum_full_improvement':record['minimum_full_improvement'],
            'discrepancy_count':len(i.issues)-start})
    groups=i.mean_groups(rows)
    i.discrepancy('mean groups','all labels/order/counts/values',groups,results['mean_groups'])
    scientific=all(r['all_record_gates_pass']for r in rows)and all(g['nonincrease']for g in groups)
    i.discrepancy('scientific','all_pass',scientific,results['all_pass'])
    dump(OUT/'FULL-RECORD-AUDIT.json',{'rows':rows,'all48_complete_records_and_channels_retained':True})
    dump(OUT/'MEAN-GROUP-AUDIT.json',{'groups':groups,'all_nonincrease':all(g['nonincrease']for g in groups)})
    dump(OUT/'REPEAT-AND-ANCHOR-AUDIT.json',{'A_B_pairs':pairs,'known_prefix0_controls':anchor_controls})
    dump(OUT/'DISCREPANCIES.json',{'discrepancies':i.issues,'count':len(i.issues)})
    closure=i.verify(f['files'],'final source/metadata closure')+i.verify(assets,'final fresh/cache asset closure')
    dump(OUT/'FINAL-CLOSURE.json',{'all_pass':not closure,'failures':closure})
    files=[OUT/n for n in('CONTROLS.json','FULL-RECORD-AUDIT.json','MEAN-GROUP-AUDIT.json','REPEAT-AND-ANCHOR-AUDIT.json','DISCREPANCIES.json','FINAL-CLOSURE.json')]
    result={'all_pass':not i.issues and not closure and scientific,'source_freeze_sha256':sha(OUT/'SOURCE-FROZEN.json'),
        'Root_GO_sha256':sha(OUT/'ROOT-GO.json'),'records':48,'pooled_metric_pairs':96,'channel_metric_pairs':192,
        'mean_groups':len(groups),'A_B_exact_pairs':sum(r['complete_words_exact']for r in pairs),
        'known_prefix0_exact_controls':sum(r['complete_words_exact']for r in anchor_controls),
        'H3_H2_word_exact_records':sum(r['H3_H2_complete_words_exact']for r in rows),
        'discrepancy_count':len(i.issues),'closure_failures':len(closure),'scientific_gates_all_pass':scientific,
        'no_rerender_native_reference_or_canonical_mutation':True,'files':{str(p):sha(p)for p in files}}
    dump(OUT/'COMPLETE.json',result);print('independent fresh48 COMPLETE',result['all_pass'],'discrepancies',len(i.issues),flush=True)
    assert result['all_pass'],result


if __name__=='__main__':
    try:main()
    except BaseException as error:
        dump(OUT/'FAILURE.json',{'error':repr(error),'partial_results_retained_no_retry':True})
        raise
