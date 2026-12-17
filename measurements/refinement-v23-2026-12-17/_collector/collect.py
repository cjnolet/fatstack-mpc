#!/usr/bin/env python3
"""Root-gated whole-V23 byte collection; no DSP, array/audio decode or Git writes."""
from pathlib import Path
import argparse, ast, gzip, hashlib, json, os, stat

HERE = Path(__file__).resolve().parent
THRESHOLD = 1048576
BINARY = {'.wav','.aif','.aiff','.caf','.flac','.mp3','.m4a','.mp4','.ogg',
          '.npy','.npz','.f32','.f32le','.f32be','.f64','.f64le','.f64be',
          '.pcm','.raw','.s16le','.s24le','.s32le','.dylib','.so','.dll','.exe',
          '.bin','.dat','.pkl','.pickle','.o','.obj','.a','.lib','.bc','.pyc','.pyo',
          '.zip','.tar','.tgz','.7z','.xz','.zst','.png','.jpg','.jpeg','.gif','.pdf','.ico'}
MAGIC = (b'\xfe\xed\xfa\xce',b'\xce\xfa\xed\xfe',b'\xfe\xed\xfa\xcf',b'\xcf\xfa\xed\xfe',
         b'\xca\xfe\xba\xbe',b'\xbe\xba\xfe\xca',b'\xca\xfe\xba\xbf',b'\xbf\xba\xfe\xca',
         b'\x7fELF',b'MZ',b'!<arch>\n',b'BC\xc0\xde',b'\x93NUMPY',b'PK\x03\x04',b'RIFF',b'FORM')

def digest(data): return hashlib.sha256(data).hexdigest()
def file_sha(path):
    result=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1048576),b''): result.update(block)
    return result.hexdigest()
def read(path): return json.loads(Path(path).read_text())
def dump(path,value):
    with Path(path).open('x') as stream: stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def under(path,root): return path==root or root in path.parents
def signature(path):
    value=path.lstat();return [value.st_size,value.st_mtime_ns,value.st_mode]
def walk_error(error): raise error
def listing(root):
    result={}
    for folder,dirs,files in os.walk(root,followlinks=False,onerror=walk_error):
        for name in sorted(dirs[:]):
            path=Path(folder)/name;result[str(path.relative_to(root))]=signature(path)
            if path.is_symlink(): dirs.remove(name)
        for name in sorted(files):
            path=Path(folder)/name;result[str(path.relative_to(root))]=signature(path)
    return dict(sorted(result.items()))
def place(destination,relative,data,mode):
    target=destination/relative
    assert under(target.resolve(),destination) and not target.exists()
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb') as stream: stream.write(data)
    os.chmod(target,stat.S_IMODE(mode))
    assert file_sha(target)==digest(data)
    assert stat.S_IMODE(target.stat().st_mode)==stat.S_IMODE(mode)
    return target
def text_bytes(path):
    """Classify bytes only; scientific text is never parsed as numerical data."""
    plain_name=path.name[:-3] if path.suffix.lower()=='.gz' else path.name
    if path.suffix.lower() in BINARY or Path(plain_name).suffix.lower() in BINARY: return None
    data=path.read_bytes()
    if data.startswith(MAGIC): return None
    compressed=path.suffix.lower()=='.gz'
    logical=gzip.decompress(data) if compressed else data
    if b'\0' in logical or logical.startswith(MAGIC): return None
    try: text=logical.decode('utf-8')
    except UnicodeDecodeError: return None
    if any(ord(char)<32 and char not in '\t\n\r\f' for char in text): return None
    return data,logical,text,compressed

