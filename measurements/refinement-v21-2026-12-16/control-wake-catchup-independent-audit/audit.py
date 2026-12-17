"""Independent closed known994 audit. Never imports production metric code."""
from pathlib import Path
import hashlib
import json
import math
import sys

sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
STUDY=OUT.parent/'control-wake-catchup/executor'
issues=[]


def read(path):return json.loads(Path(path).read_text())
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb')as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def dump(path,value):
    with Path(path).open('x')as f:f.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def discrepancy(where,name,observed,expected):
    if observed!=expected:issues.append({'where':where,'field':name,'independent':observed,'declared':expected})
def verify(pins,label):
    failures=[]
    for path,expected in pins.items():
        try:observed=sha(path)
        except BaseException as error:observed={'error':repr(error)}
        if observed!=expected:failures.append({'scope':label,'path':path,'observed':observed,'expected':expected})
    return failures


def control_checks():
    f=read(OUT/'SOURCE-FROZEN.json');a=read(OUT/'ROOT-GO.json')
    assert a['authorized']is True and a['Root_delegated_known994_analysis_GO']is True
    assert a['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
    failures=verify(f['files'],'audit source/known metadata')
    assert not failures,failures
    known=read(STUDY/'AUDIO-KNOWN.json')
    assert known['all_pass']is True and known['scientific_gates_pass']is True and known['error']is None and known['post_error']is None
    frozen=read(STUDY/'AUDIO-SOURCE-FROZEN.json')
    assert known['source_freeze_sha256']==sha(STUDY/'AUDIO-SOURCE-FROZEN.json')
    failures+=verify(frozen['files'],'all59 frozen source/metadata pins')
    binding=read(STUDY/'HEAD-BINDING.json')
    failures+=verify(binding['canonical_files'],'bound canonical file bytes; no Git command')
    runtime=read(binding['python_runtime']['path'])
    failures+=verify({binding['python_runtime']['path']:binding['python_runtime']['sha256']},'runtime manifest')
    failures+=verify(runtime['files'],'runtime files')
    import importlib.metadata,platform,struct
    identity={'executable':str(Path(sys.executable).resolve()),'version':sys.version,'machine':platform.machine(),
        'pointer_bits':struct.calcsize('P')*8,'numpy_version':importlib.metadata.version('numpy'),
        'scipy_version':importlib.metadata.version('scipy')}
    discrepancy('runtime','identity',identity,runtime['identity'])
    assert not sys.flags.optimize
    for folder,expected in runtime['package_file_sets'].items():
        observed=sorted(str(q.resolve())for q in Path(folder).rglob('*')if q.is_file()and'__pycache__'not in q.parts and q.suffix!='.pyc')
        discrepancy('runtime','package file set '+folder,observed,expected)
    records=read(STUDY/'KNOWN-994-v2.json')['records']
    declared=read(STUDY/'KNOWN-RESULTS.json')
    assert len(records)==len(declared['rows'])==994
    assert len({r['key']for r in records})==994
    assert [r['key']for r in records]==[r['key']for r in declared['rows']]
    pins={asset['path']:asset['sha256']for r in records for asset in(r['input'],r['h2'],r['reference'])}
    for row in declared['rows']:pins[row['output']['path']]=row['output']['sha256']
    failures+=verify(known['files'],'all known994 stage output/return-metadata pins')
    failures+=verify(pins,'all known994 input/H2/reference/H3 asset pins')
    result={'all_pass':not failures and not issues,'byte_pin_failures':failures,'metadata_discrepancies':list(issues),
        'known_records':994,'unique_asset_paths_verified':len(pins),'stage_pins_verified':len(known['files']),
        'all_file_pins_checked_before_any_PCM_decode_or_NPY_load':True,
        'no_fresh_response_or_prediction_asset_read':True,'runtime_identity':identity}
    dump(OUT/'CONTROLS.json',result)
    assert result['all_pass'],'Byte/metadata controls failed; stop before audio interpretation.'
    return records,declared


def load(asset,row):
    import numpy as np
    from scipy.io import wavfile
    if asset.get('format','wav')=='npy':x=np.load(asset['path'],allow_pickle=False)
    else:
        rate,x=wavfile.read(asset['path']);assert rate==row['rate']
    assert x.dtype==np.float32 and x.shape==(row['frames'],2)and np.isfinite(x).all(),asset['path']
    return x
def metric(actual,reference):
    import numpy as np
    # Independent implementation of the declared complete linear-error equations.
    error=np.subtract(actual,reference,dtype=np.float64)
    square_sum=float(np.sum(np.square(error),dtype=np.float64))
    ref64=reference.astype(np.float64)
    rms=math.sqrt(square_sum/error.size)
    reference_rms=math.sqrt(float(np.sum(np.square(ref64),dtype=np.float64))/reference.size)
    bits_a=actual.view(np.uint32);bits_b=reference.view(np.uint32)
    unequal=bits_a!=bits_b;different=int(np.count_nonzero(unequal))
    zero_sign=unequal&(actual==0)&(reference==0)
    return {'peak':float(np.max(np.abs(error))),'RMS':rms,'reference_RMS':reference_rms,
        'words':int(actual.size),'different_words':different,'equal_words':int(actual.size)-different,
        'word_exact':different==0,'numeric_nonzero':int(np.count_nonzero(error)),
        'signed_zero_only':int(np.count_nonzero(zero_sign)),
        'peak_coordinate':list(map(int,np.unravel_index(np.argmax(np.abs(error)),error.shape)))}
def stored_full(record,score,channel=None):
    Q=record['metric_kind']=='Q'
    if Q:
        full=score['full']
        return full['pooled_stereo']if channel is None else full['per_channel'][channel]['metrics']
    return score['all']if channel is None else score['per_channel'][channel]
def normalize(record,value):
    if record['metric_kind']=='Q':
        return {'peak':value['max_absolute_error_fs'],'RMS':value['error_rms_fs'],'reference_RMS':value['reference_rms_fs'],
            'words':value['sample_word_count'],'different_words':value['different_float32_word_count'],
            'equal_words':value['sample_word_count']-value['different_float32_word_count'],'word_exact':value['word_exact'],
            'numeric_nonzero':value['numeric_nonzero_error_count'],'signed_zero_only':value['signed_zero_only_difference_count']}
    return {'peak':value['peak_FS'],'RMS':value['rms_FS'],'reference_RMS':value['reference_rms_FS'],
        'words':value['words'],'equal_words':value['equal_words'],'different_words':value['words']-value['equal_words'],
        'word_exact':value['bitwise_exact'],'peak_coordinate':value['peak_at_frame_channel']}
def metric_compare(key,computed,expected):
    for field,value in expected.items():discrepancy(key,field,computed[field],value)
def numeric(m):return m['peak']<=1e-6 and(m['RMS']==0 or(m['reference_RMS']>0 and m['RMS']/m['reference_RMS']<=1e-5))
def gates(record,before,after,words_exact):
    minimum=record['minimum_full_improvement']
    return {'no_strict_peak_regression':after['peak']<=before['peak'],
        'no_strict_RMS_regression':after['RMS']<=before['RMS'],
        'no_old_peak_pass_loss':not(before['peak']<=1e-6)or after['peak']<=1e-6,
        'no_old_numeric_pass_loss':not numeric(before)or numeric(after),
        'no_old_exact_record_loss':not before['word_exact']or after['word_exact'],
        'required_H2_output_words_preserved':not record['require_H3_H2_complete_words']or words_exact,
        'prospective_full_peak_improvement':minimum is None or after['peak']<=(1-minimum)*before['peak'],
        'prospective_full_RMS_improvement':minimum is None or after['RMS']<=(1-minimum)*before['RMS']}


def mean_groups(rows):
    import numpy as np
    groups=[]
    def add(label,selected):
        before=float(np.sum(np.asarray([r['before']['RMS']for r in selected],np.float64))/len(selected))
        after=float(np.sum(np.asarray([r['after']['RMS']for r in selected],np.float64))/len(selected))
        groups.append({**label,'records':len(selected),'before_mean_RMS':before,'after_mean_RMS':after,'nonincrease':after<=before})
    add({'group':'all'},rows)
    fields=('suite','kind','family','rate','history','block','scalar')
    for field in('panel',)+fields:
        get=lambda r:r['panel']if field=='panel'else r['row'][field]
        for value in sorted({get(r)for r in rows},key=str):add({'field':field,'value':value},[r for r in rows if get(r)==value])
    for key in sorted({tuple(r['row'][f]for f in fields)for r in rows},key=str):
        add({'cohort':dict(zip(fields,key))},[r for r in rows if tuple(r['row'][f]for f in fields)==key])
    automation=[r for r in rows if r['row']['family']=='automation']
    if automation:
        add({'group':'automation'},automation)
        for label,selected in [('all_panels',automation),('original_known930',[r for r in automation if r['panel']=='known930'])]:
            if not selected:continue
            fields2=('rate','history','block','case')
            def get(r,field):return r['row'].get('case',r['row']['kind'])if field=='case'else r['row'][field]
            for field in fields2:
                for value in sorted({get(r,field)for r in selected},key=str):
                    add({'automation_scope':label,'field':field,'value':value},[r for r in selected if get(r,field)==value])
            for key in sorted({tuple(get(r,f)for f in fields2)for r in selected},key=str):
                add({'automation_scope':label,'joint_group':dict(zip(fields2,key))},[r for r in selected if tuple(get(r,f)for f in fields2)==key])
    return groups


def main():
    records,declared=control_checks()
    import numpy as np
    rows=[]
    for record,old in zip(records,declared['rows']):
        key=record['key'];row=record['row'];start=len(issues)
        discrepancy(key,'row metadata',row,old['row']);discrepancy(key,'panel',record['panel'],old['panel'])
        ref=load(record['reference'],row);h2=load(record['h2'],row);h3=load(old['output'],row)
        computed={}
        for name,values in [('before',h2),('after',h3)]:
            computed[name]=metric(values,ref)
            metric_compare(key+'/'+name+'/stereo',computed[name],normalize(record,stored_full(record,old[name])))
            for ch in range(2):
                channel=metric(values[:,ch],ref[:,ch]);computed[name]['channel'+str(ch)]=channel
                metric_compare(key+'/'+name+'/channel'+str(ch),channel,normalize(record,stored_full(record,old[name],ch)))
        metric_compare(key+'/declared H2 baseline',computed['before'],normalize(record,record['h2_full_metric']))
        exact=bool(np.array_equal(h2.view(np.uint32),h3.view(np.uint32)))
        own_gates=gates(record,computed['before'],computed['after'],exact)
        discrepancy(key,'gates',own_gates,old['gates'])
        discrepancy(key,'all_record_gates_pass',all(own_gates.values()),old['all_record_gates_pass'])
        discrepancy(key,'H3_H2_complete_words_exact',exact,old['H3_H2_complete_words_exact'])
        discrepancy(key,'before_RMS',computed['before']['RMS'],old['before_RMS'])
        discrepancy(key,'after_RMS',computed['after']['RMS'],old['after_RMS'])
        rows.append({'key':key,'panel':record['panel'],'row':row,'before':computed['before'],'after':computed['after'],
            'H3_H2_complete_words_exact':exact,'required_preservation':record['require_H3_H2_complete_words'],
            'minimum_full_improvement':record['minimum_full_improvement'],'gates':own_gates,
            'all_record_gates_pass':all(own_gates.values()),'discrepancy_count':len(issues)-start})
        if len(rows)%100==0:print('independent full records',len(rows),'/994',flush=True)
    primary=OUT/'FULL-RECORD-AUDIT.json'
    dump(primary,{'rows':rows,'all994_records_retained':True,'no_alignment_fitted_gain_trim_normalization_or_rerender':True})
    groups=mean_groups(rows)
    discrepancy('mean groups','count',len(groups),len(declared['mean_groups']))
    discrepancy('mean groups','complete labels/order/values',groups,declared['mean_groups'])
    scientific=all(r['all_record_gates_pass']for r in rows)and all(g['nonincrease']for g in groups)
    discrepancy('scientific','all_pass',scientific,declared['all_pass'])
    dump(OUT/'MEAN-GROUP-AUDIT.json',{'groups':groups,'declared_groups':len(declared['mean_groups']),'all_nonincrease':all(g['nonincrease']for g in groups)})
    dump(OUT/'DISCREPANCIES.json',{'discrepancies':issues,'count':len(issues),'every_discrepancy_retained':True})
    # Rehash all immutable source/metadata and output pins after numerical analysis.
    closure=verify(read(OUT/'SOURCE-FROZEN.json')['files'],'final source/metadata closure')
    closure+=verify(read(STUDY/'AUDIO-KNOWN.json')['files'],'final known994 output closure')
    dump(OUT/'FINAL-CLOSURE.json',{'all_pass':not closure,'failures':closure})
    result={'all_pass':not issues and not closure and scientific,'source_freeze_sha256':sha(OUT/'SOURCE-FROZEN.json'),
        'Root_GO_sha256':sha(OUT/'ROOT-GO.json'),'known_records':len(rows),'pooled_metric_pairs':2*len(rows),
        'channel_metric_pairs':4*len(rows),'mean_groups':len(groups),'H3_H2_word_exact_records':sum(r['H3_H2_complete_words_exact']for r in rows),
        'individual_minimum_improvement_records':sum(r['minimum_full_improvement']is not None for r in rows),
        'discrepancy_count':len(issues),'closure_failures':len(closure),'scientific_gates_all_pass':scientific,
        'no_fresh_response_prediction_native_or_reference_execution':True,
        'files':{str(p):sha(p)for p in (primary,OUT/'MEAN-GROUP-AUDIT.json',OUT/'DISCREPANCIES.json',OUT/'CONTROLS.json',OUT/'FINAL-CLOSURE.json')}}
    dump(OUT/'COMPLETE.json',result)
    print('independent known994 COMPLETE',result['all_pass'],'discrepancies',len(issues),flush=True)
    assert result['all_pass'],result


if __name__=='__main__':
    try:main()
    except BaseException as error:
        dump(OUT/'FAILURE.json',{'error':repr(error),'all_partial_results_retained_no_retry':True,'discrepancies_so_far':issues})
        raise
