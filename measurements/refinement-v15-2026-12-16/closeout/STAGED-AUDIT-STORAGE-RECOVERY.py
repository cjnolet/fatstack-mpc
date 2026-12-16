#!/usr/bin/env python3
"""Receipt-storage adapter only; original auditor and all checks stay unchanged."""
from pathlib import Path
import gzip,hashlib,io,json,sys
sys.dont_write_bytecode=True
SOURCE=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v15-2026-12-16/closeout')
sys.path.insert(0,str(SOURCE))
import audit_index as audit
import common as c
original_create=c.create
expected=c.OUT/'STAGED-BLOB-VERIFICATION.json'
def create(path,value):
    path=Path(path)
    if path!=expected:
        return original_create(path,value)
    raw=c.json_bytes(value)
    archive=c.OUT/'archives/STAGED-BLOB-VERIFICATION.json.gz'
    buf=io.BytesIO()
    with gzip.GzipFile(filename='',mode='wb',compresslevel=9,fileobj=buf,mtime=0) as stream:
        stream.write(raw)
    encoded=buf.getvalue()
    assert gzip.decompress(encoded)==raw
    assert encoded[:10]==bytes([31,139,8,0,0,0,0,0,2,255])
    with archive.open('xb') as stream:stream.write(encoded)
    compact={k:v for k,v in value.items() if not k.startswith('whitespace_')}
    compact['whitespace_checks']={k:{x:y for x,y in v.items() if x!='diagnostics'} for k,v in value.items() if k.startswith('whitespace_')}
    compact['full_exact_audit_report']={'archive_repo_relative_path':c.reporel(archive),'archive_sha256':hashlib.sha256(encoded).hexdigest(),'archive_bytes':len(encoded),'original_repo_relative_alias':c.reporel(expected),'original_bytes':len(raw),'original_sha256':hashlib.sha256(raw).hexdigest(),'all_diagnostics_preserved':True,'gzip_roundtrip_byte_exact':True,'deterministic_header':True}
    compact['storage_recovery']={'original_auditor_source_sha256':c.sha(c.OUT/'audit_index.py'),'original_common_source_sha256':c.sha(c.OUT/'common.py'),'only_receipt_storage_changed':True,'no_numeric_or_audit_check_changed':True,'first_size_failure_retained_in_target':'measurements/refinement-v15-2026-12-16/closeout/STAGED-AUDIT-STORAGE-FAILURE.json'}
    return original_create(path,compact)
c.create=create
args=sys.argv[1:]
assert len(args)%2==0
values={};extra=[]
for key,value in zip(args[::2],args[1::2]):
    if key=='--extra':extra.append(value)
    else:assert key=='--manifest-sha';values[key]=value
audit.main(values['--manifest-sha'],extra,str(expected))
