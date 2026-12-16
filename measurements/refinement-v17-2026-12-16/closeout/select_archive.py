#!/usr/bin/env python3
"""Finalize V17 source/text selection and additive lossless large-text storage only."""
from collections import Counter
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import platform
import sys
import zlib
import common as c


class HashSink:
    def __init__(self):
        self.hash = hashlib.sha256(); self.bytes = 0

    def write(self, value):
        self.hash.update(value); self.bytes += len(value)
        return len(value)

    def flush(self):
        pass

    def tell(self):
        return self.bytes


def encode(source, destination):
    with source.open('rb') as original:
        with gzip.GzipFile(filename='', mode='wb', compresslevel=9, fileobj=destination, mtime=0) as compressed:
            for block in iter(lambda: original.read(c.CHUNK), b''):
                compressed.write(block)


def verify_archive(row, compare_original=True):
    archive = c.SOURCE / c.safe_relative(row['archive_repo_relative_path'])
    assert c.digest(archive) == (row['archive_bytes'], row['archive_sha256'])
    header = archive.open('rb').read(10)
    assert header == bytes([31, 139, 8, 0, 0, 0, 0, 0, 2, 255]), ('Noncanonical gzip header', archive, header)
    original = c.SOURCE / c.safe_relative(row['original_repo_relative_path'])
    hasher, total = hashlib.sha256(), 0
    source = original.open('rb') if compare_original else None
    try:
        with gzip.open(archive, 'rb') as stream:
            for block in iter(lambda: stream.read(c.CHUNK), b''):
                hasher.update(block); total += len(block)
                if source is not None:
                    assert source.read(len(block)) == block, original
        if source is not None:
            assert source.read(1) == b'', original
    finally:
        if source is not None:
            source.close()
    assert (total, hasher.hexdigest()) == (row['original_bytes'], row['original_sha256'])
    return {'archive': row['archive_repo_relative_path'], 'original': row['original_repo_relative_path'],
            'decompressed_bytes': total, 'decompressed_sha256': hasher.hexdigest(),
            'compared_every_original_byte': compare_original}


def archive(source, record):
    relative = source.relative_to(c.V17)
    destination = c.OUT / 'archives' / Path(str(relative) + '.gz')
    destination.parent.mkdir(parents=True, exist_ok=True)
    before = source.stat()
    reused = destination.exists()
    if not reused:
        with destination.open('xb') as stream:
            encode(source, stream)
    size, digest = c.digest(destination)
    row = {'original_absolute_path': str(source),
        'original_repo_relative_path': c.reporel(source), 'original_relative_to_V17': str(relative),
        'original_bytes': record['bytes'], 'original_sha256': record['sha256'],
        'archive_absolute_path': str(destination), 'archive_repo_relative_path': c.reporel(destination),
        'archive_relative_to_closeout': str(destination.relative_to(c.OUT)),
        'archive_bytes': size, 'archive_sha256': digest,
        'path_aliases': [str(source), c.reporel(source), str(relative)],
        'original_retained': True, 'reused_existing_identical_archive': reused}
    proof = verify_archive(row, compare_original=True)
    sink = HashSink(); encode(source, sink)
    assert (sink.bytes, sink.hash.hexdigest()) == (size, digest), 'Independent same-environment gzip encoding differs'
    after = source.stat()
    assert (before.st_size, before.st_mtime_ns, before.st_ino) == (after.st_size, after.st_mtime_ns, after.st_ino)
    assert c.digest(source) == (record['bytes'], record['sha256'])
    row.update({'roundtrip_proof': proof, 'second_encoding_same_bytes_and_sha256': True})
    return row


def add_record(rows, path, kind):
    size, digest = c.digest(path)
    rows[c.reporel(path)] = {'source': str(path), 'bytes': size, 'sha256': digest,
        'source_mode': path.stat().st_mode & 0o7777,
        'git_mode': '100755' if path.stat().st_mode & 0o111 else '100644', 'kind': kind}


