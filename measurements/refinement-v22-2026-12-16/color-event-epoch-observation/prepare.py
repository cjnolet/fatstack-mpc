"""Compact fixed public event-epoch observation; no work on import."""
from pathlib import Path
import hashlib,importlib.util,json,subprocess,sys
sys.dont_write_bytecode=True
if sys.flags.optimize:
    raise RuntimeError("Assertions required; optimized Python is forbidden.")
OUT=Path(__file__).resolve().parent
BASE=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
V12=BASE/'measurements/refinement-v12-2026-12-16'
RATE=96000;BLOCK=127;PRIME=24000;NOOP=168000;STEP=240000;STEP13=240013
FRAMES=276913;RESPONSE=4096;EXTRA=37;AMPLITUDE=2.**-17
AGES=(-1,0,1,18,19,20,31,32,33,50,51,52,63,64,65,95,96,97,127,128,129)
PROBES=('zero.wav',)+tuple('age-minus1.wav'if a==-1 else f'age-{a:05d}.wav'for a in AGES)
SCALARS=(('quarter',.25,.3327597677707672,1051352957,19),('eighth',.125,.2491404414176941,1048518316,20))
REPEATS=('repeat-a','repeat-b');ROLES=('native','actual','reference');COUNT=176
THRESHOLD=float.fromhex('0x1.4f8bp-17');SIGNIFICANT_THRESHOLD=1e-12

def read(path):return json.loads(Path(path).read_text())
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb')as stream:
        for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def dump(path,value):
    with Path(path).open('x')as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def verify(files):
    for path,digest in files.items():assert sha(path)==digest,path
def inventory(folder):return{str(q.resolve()):sha(q)for q in sorted(Path(folder).rglob('*'))if q.is_file()}
def module(pin):
    assert sha(pin['path'])==pin['sha256']
    spec=importlib.util.spec_from_file_location('pinned_'+pin['sha256'],pin['path'])
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def jobs():return read(OUT/'JOBS.json')['jobs']
def records():return read(OUT/'RECORDS.json')['records']
def calls(block):
    offset=number=0;result=[]
    while offset<FRAMES:
        end=min(offset+block,FRAMES)
        for event in (NOOP,STEP,STEP13):
            if offset<event<end:end=event
        result.append(dict(begin=offset,end=end,index=number));offset=end;number+=1
    return result
def chunks(block):return[(begin,min(begin+64,c['end']),c['index'])for c in calls(block)for begin in range(c['begin'],c['end'],64)]

def source_check():
    if sys.flags.optimize:raise RuntimeError('Optimized Python is forbidden.')
    lock=read(OUT/'SOURCE-LOCK.json');verify(lock['files']);verify(lock['external_source_metadata_files'])
    frozen=read(OUT/'FROZEN-BEFORE.json')
    assert frozen['source_lock_sha256']==sha(OUT/'SOURCE-LOCK.json')
    assert frozen['protocol_sha256']==sha(OUT/'PROTOCOL.json')
    assert frozen['head_binding_sha256']==sha(OUT/'HEAD-BINDING.json')
    assert frozen['records_per_role']==COUNT and frozen['shared_inputs']==44
    pin=frozen['independent_review'];assert sha(pin['path'])==pin['sha256']
    reviewed=read(pin['path']);assert reviewed['all_required_source_controls_pass']is True
    assert reviewed['source_lock_sha256']==sha(OUT/'SOURCE-LOCK.json')
    return read(OUT/'REFERENCES.json')

def passed(stage):
    assert not(OUT/('FAILURE-'+stage+'.json')).exists()
    receipt=read(OUT/('RECEIPT-'+stage+'.json'));runtime=read(OUT/('RUNTIME-'+stage+'.json'))
    assert receipt['all_pass']is True and runtime['all_pass']is True
    assert runtime['call_error']is None and runtime['post_error']is None
    for value in (receipt,runtime):
        assert value['source_lock_sha256']==sha(OUT/'SOURCE-LOCK.json')
        assert value['source_freeze_sha256']==sha(OUT/'FROZEN-BEFORE.json')
    verify(receipt['files'])
    if stage in ROLES:
        expected=inventory(OUT/'renders'/stage)
        if stage=='reference':expected[str(OUT/'PRIMARY-SCORES.json')]=sha(OUT/'PRIMARY-SCORES.json')
        assert expected==receipt['files']
        assert receipt['outputs']==COUNT and receipt['controls']['all_pass']is True
        verify(receipt['controls']['files'])
        if stage=='actual':assert receipt['native_parity_all176_exact']is True
    return receipt

