"""Existing-data-only diagnostic of an already rejected fixed graph."""
from pathlib import Path
import hashlib,importlib.util,json,subprocess,sys
sys.dont_write_bytecode=True
if sys.flags.optimize:raise RuntimeError('Assertions required; optimized Python is forbidden.')
OUT=Path(__file__).resolve().parent
COUNT=84;ROLES=('baseline','candidate')

def read(path):return json.loads(Path(path).read_text())
def sha(path):
    value=hashlib.sha256()
    with Path(path).open('rb')as stream:
        for block in iter(lambda:stream.read(1<<20),b''):value.update(block)
    return value.hexdigest()
def dump(path,value):
    with Path(path).open('x')as stream:json.dump(value,stream,indent=2,allow_nan=False);stream.write('\n')
def verify(files):
    for path,digest in files.items():assert sha(path)==digest,path
def inventory(folder):return{str(path.resolve()):sha(path)for path in sorted(Path(folder).rglob('*'))if path.is_file()}
def sha256_buffer(value):return hashlib.sha256(value.tobytes()).hexdigest()
def module(pin):
    assert sha(pin['path'])==pin['sha256']
    spec=importlib.util.spec_from_file_location('spectrum_pinned_'+pin['sha256'],pin['path']);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def rows():return read(OUT/'RECORDS.json')['records']
def spectral_records():return[dict(item['record'],outputs=item['outputs'])for item in rows()]

def source_check():
    if sys.flags.optimize:raise RuntimeError('Optimized Python is forbidden.')
    lock=read(OUT/'SOURCE-LOCK.json');verify(lock['files']);verify(lock['external_source_metadata_files'])
    frozen=read(OUT/'FROZEN-BEFORE.json')
    for key,name in [('source_lock_sha256','SOURCE-LOCK.json'),('protocol_sha256','PROTOCOL.json'),('head_binding_sha256','HEAD-BINDING.json')]:assert frozen[key]==sha(OUT/name)
    pin=frozen['independent_review'];assert sha(pin['path'])==pin['sha256'];review=read(pin['path'])
    assert review['all_required_source_controls_pass']is True and review['source_lock_sha256']==sha(OUT/'SOURCE-LOCK.json')
    refs=read(OUT/'REFERENCES.json');pin=refs['original_failed_screen'];assert sha(pin['path'])==pin['sha256']
    assert read(pin['path'])['all_fixed_screen_gates_pass']is False
    return refs

def compiled(role):
    assert role in ROLES;refs=read(OUT/'REFERENCES.json');pin=refs['compiled'][role]
    origin=module(refs['origin_prepare']);receipt=origin.compile_receipt(pin['model'])
    assert sha(pin['compile_receipt']['path'])==pin['compile_receipt']['sha256']
    assert receipt==read(pin['compile_receipt']['path'])
    assert receipt['model_sha256']==pin['model_source_sha256']and receipt['bridge_sha256']==pin['bridge_sha256']
    assert receipt['library']==pin['library']['path']and receipt['library_sha256']==sha(receipt['library'])==pin['library']['sha256']
    return receipt

def environment_check():
    refs=source_check();head=read(OUT/'HEAD-BINDING.json')
    observed=subprocess.run(['/usr/bin/git','-C',head['canonical'],'rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip()
    assert observed==head['canonical_head']==refs['canonical_H2_checkpoint'];verify(head['canonical_files'])
    for path,mode in head['canonical_modes'].items():assert Path(path).stat().st_mode==mode
    origin=module(refs['origin_prepare']);origin.source_check()
    builds={role:compiled(role)for role in ROLES}
    pin=refs['original_candidate_final_audit'];assert sha(pin['path'])==pin['sha256'];audit=read(pin['path'])
    assert audit['final_source_runtime_audit_passed']is True and audit['final_audit_error']is None
    return dict(canonical_head=observed,compiled={role:refs['compiled'][role]for role in ROLES},original_six_screen_still_FAILED=True)

def passed(stage):
    assert not(OUT/('FAILURE-'+stage+'.json')).exists()
    receipt=read(OUT/('RECEIPT-'+stage+'.json'));runtime=read(OUT/('RUNTIME-'+stage+'.json'))
    assert receipt['all_pass']is True and runtime['all_pass']is True and runtime['call_error']is None and runtime['post_error']is None
    for value in(receipt,runtime):assert value['source_lock_sha256']==sha(OUT/'SOURCE-LOCK.json')and value['source_freeze_sha256']==sha(OUT/'FROZEN-BEFORE.json')
    verify(receipt['files'])
    if stage in ROLES:
        assert receipt['records']==COUNT and len(receipt['rows'])==COUNT and receipt['diagnostic_only']is True and receipt['prior_strict_six_screen_pass']is False
        assert {row['key']for row in receipt['rows']}=={item['record']['key']for item in rows()}
        expected=inventory(OUT/'renders'/stage)
        if stage=='candidate':expected[str(OUT/'RAW-RESULTS.json')]=sha(OUT/'RAW-RESULTS.json')
        assert expected==receipt['files']
        if stage=='baseline':
            assert receipt['all84_full_words_exact_current_H2_cache']is True and receipt['all84_original_scores_exact']is True
            assert all(row['full_words_exact_H2_cache']and row['original_score_exact']for row in receipt['rows'])
            for row in receipt['rows']:
                item=next(value for value in rows()if value['record']['key']==row['key'])
                assert row['before']==row['after']==item['accepted_H2_score']
                assert row['raw_audio_sha256']==item['accepted_H2_cache']['raw_audio_sha256']
        else:assert receipt['acquisition_complete_not_scientific_acceptance']is True
    return receipt

def authorize(stage):
    assert stage in('baseline','candidate','analysis')
    refs=source_check();go=read(OUT/('ROOT-GO-'+stage+'.json'))
    assert go['authorized']is True and go['stage']==stage and go['diagnostic_only']is True and go['prior_screen_failure_not_waived']is True
    for key,name in [('source_lock_sha256','SOURCE-LOCK.json'),('source_freeze_sha256','FROZEN-BEFORE.json'),('protocol_sha256','PROTOCOL.json')]:assert go[key]==sha(OUT/name)
    assert go['original_failed_screen_sha256']==refs['original_failed_screen']['sha256']
    for prefix in('RECEIPT-','RUNTIME-','FAILURE-'):assert not(OUT/(prefix+stage+'.json')).exists()
    previous={'baseline':(),'candidate':('baseline',),'analysis':('baseline','candidate')}[stage]
    assert set(go['prerequisites'])==set(previous)
    for name in previous:
        assert go['prerequisites'][name]=={'receipt_sha256':sha(OUT/('RECEIPT-'+name+'.json')),'runtime_sha256':sha(OUT/('RUNTIME-'+name+'.json'))}
        passed(name)
    return refs

def environment_finish(stage,before,error):
    after=None;post_error=None
    try:after=environment_check();assert before==after
    except BaseException as caught:post_error=repr(caught)
    dump(OUT/('RUNTIME-'+stage+'.json'),dict(source_lock_sha256=sha(OUT/'SOURCE-LOCK.json'),source_freeze_sha256=sha(OUT/'FROZEN-BEFORE.json'),before=before,after=after,call_error=error,post_error=post_error,all_pass=error is None and post_error is None,diagnostic_only=True))
    if post_error is not None:raise RuntimeError(post_error)
