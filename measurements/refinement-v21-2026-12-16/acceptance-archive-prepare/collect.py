#!/usr/bin/env python3
"""Explicit Root-gated metadata archive; never decodes audio or invokes Git."""
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import os

HERE = Path(__file__).resolve().parent
V21 = HERE.parent
TEXT_SUFFIXES = {'.json', '.md', '.py', '.cpp', '.cc', '.c', '.h', '.hpp', '.mm',
                 '.m', '.patch', '.diff', '.txt', '.log', '.yaml', '.yml', '.xml',
                 '.cmake', '.toml', '.sh'}
TEXT_NAMES = {'LICENSE', 'CMakeLists.txt', '.gitignore'}
BUILD_PARTS = {'build', 'build-mac', 'CMakeFiles', '_deps', '__pycache__', '.git', 'cache'}
COMPRESS_AT = 262144
FORCE_GZIP_SUFFIXES = {'.patch', '.diff', '.log'}


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def dump(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def category(relative):
    if 'project' in relative.parts and 'measurements' in relative.parts:
        return 'retained_local_inherited_snapshot_evidence'
    if relative.suffix.lower() in {'.csv', '.tsv', '.npy', '.npz', '.wav', '.aif', '.aiff',
                                   '.dylib', '.so', '.dll', '.o', '.obj', '.a', '.zip'}:
        return 'retained_local_data_or_binary'
    if relative.name.endswith(('.csv.gz', '.tsv.gz', '.npy.gz')):
        return 'retained_local_data_or_binary'
    if any(part in BUILD_PARTS for part in relative.parts):
        if relative.name == 'CMakeCache.txt' or relative.name in {'flags.make', 'link.txt'}:
            return 'portable_metadata'
        if relative.suffix.lower() == '.log':
            return 'portable_metadata'
        return 'retained_local_build_dependency'
    if relative.name in TEXT_NAMES or relative.suffix.lower() in TEXT_SUFFIXES:
        return 'portable_metadata'
    if relative.suffix.lower() == '.gz' and Path(relative.stem).suffix.lower() in TEXT_SUFFIXES:
        return 'portable_precompressed_metadata'
    return 'retained_local_other'


def walk_roots(roots):
    for name in roots:
        origin = V21 / name
        assert origin.is_dir() and not origin.is_symlink(), name
        for folder, directories, files in os.walk(origin, followlinks=False):
            for child in sorted(directories[:]):
                path = Path(folder) / child
                if path.is_symlink():
                    directories.remove(child)
                    yield path
            for child in sorted(files):
                yield Path(folder) / child


def stable_signature(path):
    st = path.lstat()
    return st.st_size, st.st_mtime_ns, st.st_mode


def whitespace_storage_reason(text):
    lines = text.splitlines()
    trailing = any(line.endswith((' ', '\t')) for line in lines)
    blank_eof = bool(lines and lines[-1] == '')
    return trailing, blank_eof


def main(selection_path, go_path, destination):
    selection_path, go_path = Path(selection_path).resolve(), Path(go_path).resolve()
    destination = Path(destination).resolve()
    catalog = read(HERE / 'ROOTS.json')
    selection, go = read(selection_path), read(go_path)
    assert go['collector_sha256'] == sha_file(__file__)
    assert go['roots_sha256'] == sha_file(HERE / 'ROOTS.json')
    assert go['selection_sha256'] == sha_file(selection_path)
    assert Path(go['destination']).resolve() == destination
    assert go['all_selected_writers_stable'] is True
    assert go['portable_metadata_only_copy_authorized'] is True
    assert go['retained_local_artifact_hashing_authorized'] is True
    roots = selection['roots']
    assert len(roots) == len(set(roots))
    allowed = set(catalog['completed']) | set(catalog['pending'])
    assert set(roots) <= allowed
    assert set(roots) & set(catalog['pending']) <= set(selection['pending_now_completed'])
    assert set(selection['pending_now_completed']) <= set(catalog['pending'])
    assert not destination.exists() and V21 not in destination.parents and destination != V21
    destination.mkdir(parents=True)
    portable, retained, totals = [], [], {}
    try:
        for path in walk_roots(roots):
            relative = path.relative_to(V21)
            before = stable_signature(path)
            if path.is_symlink():
                target = os.readlink(path)
                retained.append(dict(path=str(path), relative=str(relative), kind='local_symlink',
                                     target=target, target_text_sha256=sha_bytes(os.fsencode(target))))
                assert stable_signature(path) == before
                continue
            kind = category(relative)
            size = path.stat().st_size
            count = totals.setdefault(relative.parts[0], dict(portable_files=0, portable_raw_bytes=0,
                                                              retained_files=0, retained_bytes=0))
            if kind.startswith('portable_'):
                data = path.read_bytes()
                digest = sha_bytes(data)
                if kind == 'portable_precompressed_metadata':
                    logical = gzip.decompress(data)
                else:
                    logical = data
                logical_text = logical.decode('utf-8')
                trailing, blank_eof = whitespace_storage_reason(logical_text)
                carriage_return = '\r' in logical_text
                if Path(relative.name.removesuffix('.gz')).suffix.lower() == '.json':
                    json.loads(logical)
                stored = data
                stored_relative = relative
                encoding = 'source-bytes'
                force_suffix = relative.suffix.lower() in FORCE_GZIP_SUFFIXES
                if kind == 'portable_metadata' and (len(data) >= COMPRESS_AT or force_suffix or trailing or blank_eof or carriage_return):
                    stored = gzip.compress(data, compresslevel=9, mtime=0)
                    stored_relative = Path(str(relative) + '.gz')
                    assert gzip.decompress(stored) == data
                    encoding = 'deterministic-gzip'
                target = destination / stored_relative
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open('xb') as stream:
                    stream.write(stored)
                assert sha_file(target) == sha_bytes(stored)
                portable.append(dict(source=str(path), source_relative=str(relative),
                                     source_bytes=size, source_sha256=digest,
                                     logical_source_bytes=len(logical), logical_source_sha256=sha_bytes(logical),
                                     archived_relative=str(stored_relative), archived_bytes=len(stored),
                                     archived_sha256=sha_bytes(stored), encoding=encoding,
                                     forced_gzip_for_suffix=force_suffix,
                                     source_has_trailing_space_or_tab=trailing,
                                     source_has_carriage_return=carriage_return,
                                     source_has_blank_line_at_EOF=blank_eof))
                count['portable_files'] += 1
                count['portable_raw_bytes'] += size
            else:
                retained.append(dict(path=str(path), relative=str(relative), kind=kind,
                                     bytes=size, sha256=sha_file(path), copied=False))
                count['retained_files'] += 1
                count['retained_bytes'] += size
            assert stable_signature(path) == before, ('Source changed during collection', str(path))
        dump(destination / 'ARCHIVE-MANIFEST.json', dict(source_root=str(V21), selected_roots=roots,
             selection_sha256=sha_file(selection_path), Root_GO_sha256=sha_file(go_path),
             collector_sha256=sha_file(__file__), compression_threshold_bytes=COMPRESS_AT,
             portable=portable, totals=totals,
             excluded_data_arrays_binaries_build_objects_not_copied=True))
        dump(destination / 'RETAINED-LOCAL.json', dict(source_root=str(V21), files=retained,
             hashes_are_full_file_byte_hashes_not_PCM_decodes=True, no_retained_artifact_copied=True))
        dump(destination / 'COLLECTION-RECEIPT.json', dict(all_pass=True,
             manifest_sha256=sha_file(destination / 'ARCHIVE-MANIFEST.json'),
             retained_inventory_sha256=sha_file(destination / 'RETAINED-LOCAL.json'),
             portable_files=len(portable), retained_local_entries=len(retained),
             selected_pending_now_completed=selection['pending_now_completed'],
             no_Git_build_DSP_plugin_reference_or_device_operation=True))
    except BaseException as error:
        failure = destination / 'COLLECTION-FAILURE.json'
        if not failure.exists():
            dump(failure, dict(error=repr(error), completed_portable_entries=portable,
                               completed_retained_entries=retained, partial_archive_preserved=True))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--selection', required=True)
    parser.add_argument('--go', required=True)
    parser.add_argument('--destination', required=True)
    args = parser.parse_args()
    main(args.selection, args.go, args.destination)