def finalize(ready_path, ready_sha):
    assert not (c.OUT / 'TRANSFER-MANIFEST.json').exists(), 'Final selection is append-only; do not overwrite'
    ready = c.readiness(ready_path, ready_sha)
    partial = ready['preserved_partial_archive_manifest']
    partial_path = c.SOURCE / c.safe_relative(partial['repo_relative_path'])
    prior_archive_manifest = c.read(partial_path)
    for row in prior_archive_manifest['archives']:
        verify_archive(row, compare_original=True)
    runtime = c.runtime_audit()
    original, excluded = c.source_inventory()
    assert c.reporel(c.V17 / 'README.md') in original
    assert all(record['bytes'] <= c.THRESHOLD for relative, record in original.items()
               if Path(relative).is_relative_to(c.PREFIX / 'closeout')), 'Keep closeout control documents below2MiB'
    rows, archives = dict(original), []
    precompressed = {relative: row['precompressed_scientific_csv']
        for relative, row in original.items() if row['kind'] == 'precompressed_scientific_csv'}
    assert {str(Path(relative).relative_to(c.PREFIX)) for relative in precompressed} == c.EXPECTED_SCIENTIFIC_CSV, ('Expected exactly all18 V17 preflight cell tables', sorted(precompressed))
    # Full descriptor remains once in the original snapshot and in the named
    # compressed-content map; selected blob rows need only exact bytes/hash.
    for relative in precompressed:
        rows[relative] = {key: value for key, value in original[relative].items()
            if key != 'precompressed_scientific_csv'}
    for relative, record in sorted(original.items()):
        source = Path(record['source'])
        if (record['kind'] in {'source_or_text', 'other_utf8_text'} and record['bytes'] > c.THRESHOLD
                and not c.directly_usable_source_or_license(source)):
            row = archive(source, record); archives.append(row)
            del rows[relative]
            add_record(rows, c.SOURCE / row['archive_repo_relative_path'], 'verified_lossless_text_gzip')
    archive_manifest = {'scope': 'Additive deterministic gzip storage; every original byte is retained locally and recoverable.',
        'threshold_bytes_exclusive': c.THRESHOLD, 'gzip': {'filename': '', 'mtime': 0, 'compresslevel': 9, 'OS_header_byte': 255},
        'environment': {'python': sys.version, 'zlib_build': zlib.ZLIB_VERSION, 'zlib_runtime': zlib.ZLIB_RUNTIME_VERSION,
                        'platform': platform.platform()},
        'archives': archives, 'original_bytes_total': sum(r['original_bytes'] for r in archives),
        'archive_bytes_total': sum(r['archive_bytes'] for r in archives),
        'precompressed_scientific_csv': precompressed,
        'precompressed_source_policy': 'Exact original gzip bytes and metadata retained; streaming-validated decompressed UTF8/CSV SHA/bytes. Deterministic encoding applies only to newly generated archives.',
        'preserved_previous_partial_archive_manifest': partial,
        'direct_source_executable_license_files_remain_uncompressed_at_original_paths': True,
        'no_original_modified_or_removed': True, 'no_records_filtered_or_semantically_reencoded': True}
    archive_manifest_path = c.OUT / c.ARCHIVE_MANIFEST_NAME
    c.create(archive_manifest_path, archive_manifest)
    add_record(rows, archive_manifest_path, 'archive_alias_manifest')
    add_record(rows, partial_path, 'preserved_partial_archive_alias_manifest')
    formatting = {}
    for relative, row in sorted(rows.items()):
        path = Path(row['source'])
        if path.suffix == '.gz':
            continue
        issue = c.formatting_record(path)
        if issue:
            assert not Path(relative).is_relative_to(c.PREFIX / 'closeout') and relative != str(c.PREFIX / 'README.md'), (
                'New closeout/root overview formatting should be clean; preserve study files unchanged', relative)
            formatting[relative] = issue
    formatting_storage = c.create_formatting_report(c.OUT / 'FORMAT-EXCEPTIONS.json', {'scope': 'Exact named source/evidence bytes with whitespace diagnostics; no blanket exemption.',
        'files': formatting, 'all_original_study_bytes_preserved': True,
        'global_Git_configuration_unchanged': True,
        'live_documentation_rule': 'Root-owned live documentation must pass whitespace check without research exceptions.'})
    add_record(rows, c.OUT / 'FORMAT-EXCEPTIONS.json', 'named_formatting_preservation')
    add_record(rows, c.SOURCE / formatting_storage['archive_repo_relative_path'], 'full_exact_named_formatting_JSON_gzip')
    after, after_excluded = c.source_inventory()
    assert original == after and excluded == after_excluded, 'Study source/text set changed during finalization'
    metadata = [str(c.PREFIX / 'closeout' / name) for name in
                ('TRANSFER-MANIFEST.json', 'TRANSFER-PATHS.txt', 'FINALIZATION-VERIFICATION.json')]
    paths = sorted(set(rows) | set(metadata))
    with (c.OUT / 'TRANSFER-PATHS.txt').open('x') as stream:
        stream.write(''.join(relative + '\n' for relative in paths))
    manifest = {'status': 'COMPLETED_V17_SELECTIVE_TRANSFER_READY_FOR_ROOT_COPY',
        'source_repository': str(c.SOURCE), 'target_repository': str(c.TARGET), 'scope': str(c.PREFIX),
        'base_commit': c.BASE, 'root_ready_path': str(Path(ready_path).resolve()), 'root_ready_sha256': ready_sha,
        'selected_files': rows, 'selected_file_count_without_self_metadata': len(rows),
        'selected_bytes_without_self_metadata': sum(r['bytes'] for r in rows.values()),
        'selected_kind_counts': dict(Counter(row['kind'] for row in rows.values())),
        'metadata_paths_self_excluded_from_selected_hashes': metadata,
        'transfer_pathlist_sha256': c.sha(c.OUT / 'TRANSFER-PATHS.txt'),
        'archive_manifest_repo_relative_path': c.reporel(archive_manifest_path),
        'archive_manifest_sha256': c.sha(archive_manifest_path),
        'preserved_previous_partial_archive_manifest': partial,
        'formatting_report_storage': formatting_storage,
        'original_large_text_storage_aliases': archives,
        'precompressed_scientific_csv': precompressed,
        'all_original_source_text_snapshot': original,
        'excluded_local_artifacts_and_links': excluded,
        'runtime_before': runtime,
        'live_documentation': ready.get('live_documentation', {}),
        'framework_policy': 'Every selected source/header/license path retained separately; no deduplication or frozen-input deletion.',
        'copy_not_executed': True, 'Git_mutation_not_executed': True}
    c.create(c.OUT / 'TRANSFER-MANIFEST.json', manifest)
    c.verify_rows(rows)
    proofs = [verify_archive(row, compare_original=True) for row in archives]
    c.create(c.OUT / 'FINALIZATION-VERIFICATION.json', {
        'transfer_manifest_sha256': c.sha(c.OUT / 'TRANSFER-MANIFEST.json'),
        'pathlist_sha256': c.sha(c.OUT / 'TRANSFER-PATHS.txt'),
        'selected_source_text_and_archives_verified': len(rows), 'archive_count': len(archives),
        'all_original_source_text_hashes_unchanged': True,
        'roundtrip_proofs': proofs, 'runtime_after': c.runtime_audit(),
        'no_copy_Git_mutation_experiment_or_device_action': True})
    for name in c.GENERATED_CONTROL:
        path = c.OUT / name
        if path.is_file() and path.suffix == '.json':
            assert path.stat().st_size <= c.THRESHOLD, ('Closeout control needs separate storage design', path)
    print(json.dumps({'manifest_sha256': c.sha(c.OUT / 'TRANSFER-MANIFEST.json'),
        'transfer_paths': len(paths), 'archives': len(archives),
        'original_large_text_bytes': archive_manifest['original_bytes_total'],
        'archive_bytes': archive_manifest['archive_bytes_total'], 'copy_not_executed': True}))


