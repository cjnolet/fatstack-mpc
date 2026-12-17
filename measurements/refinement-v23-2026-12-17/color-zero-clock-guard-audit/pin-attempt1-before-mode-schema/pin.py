"""Standard-library metadata/runtime pin before independent audit's first PCM."""
from pathlib import Path
import ast,hashlib,importlib.metadata,json,platform,struct,sys
O=Path(__file__).resolve().parent;P=O.parent/'color-zero-clock-guard';A=O.parent/'color-zero-clock-period256-addendum'
def read(path):return json.loads(Path(path).read_text())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
for path in O.glob('*.py'):ast.parse(path.read_text(),filename=str(path))
assert not(O/'SOURCE-BEFORE.json').exists()
for stage in ('inputs','native','actual','reference','analysis'):
    assert read(P/('RECEIPT-'+stage+'.json'))['all_pass']is True
    assert read(P/('RUNTIME-'+stage+'.json'))['all_pass']is True
assert read(A/'COMPLETE.json')['all_source_data_and_runtime_controls_pass']is True
runtime_path=P.parent.parent/'refinement-v19-2026-12-16/automation-localization/PYTHON-RUNTIME.json';runtime=read(runtime_path)
identity=dict(executable=str(Path(sys.executable).resolve()),version=sys.version,machine=platform.machine(),pointer_bits=struct.calcsize('P')*8,numpy_version=importlib.metadata.version('numpy'),scipy_version=importlib.metadata.version('scipy'))
assert identity==runtime['identity']
for path,h in runtime['files'].items():assert sha(path)==h,path
for folder,expected in runtime['package_file_sets'].items():
    actual=sorted(str(path.resolve())for path in Path(folder).rglob('*')if path.is_file()and'__pycache__'not in path.parts and path.suffix!='.pyc')
    assert actual==expected,folder
metadata={str(path):sha(path)for folder in(P,A)for path in folder.rglob('*')if path.is_file()and path.suffix in{'.py','.md','.json','.csv','.log'}}
metadata.update(runtime['files']);metadata[str(runtime_path)]=sha(runtime_path)
metadata.update({str(path):sha(path)for path in O.glob('*')if path.is_file()})
old=O.parent/'color-left-polarity-zero-fresh-process-audit/audit.py';metadata[str(old)]=sha(old)
binding=read(P/'HEAD-BINDING.json')
for path,h in binding['canonical_files'].items():
    assert sha(path)==h and Path(path).stat().st_mode&0o7777==binding['canonical_file_modes'][path],path
payload={}
for stage in ('inputs','native','actual','reference'):
    for path,h in read(P/('RECEIPT-'+stage+'.json'))['files'].items():
        if Path(path).suffix=='.wav':payload[path]=h
for role,pins in read(P/'CACHE-CONTROLS.json')['outputs'].items():
    for pin in pins.values():payload[pin['path']]=pin['sha256']
metadata[str(P/'CACHE-CONTROLS.json')]=sha(P/'CACHE-CONTROLS.json')
value=dict(status='SOURCE_RESULT_METADATA_AND_RUNTIME_PINNED_BEFORE_PCM',metadata_files=metadata,payload_files=payload,audit_source_sha256=sha(O/'audit.py'),runtime_identity=identity,execution_python=sys.executable,
    Root_GO='Root explicit clock-audit GO after all five main stages and period256 addendum COMPLETE; source/pins then one independent numeric audit authorized.',
    main_freeze_sha256=sha(P/'FROZEN-BEFORE.json'),main_analysis_receipt_sha256=sha(P/'RECEIPT-analysis.json'),addendum_complete_sha256=sha(A/'COMPLETE.json'),
    runtime_file_and_package_sets_checked=True,no_PCM_producer_import_model_or_library_execution_before_pin=True)
with(O/'SOURCE-BEFORE.json').open('x')as stream:json.dump(value,stream,indent=2);stream.write('\n')
print(json.dumps(dict(audit_source_sha256=value['audit_source_sha256'],source_before_sha256=sha(O/'SOURCE-BEFORE.json'),metadata_files=len(metadata),declared_payload_files=len(payload),AST_and_runtime_identity_PASS=True),indent=2))