def authorize(stage):
    assert stage in('inputs','native','actual','reference','analysis')
    refs=source_check();go=read(OUT/('ROOT-GO-'+stage+'.json'))
    assert go['stage']==stage and go['authorized']is True
    for key,name in [('source_lock_sha256','SOURCE-LOCK.json'),('source_freeze_sha256','FROZEN-BEFORE.json'),('protocol_sha256','PROTOCOL.json')]:assert go[key]==sha(OUT/name)
    for prefix in('RECEIPT-','RUNTIME-','FAILURE-'):assert not(OUT/(prefix+stage+'.json')).exists()
    previous={'inputs':(),'native':('inputs',),'actual':('inputs','native'),'reference':('inputs','native','actual'),'analysis':('inputs','native','actual','reference')}[stage]
    assert set(go['prerequisites'])==set(previous)
    for name in previous:
        assert go['prerequisites'][name]=={'receipt_sha256':sha(OUT/('RECEIPT-'+name+'.json')),'runtime_sha256':sha(OUT/('RUNTIME-'+name+'.json'))}
        passed(name)
    if stage in('inputs','native','actual'):assert not(OUT/'renders/reference').exists()
    return refs

def environment_check():
    refs=source_check();head=read(OUT/'HEAD-BINDING.json')
    assert head['canonical_head']==refs['canonical_H2_checkpoint']
    observed=subprocess.run(['/usr/bin/git','-C',head['canonical'],'rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip()
    assert observed==head['canonical_head'];verify(head['canonical_files'])
    for path,mode in head['canonical_modes'].items():assert Path(path).stat().st_mode==mode
    legacy=module(refs['legacy_control'])
    host,admission=legacy.host_check(legacy.read(legacy.OUT/'CONTROL-FROZEN.json'))
    assert host['binary']==refs['host_binary'];runtime=legacy.runtime_check()
    pin=refs['H2_compile_receipt'];assert sha(pin['path'])==pin['sha256'];build=read(pin['path'])
    assert build['source_sha256']==refs['H2_source_sha256'] and build['returncode']==0 and build['compiled_before_any_load_or_render']is True
    verify(refs['H2_immutable_compile_dependencies'])
    assert sha(build['source_file'])==build['source_sha256'] and sha(build['bridge_file'])==build['bridge_sha256']
    assert build['library_file']==refs['native_library']['path']
    assert sha(build['library_file'])==build['library_sha256']==refs['native_library']['sha256']
    pin=refs['actual_binding'];assert sha(pin['path'])==pin['sha256'];binding=read(pin['path'])
    assert binding['exact_H2_source_sha256']==refs['H2_source_sha256'] and binding['build_succeeded']is True
    assert binding['bundle']==refs['actual_bundle'] and binding['bundle_files']==refs['actual_bundle_files']
    verify(binding['bundle_files']);assert inventory(binding['bundle'])==binding['bundle_files']
    verify(refs['reference_bundle_files']);assert inventory(refs['reference_bundle'])==refs['reference_bundle_files']
    return dict(canonical_head=observed,runtime=runtime,host_admission=admission,host_binary=host['binary'],native_library=refs['native_library'],actual_bundle_files=refs['actual_bundle_files'],reference_bundle_files=refs['reference_bundle_files'])

def environment_finish(stage,before,error):
    after=None;post_error=None
    try:
        after=environment_check();assert before==after
    except BaseException as caught:post_error=repr(caught)
    dump(OUT/('RUNTIME-'+stage+'.json'),dict(source_lock_sha256=sha(OUT/'SOURCE-LOCK.json'),source_freeze_sha256=sha(OUT/'FROZEN-BEFORE.json'),before=before,after=after,call_error=error,post_error=post_error,all_pass=error is None and post_error is None))
    if post_error is not None:raise RuntimeError('Post-stage source/HEAD/runtime/artifact audit failed: '+post_error)