def verify():
    manifest = c.read(c.OUT / 'TRANSFER-MANIFEST.json')
    c.readiness(manifest['root_ready_path'], manifest['root_ready_sha256'])
    c.verify_rows(manifest['selected_files'])
    c.verify_rows(manifest['all_original_source_text_snapshot'])
    current, excluded = c.source_inventory()
    assert current == manifest['all_original_source_text_snapshot'], 'Source/text appeared or changed after final selection'
    assert excluded == manifest['excluded_local_artifacts_and_links'], 'Excluded local artifact inventory changed after closeout'
    assert c.sha(c.OUT / 'TRANSFER-PATHS.txt') == manifest['transfer_pathlist_sha256']
    receipt = c.read(c.OUT / 'FINALIZATION-VERIFICATION.json')
    assert receipt['transfer_manifest_sha256'] == c.sha(c.OUT / 'TRANSFER-MANIFEST.json')
    archive_manifest_path = c.SOURCE / c.safe_relative(manifest['archive_manifest_repo_relative_path'])
    assert archive_manifest_path == c.OUT / c.ARCHIVE_MANIFEST_NAME
    assert c.sha(archive_manifest_path) == manifest['archive_manifest_sha256']
    partial = manifest['preserved_previous_partial_archive_manifest']
    assert c.digest(c.SOURCE / c.safe_relative(partial['repo_relative_path'])) == (partial['bytes'], partial['sha256'])
    # common.read verifies/expands the full exact report. Named diagnostic checks
    # in audit_index remain byte-for-byte unchanged.
    assert isinstance(c.read(c.OUT / 'FORMAT-EXCEPTIONS.json')['files'], dict)
    for row in manifest['original_large_text_storage_aliases']:
        verify_archive(row, compare_original=True)
    c.runtime_audit()
    print(json.dumps({'verified_selected_files': len(manifest['selected_files']),
                      'manifest_sha256': c.sha(c.OUT / 'TRANSFER-MANIFEST.json')}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('finalize', 'verify'))
    parser.add_argument('--ready'); parser.add_argument('--ready-sha')
    args = parser.parse_args()
    if args.command == 'finalize':
        assert args.ready and args.ready_sha
        finalize(args.ready, args.ready_sha)
    else:
        verify()
