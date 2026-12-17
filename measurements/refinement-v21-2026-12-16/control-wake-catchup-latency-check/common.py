"""Explicit H3 artifact binding for the exact original latency-only subset."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
PYTHON='/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python'
STAGES=('native-h3','analyze')
TIMEOUT=1200


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb')as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(path,value):
    with Path(path).open('x')as f:f.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def verify(files):
    for path,digest in files.items():assert sha(path)==digest,path
def refs():return read(OUT/'ARTIFACT-BINDING.json')
def rows():
    value=read(OUT/'RECORDS.json');records=value['records']
    assert len(records)==value['count']==108 and len({r['key']for r in records})==108
    assert len({r['pair_key']for r in records})==54 and len({r['group']for r in records})==18
    assert all(r['suite']=='latency54'and r['warmup_cycles']==0 for r in records)
    return records
def output_path(role,row):
    assert role=='h3';return(OUT/'renders/h3'/row['key']).with_suffix('.npy')
def receipt(stage):return OUT/('RECEIPT-'+stage+'.json')
def source_check():
    f=read(OUT/'SOURCE-FROZEN.json');verify(f['files'])
    assert f['source_preparation_sha256']==sha(OUT/'SOURCE-PREPARATION.json')
    a=refs()
    assert a['model']['sha256']=='6992c4cf69319d091e82a9c26aaf1653ecc0df0eb93c41a1ebe97da2522765b2'
    assert a['bridge']['sha256']=='cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9'
    for k in('model','bridge','candidate_library','compile_receipt','build_stage_receipt'):
        assert sha(a[k]['path'])==a[k]['sha256'],k
    compiled=read(a['compile_receipt']['path']);build=read(a['build_stage_receipt']['path'])
    assert compiled['model_sha256']==a['model']['sha256']and compiled['bridge_sha256']==a['bridge']['sha256']
    assert compiled['library']==a['candidate_library']and build['all_pass']is True
    helper=read(OUT/'SOURCE-PREPARATION.json')['runtime_helper']
    assert sha(helper['path'])==helper['sha256']
    spec=importlib.util.spec_from_file_location('admitted_H3_runtime',helper['path'])
    runtime=importlib.util.module_from_spec(spec);spec.loader.exec_module(runtime)
    return runtime.check()
def go(stage,snapshot=False):
    assert stage in STAGES
    a=read(OUT/('ROOT-GO-'+stage+'.json'))
    assert a['authorized']is True and a['stage']==stage
    assert a['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
    assert a['artifact_binding_sha256']==sha(OUT/'ARTIFACT-BINDING.json')
    if stage=='analyze':
        assert a['native_receipt_sha256']==sha(receipt('native-h3'))
        prior=read(receipt('native-h3'));assert prior['all_pass']is True and prior['records']==108
        verify(prior['files'])
        runtime_path=OUT/'RUNTIME-native-h3.json'
        assert a['native_runtime_receipt_sha256']==sha(runtime_path)
        runtime=read(runtime_path)
        assert runtime['all_pass']is True and runtime['call_error']is None and runtime['post_error']is None
    if snapshot:verify(read(OUT/'AUDIO-PINS.json')['files'])
    return source_check()
def finish_runtime(stage,before,path,error):
    after=post_error=None
    try:after=source_check();assert before==after
    except BaseException as caught:post_error=repr(caught)
    dump(path,{'stage':stage,'before':before,'after':after,'call_error':error,'post_error':post_error,
        'all_pass':error is None and post_error is None,'source_freeze_sha256':sha(OUT/'SOURCE-FROZEN.json')})
    assert post_error is None,post_error
