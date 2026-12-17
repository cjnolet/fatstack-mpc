#!/usr/bin/env python3
"""Read every Git index blob; compare V20 archive, exact source and documentation pins."""
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import subprocess

V20 = 'measurements/refinement-v20-2026-12-16/'
SOURCES = {
    'plugins/Fatstack/src/Fatstack.cpp': '677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6',
    'mpc-skin/plugins/Fatstack/src/FatstackCore.h': 'b8d758ef954c40d65d143b772231b857eab9a59d6d78f8ef2abc92af553c0f88',
    'mpc-skin/CORE-SYNC.json': '5a4158df576e4b15e02f187dbb9af7857eb84074388428172e4589fcac268e08',
    'mpc-skin/tests/core_parity.cpp': '99da402ad251749938e8612ed009711125c6e80341a9a21e50cceb56d34cbc3a',
}
DOCUMENTATION = {'README.md', V20 + 'README.md', 'mpc-skin/README.md', 'mpc-skin/CORE-SHARING.md'}
CHECKER = 'tools/audit_measurement_index_v20.py'
MAX_BLOB = 5 * 1024 * 1024
MAGIC = (b'RIFF', b'RIFX', b'RF64', b'\x93NUMPY', b'PK\x03\x04', b'\x7fELF', b'MZ',
         b'!<arch>\n', b'\xfe\xed\xfa\xce', b'\xce\xfa\xed\xfe', b'\xfe\xed\xfa\xcf',
         b'\xcf\xfa\xed\xfe', b'\xca\xfe\xba\xbe', b'\xbe\xba\xfe\xca')
