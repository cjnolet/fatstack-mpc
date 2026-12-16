#!/usr/bin/env python3
"""Explicit root-executed selective copy only. Never stages or commits Git."""
import argparse
import json
from pathlib import Path
import shutil
import common as c
import select_archive as storage


def main(manifest_sha):
    manifest_path = c.OUT / 'TRANSFER-MANIFEST.json'
    assert c.sha(manifest_path) == manifest_sha
    storage.verify()
    manifest = c.read(manifest_path)
    assert not (c.TARGET / c.PREFIX).exists(), 'Refuse to overwrite or reset an existing/partial evidence tree'
    ready = c.readiness(manifest['root_ready_path'], manifest['root_ready_sha256'])
    before = c.runtime_audit()
    rows = dict(manifest['selected_files'])
    for relative in manifest['metadata_paths_self_excluded_from_selected_hashes']:
        source = c.SOURCE / c.safe_relative(relative)
        size, digest = c.digest(source)
        rows[relative] = {'source': str(source), 'bytes': size, 'sha256': digest,
            'source_mode': source.stat().st_mode & 0o7777,
            'git_mode': '100755' if source.stat().st_mode & 0o111 else '100644', 'kind': 'closeout_self_metadata'}
    assert sorted(rows) == (c.OUT / 'TRANSFER-PATHS.txt').read_text().splitlines()
    for relative, row in sorted(rows.items()):
        rp = c.safe_relative(relative); rp.relative_to(c.PREFIX)
        source, destination = Path(row['source']), c.TARGET / rp
        assert not source.is_symlink() and c.digest(source) == (row['bytes'], row['sha256'])
        for parent in destination.parents:
            if parent.is_relative_to(c.TARGET):
                assert not parent.is_symlink(), parent
        assert not destination.exists(), destination
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        assert c.digest(destination) == (row['bytes'], row['sha256'])
        assert destination.stat().st_mode & 0o7777 == row['source_mode']
    after = c.runtime_audit()
    assert before == after
    for relative, expected in ready.get('live_documentation', {}).items():
        assert c.sha(c.TARGET / relative) == expected
    receipt = {'status': 'EXACT_SELECTIVE_V15_COPY_VERIFIED_NO_GIT_MUTATION', 'base_commit': c.BASE,
        'source_manifest_sha256': manifest_sha, 'copied_files': rows, 'copied_file_count': len(rows),
        'copied_bytes': sum(row['bytes'] for row in rows.values()), 'runtime_all57_unchanged': True,
        'live_documentation': ready.get('live_documentation', {}),
        'original_large_text_storage_aliases': manifest['original_JSON_JSONL_CSV_storage_aliases'],
        'precompressed_scientific_csv': manifest['precompressed_scientific_csv'],
        'source_libraries_audio_arrays_and_original_JSON_retained_locally': True,
        'no_stage_commit_push_package_deployment_or_experiment': True,
        'self_excluded_from_own_hashes': True}
    destination = c.TARGET / c.PREFIX / 'closeout/COPY-RECEIPT.json'
    c.create(destination, receipt)
    print(json.dumps({'copied_files': len(rows), 'copy_receipt': str(destination),
        'copy_receipt_sha256': c.sha(destination), 'no_Git_mutation': True}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Root owns executing this filesystem mutation under required escalation.')
    parser.add_argument('--manifest-sha', required=True)
    main(parser.parse_args().manifest_sha)
