#!/usr/bin/env python3
"""Additive lossless deterministic V10 JSON archives; no original mutations."""
import codecs
import gzip
import hashlib
import json
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
V10 = OUT.parent
REPO = OUT.parents[2]
CHUNK = 1 << 20
THRESHOLD = 2 * (1 << 20)


def digest(path):
    hasher = hashlib.sha256()
    size = 0
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(CHUNK), b''):
            hasher.update(block)
            size += len(block)
    return size, hasher.hexdigest()


def source_paths():
    prior = json.loads((V10 / 'checkpoint-text-archives/MANIFEST.json').read_text())
    covered = {row['original_repo_relative_path'] for row in prior['archives']}
    return sorted(path for path in V10.rglob('*.json')
                  if path.is_file() and path.stat().st_size > THRESHOLD
                  and path.relative_to(V10).parts[0] not in {'checkpoint-text-archives', 'checkpoint-text-archives-supplement'}
                  and str(path.relative_to(REPO)) not in covered)


def archive_path(row):
    path = (OUT / row['archive_relative_to_archive_root']).resolve()
    path.relative_to(OUT.resolve())
    return path


def verify_row(row, compare_original=False):
    path = archive_path(row)
    assert digest(path) == (row['archive_bytes'], row['archive_sha256']), str(path)
    with path.open('rb') as stream:
        header = stream.read(10)
    assert header[:4] == bytes([31, 139, 8, 0]), str(path)
    assert header[4:8] == bytes(4), str(path)
    assert header[8] == 2, str(path)  # XFL=maximum compression.
    hasher = hashlib.sha256()
    total = 0
    original = (REPO / row['original_repo_relative_path']).open('rb') if compare_original else None
    try:
        with gzip.open(path, 'rb') as stream:
            for block in iter(lambda: stream.read(CHUNK), b''):
                hasher.update(block)
                total += len(block)
                if original:
                    assert original.read(len(block)) == block, row['original_repo_relative_path']
        if original:
            assert original.read(1) == b'', row['original_repo_relative_path']
    finally:
        if original:
            original.close()
    assert total == row['original_bytes'] and hasher.hexdigest() == row['original_sha256']
    return total


def build():
    assert not (OUT / 'MANIFEST.json').exists()
    prior_manifest = V10 / 'checkpoint-text-archives/MANIFEST.json'
    prior_sha = digest(prior_manifest)[1]
    sources = source_paths()
    rows = []
    for source in sources:
        before = source.stat()
        relative = source.relative_to(V10)
        destination = OUT / Path(str(relative) + '.gz')
        destination.parent.mkdir(parents=True, exist_ok=True)
        hasher = hashlib.sha256()
        decoder = codecs.getincrementaldecoder('utf-8')()
        total = 0
        with source.open('rb') as original, destination.open('xb') as archive:
            first = original.read(CHUNK)
            assert first.lstrip()[:1] in (b'{', b'['), str(source)
            with gzip.GzipFile(filename='', mode='wb', compresslevel=9, fileobj=archive, mtime=0) as compressed:
                block = first
                while block:
                    decoder.decode(block)
                    hasher.update(block)
                    total += len(block)
                    compressed.write(block)
                    block = original.read(CHUNK)
                decoder.decode(b'', final=True)
        after = source.stat()
        assert (before.st_size, before.st_mtime_ns, before.st_ino) == (after.st_size, after.st_mtime_ns, after.st_ino), str(source)
        compressed_size, compressed_hash = digest(destination)
        row = {'original_repo_relative_path': str(source.relative_to(REPO)),
               'original_relative_to_V10': str(relative),
               'original_bytes': total, 'original_sha256': hasher.hexdigest(),
               'archive_relative_to_archive_root': str(destination.relative_to(OUT)),
               'archive_repo_relative_path': str(destination.relative_to(REPO)),
               'archive_bytes': compressed_size, 'archive_sha256': compressed_hash,
               'verified_decompressed_byte_identity': True,
               'exact_JSON_semantic_equality': 'Implied by verified every-byte identity; original JSON text unchanged.'}
        verify_row(row, compare_original=True)
        rows.append(row)
        print(json.dumps({key: row[key] for key in ['original_relative_to_V10', 'original_bytes', 'archive_bytes', 'archive_sha256']}), flush=True)
    assert source_paths() == sources, 'Eligible input set changed during archiving; inspect new immutable inputs before completing manifest.'
    assert digest(prior_manifest)[1] == prior_sha, 'Original archive manifest changed'
    manifest = {'supplements_archive_manifest': {'repo_relative_path': str(prior_manifest.relative_to(REPO)), 'sha256': prior_sha},
                'scope': 'Complete lossless textual JSON only; no omitted evidence records.',
                'threshold_bytes_exclusive': THRESHOLD,
                'source_directories_relative_to_V10': ['all V10, excluding JSON originals already covered by the first archive'],
                'gzip': {'filename': '', 'mtime': 0, 'compresslevel': 9},
                'archives': rows, 'archive_count': len(rows),
                'original_bytes_total': sum(row['original_bytes'] for row in rows),
                'archive_bytes_total': sum(row['archive_bytes'] for row in rows),
                'verification': 'Each gzip decompressed and compared every byte to the local original; uncompressed count and SHA-256 match. Exact byte equality implies exact JSON semantics.',
                'originals': 'Retained local, read-only throughout this operation; original manifests unchanged.',
                'source_files': {str(path.relative_to(OUT)): digest(path)[1] for path in [Path(__file__), OUT / 'README.md']}}
    with (OUT / 'MANIFEST.json').open('x') as stream:
        stream.write(json.dumps(manifest, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'archives': len(rows), 'original_bytes': manifest['original_bytes_total'],
                      'archive_bytes': manifest['archive_bytes_total'], 'manifest_sha256': digest(OUT / 'MANIFEST.json')[1]}, indent=2))


def verify(compare=False):
    manifest = json.loads((OUT / 'MANIFEST.json').read_text())
    for name, expected in manifest['source_files'].items():
        assert digest(OUT / name)[1] == expected, name
    for row in manifest['archives']:
        verify_row(row, compare_original=compare)
    print(json.dumps({'verified_archives': len(manifest['archives']),
                      'compared_every_original_byte': compare,
                      'manifest_sha256': digest(OUT / 'MANIFEST.json')[1]}, indent=2))


def restore(root):
    verify()
    root = Path(root).resolve()
    manifest = json.loads((OUT / 'MANIFEST.json').read_text())
    restored = []
    for row in manifest['archives']:
        destination = (root / row['original_repo_relative_path']).resolve()
        destination.relative_to(root)
        if destination.exists():
            assert digest(destination) == (row['original_bytes'], row['original_sha256']), str(destination)
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        with gzip.open(archive_path(row), 'rb') as source, destination.open('xb') as output:
            for block in iter(lambda: source.read(CHUNK), b''):
                output.write(block)
        assert digest(destination) == (row['original_bytes'], row['original_sha256']), str(destination)
        restored.append(str(destination))
    print(json.dumps({'restored_paths': restored, 'existing_matching_paths_retained': len(manifest['archives']) - len(restored)}, indent=2))


if __name__ == '__main__':
    if sys.argv[1:] == ['build']:
        build()
    elif sys.argv[1:] == ['verify']:
        verify()
    elif sys.argv[1:] == ['compare']:
        verify(compare=True)
    elif len(sys.argv) == 3 and sys.argv[1] == 'restore':
        restore(sys.argv[2])
    else:
        raise SystemExit('Usage: archive.py build|verify|compare|restore REPO_ROOT')
