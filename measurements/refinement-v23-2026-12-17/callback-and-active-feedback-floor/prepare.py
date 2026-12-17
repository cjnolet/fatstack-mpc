from pathlib import Path
import hashlib,json,sys,subprocess,platform,struct,importlib.metadata
sys.dont_write_bytecode=True
if sys.flags.optimize:
    raise RuntimeError("This frozen executor requires assertions; optimized Python is forbidden.")
OUT=Path(__file__).resolve().parent

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(path,value):
    with Path(path).open('x')as stream:json.dump(value,stream,indent=2,allow_nan=False);stream.write('\n')
def sha256_buffer(value):return hashlib.sha256(value.tobytes()).hexdigest()
def verify(files):
    for path,digest in files.items():assert sha(path)==digest,path

def source_check():
    frozen=read(OUT/'SOURCE-FROZEN.json')
    assert frozen['source_lock_sha256']==sha(OUT/'SOURCE-LOCK.json')
    locked=read(OUT/'SOURCE-LOCK.json')
    verify(locked['files']);verify(locked['external_source_files'])
    pin=frozen['independent_review'];assert sha(pin['path'])==pin['sha256']
    review=read(pin['path'])
    assert review['all_required_source_controls_pass']is True
    assert review['source_lock_sha256']==sha(OUT/'SOURCE-LOCK.json')
    assert review['protocol_sha256']==sha(OUT/'PROTOCOL.json')
    binding=read(OUT/'HEAD-BINDING.json')
    actual_head=subprocess.check_output(['/usr/bin/git','-C',binding['canonical'],'rev-parse','HEAD'],text=True).strip()
    assert actual_head==binding['canonical_head_observed_read_only']=='e5ca2137289f1c07e018ded9d94fc9cdd44d66e1'
    verify(binding['canonical_files'])
    for path,mode in binding['canonical_file_modes'].items():assert Path(path).stat().st_mode&0o7777==mode,path
    verify(read(locked['toolchain_metadata']['path'])['files'])
    runtime=read(locked['python_runtime_metadata']['path'])
    verify(runtime['files'])
    identity=dict(executable=str(Path(sys.executable).resolve()),version=sys.version,machine=platform.machine(),
        pointer_bits=struct.calcsize('P')*8,numpy_version=importlib.metadata.version('numpy'),scipy_version=importlib.metadata.version('scipy'))
    assert identity==runtime['identity']
    for folder,expected in runtime['package_file_sets'].items():
        current=sorted(str(q.resolve())for q in Path(folder).rglob('*')if q.is_file()and'__pycache__'not in q.parts and q.suffix!='.pyc')
        assert current==expected,folder
    return locked

def successful_stage(stage):
    assert not (OUT/('STAGE-FAILURE-'+stage+'.json')).exists()
    assert not (OUT/(stage+'-FAILURE.json')).exists()
    audit=read(OUT/('STAGE-AUDIT-'+stage+'.json'))
    assert audit['stage']==stage and audit['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
    assert audit['original_stage_error']is None
    assert audit['final_source_runtime_audit_passed']is True and audit['final_audit_error']is None
    return audit

def compile_receipt(model):
    receipt=read(OUT/('COMPILE-'+model+'.json'))
    assert receipt['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
    assert receipt['returncode']==0 and receipt['model']==model
    assert receipt['model_sha256']==sha(OUT/'models'/model/'model.cpp')
    assert receipt['bridge_sha256']==sha(OUT/'models'/model/'bridge.cpp')
    assert receipt['library_sha256']==sha(receipt['library'])
    assert receipt['command']==read(OUT/'BUILD-COMMANDS.json')['commands'][model]
    assert receipt['log_sha256']==sha(receipt['log'])
    build_stage='build-baseline'if model=='baseline'else'build-candidate'
    successful_stage(build_stage)
    build_GO=read(OUT/('ROOT-GO-'+build_stage+'.json'))
    assert build_GO['authorized']is True and build_GO['stage']==build_stage
    assert build_GO['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
    assert receipt['root_GO_sha256']==sha(OUT/('ROOT-GO-'+build_stage+'.json'))
    return receipt

def go(stage):
    frozen=source_check();receipt=read(OUT/('ROOT-GO-'+stage+'.json'))
    assert receipt['authorized']is True and receipt['stage']==stage
    assert receipt['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
    assert receipt['source_lock_sha256']==sha(OUT/'SOURCE-LOCK.json')
    assert receipt['protocol_sha256']==sha(OUT/'PROTOCOL.json')
    if stage in ('build-candidate','candidate'):
        successful_stage('baseline')
        parity=read(OUT/'BASELINE-PARITY.json')
        assert parity['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
        compile_receipt('baseline')
        assert parity['compile_receipt_sha256']==sha(OUT/'COMPILE-baseline.json')
        baseline_GO=read(OUT/'ROOT-GO-baseline.json')
        assert baseline_GO['authorized']is True and baseline_GO['stage']=='baseline'
        assert baseline_GO['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
        assert baseline_GO['compile_receipt_sha256']==sha(OUT/'COMPILE-baseline.json')
        assert parity['root_GO_sha256']==sha(OUT/'ROOT-GO-baseline.json')
        expected=read(OUT/'RECORDS.json')['records']
        assert parity['records']==12 and len(parity['rows'])==12
        assert {r['key']for r in parity['rows']}=={r['record']['key']for r in expected}
        assert all(r['full_words_exact_H2_cache']and r['original_score_exact']for r in parity['rows'])
        for row in parity['rows']:
            old=next(item for item in expected if item['record']['key']==row['key'])
            assert row['before']==row['after']==old['accepted_H2_score']
            assert row['raw_audio_sha256']==row['cache_raw_audio_sha256']
            if 'raw_audio_sha256'in old['accepted_H2_cache']:
                assert row['raw_audio_sha256']==old['accepted_H2_cache']['raw_audio_sha256']
            assert parity['outputs'][row['output']]==row['sha256']
        assert parity['all_twelve_full_words_exact_H2_cache']is True
        assert parity['all_twelve_original_scores_exact']is True
        assert receipt['baseline_parity_sha256']==sha(OUT/'BASELINE-PARITY.json')
        verify(parity['outputs'])
    return frozen,receipt
