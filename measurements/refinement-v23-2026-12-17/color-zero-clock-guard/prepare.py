"""Root-gated public waveform contrast; source metadata only on import."""
from pathlib import Path
import hashlib, importlib.metadata, json, platform, struct, subprocess, sys
sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
RATE = 96000
BLOCK = 128
ONSET = 192000
END = 384000
FRAMES = 480037
SEED = 0xC0F23A17
PROBES = ('zero.wav',)
COLORS = (('c000', 0.), ('c025', .25))
CONTEXTS = ('A', 'B', 'C')
REPEATS = ('repeat-a', 'repeat-b')
ROLES = ('native', 'actual', 'reference')
COUNT = 12
STAGES = ('inputs', 'native', 'actual', 'reference', 'analysis')
SIGNIFICANT = 1e-12
PUBLIC_ACTIVITY_BOUNDARY = float.fromhex('0x1.4f8bp-17')

def read(path): return json.loads(Path(path).read_text())
def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def dump(path, value):
    with Path(path).open('x') as f: f.write(json.dumps(value, indent=2, allow_nan=False) + '\n')
def verify(files):
    for name, digest in files.items(): assert sha(name) == digest, name
def pincheck(pin):
    assert sha(pin['path']) == pin['sha256'], pin['path']
    return pin['path']
def inventory(folder):
    return {str(q.resolve()): sha(q) for q in sorted(Path(folder).rglob('*')) if q.is_file()}
def records(): return read(OUT / 'RECORDS.json')['records']
def jobs(): return read(OUT / 'JOBS.json')['jobs']
def bindings():
    return dict(source_lock_sha256=sha(OUT/'SOURCE-LOCK.json'), source_freeze_sha256=sha(OUT/'FROZEN-BEFORE.json'))

def source_check():
    if sys.flags.optimize: raise RuntimeError('Assertions required; Python -O/-OO forbidden.')
    lock = read(OUT/'SOURCE-LOCK.json'); verify(lock['files']); verify(lock['external_metadata_and_source'])
    freeze = read(OUT/'FROZEN-BEFORE.json')
    for key, name in (('source_lock_sha256','SOURCE-LOCK.json'), ('protocol_sha256','PROTOCOL.json'), ('head_binding_sha256','HEAD-BINDING.json')):
        assert freeze[key] == sha(OUT/name)
    assert freeze['records_per_role'] == COUNT and freeze['shared_inputs'] == 2
    review = read(pincheck(freeze['independent_review']))
    assert review['all_required_source_controls_pass'] is True
    assert review['source_lock_sha256'] == sha(OUT/'SOURCE-LOCK.json')
    assert review['protocol_sha256'] == sha(OUT/'PROTOCOL.json')
    return read(OUT/'REFERENCES.json')

def passed(stage):
    assert not (OUT/('FAILURE-'+stage+'.json')).exists()
    receipt = read(OUT/('RECEIPT-'+stage+'.json')); runtime = read(OUT/('RUNTIME-'+stage+'.json'))
    for item in (receipt, runtime):
        assert item['all_pass'] is True
        for key, value in bindings().items(): assert item[key] == value
    assert runtime['call_error'] is None and runtime['post_error'] is None
    verify(receipt['files'])
    if stage in ROLES:
        expected = inventory(OUT/'renders'/stage)
        if stage == 'reference': expected[str(OUT/'PRIMARY-SCORES.json')] = sha(OUT/'PRIMARY-SCORES.json')
        assert receipt['files'] == expected and receipt['outputs'] == COUNT
        assert receipt['technical_controls']['all_pass'] is True
        assert receipt['all4_Aoldcachewords_exact'] is True
        expected_cache = read(OUT/'CACHE-CONTROLS.json')['outputs'][stage]
        assert len(receipt['A_cache_rows']) == 4
        assert {r['job'] for r in receipt['A_cache_rows']} == set(expected_cache)
        assert all(r['prior'] == expected_cache[r['job']] and r['complete']['byte_exact'] for r in receipt['A_cache_rows'])
        verify(receipt['technical_controls']['files'])
        if stage == 'actual': assert receipt['all12_native_words_exact'] is True
    return receipt

def authorize(stage, worker=False):
    assert stage in STAGES
    refs = source_check(); go = read(OUT/('ROOT-GO-'+stage+'.json'))
    assert go['stage'] == stage and go['authorized'] is True
    for key, value in bindings().items(): assert go[key] == value
    assert go['protocol_sha256'] == sha(OUT/'PROTOCOL.json')
    for prefix in ('RECEIPT-', 'RUNTIME-', 'FAILURE-'):
        assert not (OUT/(prefix+stage+'.json')).exists(), 'No automatic retry'
    if not worker: assert not (OUT/('AUTHORIZATION-'+stage+'.json')).exists(), 'Stage already attempted'
    previous = STAGES[:STAGES.index(stage)]
    assert set(go['prerequisites']) == set(previous)
    for name in previous:
        assert go['prerequisites'][name] == {'receipt_sha256':sha(OUT/('RECEIPT-'+name+'.json')), 'runtime_sha256':sha(OUT/('RUNTIME-'+name+'.json'))}
        passed(name)
    if stage in ('inputs','native','actual'): assert not (OUT/'renders/reference').exists()
    return refs

