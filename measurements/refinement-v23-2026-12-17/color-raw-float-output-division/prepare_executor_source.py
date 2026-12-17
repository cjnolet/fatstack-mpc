#!/usr/bin/env python3
"""Source-only preparation of a newly bound executor; no producer imports."""
from pathlib import Path
import ast,difflib,json
O=Path(__file__).resolve().parent
R=O.parent.parent/'refinement-v22-2026-12-16'/'color-raw-six-double-normalization'
NAME='raw-six-float-output-division'
def write(n,s):
    with(O/n).open('x')as f:f.write(s)
old=(R/'prepare.py').read_text()
begin=old.index('def source_check():');end=old.index('\ndef successful_stage(',begin)
new_check='''def source_check():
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
'''
new=old[:begin]+new_check+old[end:]
needle="    assert receipt['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')\n    if stage in ('build-candidate','candidate'):"
replacement="    assert receipt['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')\n    assert receipt['source_lock_sha256']==sha(OUT/'SOURCE-LOCK.json')\n    assert receipt['protocol_sha256']==sha(OUT/'PROTOCOL.json')\n    if stage in ('build-candidate','candidate'):"
assert new.count(needle)==1;new=new.replace(needle,replacement,1)
assert 'd5460f88308110b7e2b17388835e67e10063689a'not in new
ast.parse(new);write('prepare.py',new)
run_old=(R/'run.py').read_text();run_new=run_old.replace('raw-six-double-normalization',NAME)
assert run_new.count(NAME)==2
ast.parse(run_new);write('run.py',run_new)
write('EXECUTOR-BINDING.patch',''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='old-prepare.py',tofile='V23-prepare.py')))
print('Prepared new-source gate and run source; not imported or executed.')