TEXT = {'.json', '.md', '.py', '.cpp', '.cc', '.c', '.h', '.hpp', '.mm', '.m', '.patch',
        '.diff', '.txt', '.log', '.yaml', '.yml', '.xml', '.cmake', '.toml', '.sh'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def git(repo, *args):
    return subprocess.check_output(['/usr/bin/git', '-C', str(repo), *args])


def index_entries(repo):
    result = {}
    for item in git(repo, 'ls-files', '--stage', '-z').split(b'\0'):
        if not item:
            continue
        info, name = item.split(b'\t', 1)
        mode, oid, stage = info.decode().split()
        assert stage == '0', 'Unmerged index entry'
        name = name.decode('utf-8')
        assert name not in result
        result[name] = (mode, oid)
    return result


def head_entries(repo):
    result = {}
    for item in git(repo, 'ls-tree', '-rz', '--full-tree', 'HEAD').split(b'\0'):
        if not item:
            continue
        info, name = item.split(b'\t', 1)
        mode, kind, oid = info.decode().split()
        assert kind == 'blob', 'Unexpected tracked non-blob'
        result[name.decode('utf-8')] = (mode, oid)
    return result


def checked_text(data, logical_name):
    assert not any(data.startswith(prefix) for prefix in MAGIC), logical_name
    assert b'\0' not in data, logical_name
    path = Path(logical_name)
    assert path.suffix.lower() in TEXT or path.name in {'LICENSE', 'CMakeLists.txt', '.gitignore', 'flags.make'}, logical_name
    text = data.decode('utf-8')
    if path.suffix.lower() == '.json':
        json.loads(text)
    return text


def main(repo, archive, go_path, output):
    repo, archive = Path(repo).resolve(), Path(archive).resolve()
    output, go_path = Path(output).resolve(), Path(go_path).resolve()
    assert repo not in output.parents and output != repo and not output.exists()
    go = read(go_path)
    assert go['audit_source_sha256'] == digest(Path(__file__).read_bytes())
    assert go['read_only_index_audit_authorized'] is True
    assert go['expected_source_sha256'] == SOURCES
    assert set(go['documentation_sha256']) == DOCUMENTATION
    assert git(repo, 'rev-parse', 'HEAD').decode().strip() == go['base_HEAD']
    manifest_path, retained_path, collection_path = [archive / name for name in
        ['ARCHIVE-MANIFEST.json', 'RETAINED-LOCAL.json', 'COLLECTION-RECEIPT.json']]
    metadata = {str(p.relative_to(archive)): digest(p.read_bytes())
                for p in [manifest_path, retained_path, collection_path]}
    assert metadata == go['archive_metadata_sha256']
    manifest, collection = read(manifest_path), read(collection_path)
    assert collection['all_pass'] is True
    assert collection['manifest_sha256'] == metadata['ARCHIVE-MANIFEST.json']
    assert collection['retained_inventory_sha256'] == metadata['RETAINED-LOCAL.json']
    expected = {**SOURCES, **go['documentation_sha256']}
    archive_rows = {}
    for row in manifest['portable']:
        relative = Path(row['archived_relative'])
        assert not relative.is_absolute() and '..' not in relative.parts
        name = V20 + relative.as_posix()
        assert name not in expected and name not in archive_rows
        expected[name] = row['archived_sha256']
        archive_rows[name] = row
    for name, sha in metadata.items():
        assert V20 + name not in expected
        expected[V20 + name] = sha
    if go['install_checker']:
        assert go['checker_sha256'] == digest(Path(__file__).read_bytes())
        expected[CHECKER] = go['checker_sha256']
    before, head = index_entries(repo), head_entries(repo)
    assert not set(head) - set(before), 'Unexpected staged deletion'
    changed = {name for name, item in before.items() if head.get(name) != item}
    assert changed <= set(expected), ('Unexpected staged paths', sorted(changed - set(expected)))
    assert set(expected) <= set(before), ('Expected checkpoint paths missing from index', sorted(set(expected) - set(before)))
    for name in changed:
        assert not any(name.startswith('measurements/refinement-v' + version + '-') for version in ['17', '18', '19'])
    for name in before:
        assert before[name][0] in {'100644', '100755'}, ('Unexpected index mode', name)
        if name in head:
            assert before[name][0] == head[name][0], ('Mode changed', name)
        elif name == CHECKER:
            assert before[name][0] == go.get('new_checker_mode', '100644')
        else:
            assert before[name][0] == '100644', ('New metadata mode changed', name)
    batch = subprocess.Popen(['/usr/bin/git', '-C', str(repo), 'cat-file', '--batch'],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    rows = []
    try:
        for name in sorted(before):
            mode, oid = before[name]
            batch.stdin.write((oid + '\n').encode())
            batch.stdin.flush()
            header = batch.stdout.readline().decode().strip().split()
            assert len(header) == 3 and header[0] == oid and header[1] == 'blob'
            size = int(header[2])
            if name in expected:
                assert size <= MAX_BLOB, ('Oversized staged blob above5MiB', name, size)
            hasher, chunks, remaining = hashlib.sha256(), [], size
            while remaining:
                data = batch.stdout.read(min(1 << 20, remaining))
                assert data
                remaining -= len(data)
                hasher.update(data)
                if name in expected:
                    chunks.append(data)
            assert batch.stdout.read(1) == b'\n'
            sha = hasher.hexdigest()
            if name in expected:
                assert sha == expected[name], ('Staged blob hash mismatch', name)
                data = b''.join(chunks)
                if name in archive_rows:
                    item = archive_rows[name]
                    assert size == item['archived_bytes']
                    assert item['encoding'] in {'source-bytes', 'deterministic-gzip'}
                    logical = gzip.decompress(data) if name.endswith('.gz') else data
                    assert digest(logical) == item['logical_source_sha256']
                    assert len(logical) == item['logical_source_bytes']
                    logical_name = name.removesuffix('.gz')
                    text = checked_text(logical, logical_name)
                    lines = text.splitlines()
                    force = Path(logical_name).suffix.lower() in {'.patch', '.diff', '.log'}
                    force = force or any(line.endswith((' ', '\t')) for line in lines)
                    force = force or '\r' in text
                    force = force or bool(lines and lines[-1] == '')
                    force = force or len(logical) >= manifest['compression_threshold_bytes']
                    assert not force or name.endswith('.gz'), ('Required storage gzip absent', name)
                    if item['encoding'] == 'deterministic-gzip':
                        assert data == gzip.compress(logical, compresslevel=9, mtime=0)
                        assert digest(logical) == item['source_sha256']
                        assert len(logical) == item['source_bytes']
                    else:
                        assert sha == item['source_sha256'] and size == item['source_bytes']
                else:
                    checked_text(data, name)
            rows.append(dict(path=name, mode=mode, git_blob_oid=oid, bytes=size,
                             sha256=sha, changed=name in changed))
        batch.stdin.close()
        assert batch.wait() == 0
    finally:
        if batch.poll() is None:
            batch.kill()
            batch.wait()
    assert index_entries(repo) == before, 'Index changed during audit'
    assert head_entries(repo) == head, 'HEAD changed during audit'
    whitespace = subprocess.run(['/usr/bin/git', '-C', str(repo), 'diff', '--cached', '--check'],
                                capture_output=True)
    assert whitespace.returncode == 0, whitespace.stdout.decode(errors='replace') + whitespace.stderr.decode(errors='replace')
    assert index_entries(repo) == before, 'Index changed during whitespace check'
    assert git(repo, 'rev-parse', 'HEAD').decode().strip() == go['base_HEAD']
    report = dict(status='PASS_ALL_INDEX_BLOBS_AND_EXACT_CHECKPOINT_ALLOWLIST',
                  base_HEAD=go['base_HEAD'], Root_GO_sha256=digest(go_path.read_bytes()),
                  audit_source_sha256=digest(Path(__file__).read_bytes()),
                  all_index_blobs_read=True, no_sampled_blobs=True, index_entries=len(rows),
                  changed_paths=sorted(changed), exact_four_source_sha256=SOURCES,
                  archive_metadata_sha256=metadata, documentation_sha256=go['documentation_sha256'],
                  all_old_V17_V18_V19_entries_unchanged=True,
                  all_gzip_logical_hash_UTF8_named_format_checks_pass=True,
                  no_binary_PCM_assets_unexpected_modes_or_oversized_new_blobs=True,
                  git_cached_diff_check_pass=True, rows=rows,
                  audit_output_outside_repo_not_staged_by_this_script=True,
                  no_Git_mutation_copy_build_plugin_audio_or_device_operation=True)
    with output.open('x') as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo', required=True)
    parser.add_argument('--archive', required=True)
    parser.add_argument('--go', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    main(args.repo, args.archive, args.go, args.output)