def host_check(refs):
    # Exact admitted V20 host-chain predicates; no historical executor import.
    frozen = read(pincheck(refs['host_control_freeze']))
    pin = frozen['approved_host_admission']; approved = read(pincheck(pin))
    draft_path = pincheck(refs['host_draft_admission']); draft = read(draft_path)
    expected = {**draft, 'status':'ROOT_APPROVED_FOR_THIS_STUDY', 'Root_approved':True, 'draft_admission_sha256':sha(draft_path)}
    assert approved == expected and draft['binary'] == refs['host_binary']
    verify(draft['files'])
    manifests = draft['external_manifests_to_expand_before_after_stages']
    for item in manifests.values(): pincheck(item)
    prep = read(manifests['prebuild_dependencies']['path'])
    verify(prep['JUCE_files_hashed_not_copied']); verify(prep['toolchain_files_hashed_no_execution'])
    declared = read(manifests['declared_dependencies']['path']); verify(declared['dependencies'])
    for row in declared['units']:
        assert sha(row['object']) == row['object_sha256']
        assert sha(row['dependency_file']) == row['dependency_file_sha256']
    return dict(binary=draft['binary'], admission=pin)

def environment_check():
    refs = source_check(); head = read(OUT/'HEAD-BINDING.json')
    caches = read(OUT/'CACHE-CONTROLS.json'); verify(caches['metadata'])
    pincheck(caches['input_A'])
    for role in ROLES:
        for pin in caches['outputs'][role].values(): pincheck(pin)
    assert head['canonical_head'] == refs['canonical_H2_checkpoint'] == 'e5ca2137289f1c07e018ded9d94fc9cdd44d66e1'
    actual = subprocess.check_output(['/usr/bin/git','-C',head['canonical'],'rev-parse','HEAD'], text=True).strip()
    assert actual == head['canonical_head']; verify(head['canonical_files'])
    for path, mode in head['canonical_modes'].items(): assert Path(path).stat().st_mode == mode
    runtime = read(pincheck(refs['python_runtime'])); verify(runtime['files'])
    identity = dict(executable=str(Path(sys.executable).resolve()), version=sys.version, machine=platform.machine(), pointer_bits=struct.calcsize('P')*8,
        numpy_version=importlib.metadata.version('numpy'), scipy_version=importlib.metadata.version('scipy'))
    assert identity == runtime['identity']
    for folder, expected in runtime['package_file_sets'].items():
        observed = sorted(str(q.resolve()) for q in Path(folder).rglob('*') if q.is_file() and '__pycache__' not in q.parts and q.suffix != '.pyc')
        assert observed == expected
    host = host_check(refs)
    build = read(pincheck(refs['H2_compile_receipt']))
    assert build['source_sha256'] == refs['H2_source_sha256'] and build['returncode'] == 0 and build['compiled_before_any_load_or_render'] is True
    verify(refs['H2_immutable_compile_dependencies'])
    assert sha(build['source_file']) == build['source_sha256'] and sha(build['bridge_file']) == build['bridge_sha256']
    assert build['library_file'] == refs['native_library']['path']
    assert sha(build['library_file']) == build['library_sha256'] == refs['native_library']['sha256']
    binding = read(pincheck(refs['actual_binding']))
    assert binding['exact_H2_source_sha256'] == refs['H2_source_sha256'] and binding['build_succeeded'] is True
    assert binding['bundle'] == refs['actual_bundle'] and binding['bundle_files'] == refs['actual_bundle_files']
    assert inventory(refs['actual_bundle']) == refs['actual_bundle_files']
    assert inventory(refs['reference_bundle']) == refs['reference_bundle_files']
    return dict(canonical_head=actual, runtime=identity, host=host, native_library=refs['native_library'], actual_bundle_files=refs['actual_bundle_files'], reference_bundle_files=refs['reference_bundle_files'])

def environment_finish(stage, before, error):
    after = None; post_error = None
    try: after = environment_check(); assert before == after
    except BaseException as caught: post_error = repr(caught)
    dump(OUT/('RUNTIME-'+stage+'.json'), dict(**bindings(), before=before, after=after, call_error=error, post_error=post_error, all_pass=error is None and post_error is None))
    if post_error is not None: raise RuntimeError(post_error)