def main(go_path):
    if not __debug__: raise RuntimeError('Optimized Python is forbidden')
    selection=read(HERE/'SELECTION.json');go_path=Path(go_path).resolve();go=read(go_path)
    assert go['authorized'] is True
    assert selection['large_text_gzip_threshold_bytes']==THRESHOLD
    for key,path in [('collector_sha256',Path(__file__)),('selection_sha256',HERE/'SELECTION.json'),('contract_sha256',HERE/'README.md')]:
        assert go[key]==file_sha(path),key
    for key in ['all_V23_studies_and_audits_complete','all_V23_writers_stopped','final_Root_README_written',
                'portable_copy_authorized','retained_local_full_byte_hashing_authorized']:
        assert go[key] is True,key
    source=Path(selection['source_root']).resolve();canonical=Path(selection['canonical_root']).resolve()
    assert not Path(selection['destination']).is_symlink()
    destination=Path(selection['destination']).resolve()
    assert Path(go['destination']).resolve()==destination
    assert source.is_dir() and not source.is_symlink()
    assert not any(under(destination,root) for root in [source,canonical,HERE])
    assert not destination.exists() and not destination.is_symlink()
    assert go['final_Root_README_sha256']==file_sha(source/'README.md')
    controls=[Path(__file__),HERE/'SELECTION.json',HERE/'README.md',go_path]
    if (HERE/'SOURCE-PREPARATION.json').exists(): controls.append(HERE/'SOURCE-PREPARATION.json')
    guards={str(path):[file_sha(path),signature(path)] for path in controls}
    root_before=signature(source);before=listing(source)
    destination.mkdir(parents=True)
    portable=[];retained=[];directories=[];post_hashes={};post_targets={};aliases={};python_checks=[]
    used={'ARCHIVE-MANIFEST.json','RETAINED-LOCAL.json','COLLECTION-RECEIPT.json','COLLECTION-FAILURE.json','PYTHON-AST-CHECKS.json'}
    try:
        for number,(name,sig) in enumerate(before.items(),1):
            path=source/name;assert signature(path)==sig
            if path.is_symlink():
                link=os.readlink(path)
                row=dict(source=str(path),source_relative=name,kind='retained_local_symlink',link_target=link,
                         link_text_sha256=digest(os.fsencode(link)),mode=sig[2],copied=False)
                if path.is_file():
                    target=path.stat();expected=[target.st_size,target.st_mtime_ns,target.st_mode]
                    row.update(target_bytes=target.st_size,target_mode=target.st_mode,target_sha256=file_sha(path),resolved_alias=str(path.resolve()))
                    target=path.stat();assert [target.st_size,target.st_mtime_ns,target.st_mode]==expected
                    post_targets[name]=expected;post_hashes[name]=row['target_sha256']
                retained.append(row)
            elif path.is_dir(): directories.append(dict(source_relative=name,mode=sig[2]))
            elif stat.S_ISREG(sig[2]):
                classified=text_bytes(path)
                if classified is None:
                    value=file_sha(path);post_hashes[name]=value
                    retained.append(dict(source=str(path),source_relative=name,kind='retained_local_payload_or_nontext',
                        bytes=sig[0],sha256=value,mode=sig[2],resolved_alias=str(path.resolve()),copied=False))
                else:
                    data,logical,text,precompressed=classified;value=digest(data);post_hashes[name]=value
                    whitespace='\r' in text or '\t' in text or text.endswith('\n\n') or any(line.endswith((' ','\t')) for line in text.splitlines())
                    forced=path.suffix.lower() in {'.patch','.diff','.log'}
                    compressed=not precompressed and (len(data)>THRESHOLD or forced or whitespace)
                    stored=gzip.compress(data,compresslevel=9,mtime=0) if compressed else data
                    physical=name+'.gz' if compressed else name
                    if compressed and (physical in before or physical in used): physical=name+'.source-'+value+'.gz'
                    assert physical not in used and not physical.startswith('_collector/'),('Archive collision',physical)
                    used.add(physical);target=place(destination,physical,stored,sig[2])
                    recovered=gzip.decompress(target.read_bytes()) if compressed else target.read_bytes()
                    assert recovered==data
                    if precompressed: assert gzip.decompress(recovered)==logical
                    python_name=path.name[:-3] if precompressed else path.name
                    if python_name.endswith('.py'):
                        error=None
                        try: ast.parse(logical.decode('utf-8-sig'),filename=str(path))
                        except (SyntaxError,ValueError) as caught: error=repr(caught)
                        python_checks.append(dict(source_relative=name,logical_sha256=digest(logical),parse_pass=error is None,error=error))
                    encoding='precompressed-source-exact' if precompressed else 'deterministic-gzip' if compressed else 'source-bytes'
                    portable.append(dict(source=str(path),source_relative=name,resolved_alias=str(path.resolve()),source_bytes=len(data),
                        source_sha256=value,source_mode=sig[2],logical_bytes=len(logical),logical_sha256=digest(logical),
                        archived_relative=physical,archived_bytes=len(stored),archived_sha256=digest(stored),archived_mode=target.stat().st_mode,
                        encoding=encoding,whitespace_sensitive=whitespace,forced_suffix=forced,roundtrip_exact=True))
                    aliases[name]=dict(archived_relative=physical,encoding=encoding,source_sha256=value)
            else: raise RuntimeError('Unsupported special source entry '+str(path))
            assert signature(path)==sig,('Source changed while collecting',name)
            if number%100==0: print(json.dumps(dict(enumerated=number,portable=len(portable),retained=len(retained))),flush=True)
        assert listing(source)==before,'Source inventory changed; partial archive retained'
        for name,value in post_hashes.items(): assert file_sha(source/name)==value,('Post-source hash',name)
        for name,expected in post_targets.items():
            value=(source/name).stat();assert [value.st_size,value.st_mtime_ns,value.st_mode]==expected
        assert listing(source)==before and signature(source)==root_before,'Source changed during final hashing'
        for path in controls:
            relative='_collector/ROOT-GO.json' if path==go_path else '_collector/'+path.name
            place(destination,relative,path.read_bytes(),path.stat().st_mode)
        for path,expected in guards.items(): assert [file_sha(path),signature(Path(path))]==expected,('Collector control changed',path)
        dump(destination/'PYTHON-AST-CHECKS.json',dict(files=python_checks,all_parse_pass=all(row['parse_pass'] for row in python_checks)))
        dump(destination/'ARCHIVE-MANIFEST.json',dict(source_root=str(source),scope='ENTIRE_V23_WITHOUT_SUCCESS_FILTER',
            collector_sha256=file_sha(__file__),selection_sha256=file_sha(HERE/'SELECTION.json'),Root_GO_sha256=file_sha(go_path),
            final_Root_README_sha256=go['final_Root_README_sha256'],compression_threshold_bytes=THRESHOLD,portable=portable,
            path_aliases=aliases,source_directories=directories,source_root_mode=root_before[2],complete_source_listing=before,
            all_portable_logical_physical_hashes_modes_and_roundtrips_verified=True,all_source_posthashes_and_modes_verified=True))
        dump(destination/'RETAINED-LOCAL.json',dict(source_root=str(source),files=retained,full_file_hashes_not_PCM_or_array_decodes=True,
            no_retained_payload_copied=True,symlink_directories_not_followed=True))
        assert all(row['parse_pass'] for row in python_checks),'Python AST failure retained; no silent source filtering'
        dump(destination/'COLLECTION-RECEIPT.json',dict(all_pass=True,portable_files=len(portable),retained_local_entries=len(retained),
            manifest_sha256=file_sha(destination/'ARCHIVE-MANIFEST.json'),retained_inventory_sha256=file_sha(destination/'RETAINED-LOCAL.json'),
            python_AST_checks_sha256=file_sha(destination/'PYTHON-AST-CHECKS.json'),no_Git_canonical_build_DSP_reference_or_device_action=True))
    except BaseException as error:
        failure=destination/'COLLECTION-FAILURE.json'
        if not failure.exists(): dump(failure,dict(error=repr(error),completed_portable=portable,completed_retained=retained,
            python_AST_checks=python_checks,partial_archive_preserved=True,no_automatic_retry=True))
        raise

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--go',required=True)
    main(parser.parse_args().go)
