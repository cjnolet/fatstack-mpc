#!/usr/bin/env python3
"""Read-only v9 manifest/schema audit; write transfer proposals only in /tmp."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

REPO = Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
V9 = REPO / 'measurements/refinement-v9-2026-12-15'
STAGE = Path(__file__).resolve().parent
SHA = re.compile(r'^[0-9a-f]{64}$')
CHECKPOINT_FIELDS = ['text_source_files', 'selective_source_text_files', 'source_text_files',
                     'text_evidence_only', 'source_text_and_changed_assets']
BLOCKED_PARTS = {'build', 'build-mac', 'dist', 'cache', '__pycache__', 'CMakeFiles', '.git'}
BINARY_SUFFIXES = {'.wav', '.f32', '.npy', '.npz', '.bin', '.o', '.obj', '.a', '.lib',
                   '.so', '.dylib', '.dll', '.exe', '.pyc', '.zip', '.state', '.vstpreset'}
SOURCE_ASSET_SUFFIXES = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico'}
TEXT_SUFFIXES = {'.py', '.json', '.jsonl', '.md', '.csv', '.log', '.txt', '.patch', '.h',
                 '.hpp', '.cpp', '.c', '.inc', '.xml', '.js', '.css', '.html', '.sh',
                 '.cmake', '.zig', '.toml', '.yml', '.yaml'}
reasons = defaultdict(set)
expected_hashes = defaultdict(set)
excluded = {}
schema_audit = []


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rel(path):
    return str(path.relative_to(REPO))


def dump(name, value):
    encoded = json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n'
    with (STAGE / name).open('x') as stream:
        stream.write(encoded)


def blocked(path):
    parts = path.relative_to(V9).parts
    # native209-build is an explicit source snapshot, not a blanket build-tree
    # inclusion. Its objects/libraries still fail the suffix/content filters.
    if path.is_symlink():
        return 'symlink: preserve lock/receipt, do not traverse or dereference'
    if any(part in BLOCKED_PARTS for part in parts):
        return 'build/cache/generated artifact tree'
    if path.suffix.lower() in BINARY_SUFFIXES:
        return 'audio/array/state/compiled/archive binary'
    if path.name == 'host_sim_meter_aware.cpp':
        return 'generated host source deliberately excluded by UI21 checkpoint policy'
    return None


def add(path, reason, expected=None):
    path = Path(path)
    if not path.is_absolute():
        path = REPO / path
    # Preserve the lexical source path so symlinks cannot escape the v9 tree.
    if not path.is_relative_to(V9):
        return
    why = blocked(path)
    if why:
        excluded[rel(path)] = why
        return
    assert path.is_file(), ('Declared source/evidence missing', path, reason)
    reasons[path].add(reason)
    if expected is not None:
        assert isinstance(expected, str) and SHA.fullmatch(expected), (path, expected)
        expected_hashes[path].add(expected)


def record_schema(path, value):
    fields = {}
    for key, item in value.items():
        if isinstance(item, dict):
            fields[key] = {'type': 'object', 'entries': len(item),
                'value_types': dict(Counter(type(v).__name__ for v in item.values()))}
        elif isinstance(item, list):
            fields[key] = {'type': 'array', 'entries': len(item)}
        else:
            fields[key] = {'type': type(item).__name__}
    schema_audit.append({'path': rel(path), 'sha256': sha(path), 'fields': fields})


def lock_map(path, field, base=None):
    value = json.loads(path.read_text())
    record_schema(path, value)
    entries = value[field]
    assert isinstance(entries, dict), (path, field)
    add(path, 'source/native/property lock or artifact receipt')
    for name, digest in entries.items():
        source = Path(name)
        if not source.is_absolute():
            source = (base or path.parent) / source
        if source.is_relative_to(V9):
            add(source, f'{rel(path)}::{field}', digest)


def write_paths(name, entries):
    values = sorted(rel(p) for p in entries)
    assert all('\n' not in p and '\0' not in p for p in values)
    with (STAGE / name).open('x') as stream:
        stream.write(''.join(p + '\n' for p in values))
    with (STAGE / (name + '.nul')).open('xb') as stream:
        stream.write(b''.join(p.encode('utf-8') + b'\0' for p in values))
    return values


def main():
    assert not (STAGE / 'TRANSFER-MANIFEST.json').exists()
    studies = sorted(p for p in V9.iterdir() if p.is_dir())
    assert len(studies) == 10
    for path in V9.iterdir():
        if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
            add(path, 'root-authored v9 closeout overview')
    # Six checkpoint files use five distinct field names, two distinct value
    # shapes, and include only their own relative paths. Audio maps are excluded.
    checkpoint_summary = []
    for study in studies:
        checkpoint = study / 'CHECKPOINT-MANIFEST.json'
        if not checkpoint.exists():
            continue
        value = json.loads(checkpoint.read_text())
        record_schema(checkpoint, value)
        fields = [name for name in CHECKPOINT_FIELDS if name in value]
        assert len(fields) == 1, (checkpoint, fields)
        field = fields[0]
        add(checkpoint, 'study checkpoint itself; original manifests never rewritten')
        for name, metadata in value[field].items():
            digest = metadata['sha256'] if isinstance(metadata, dict) else metadata
            add(study / name, f'{rel(checkpoint)}::{field}', digest)
        checkpoint_summary.append({'study': study.name, 'field': field, 'declared_entries': len(value[field])})

    # Preserve candidate source snapshots with paths relative to each candidate,
    # including extensionless licenses and native framework copies explicitly.
    for study in ['gain-range-candidate', 'gain-parameter-candidate']:
        lock_map(V9 / study / 'SOURCE-FROZEN-BEFORE-BUILD.json', 'files')
    lock_map(V9 / 'gain-range-candidate/NATIVE-BUILD-FROZEN-BEFORE.json', 'files')
    lock_map(V9 / 'gain-parameter-candidate/ARTIFACT-LOCK.json', 'native_source_files')
    lock_map(V9 / 'gain-parameter-candidate/PARAMETER-TEST-FROZEN-BEFORE.json', 'files')

    # Top-level receipts/scripts/patches not covered by a completed checkpoint.
    for study in studies:
        for path in study.iterdir():
            if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
                add(path, 'top-level text receipt/source, preserving failures and original locks')
    # H2 state and exhaustive parameter checks have custom locks, not checkpoints.
    for folder in ['gain-parameter-candidate/parameter-checks', 'gain-parameter-candidate/state-checks']:
        for path in (V9 / folder).rglob('*'):
            if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
                add(path, 'H2 parameter/state text source and receipt; binary states remain excluded')

    # UI21 has absolute .files source locks and project-relative promotion paths.
    ui = V9 / 'gain-ui21'
    lock_map(ui / 'SOURCE-FROZEN-BEFORE.json', 'files')
    promotion_path = ui / 'PROMOTION-PATHS.json'
    promotion = json.loads(promotion_path.read_text())
    record_schema(promotion_path, promotion)
    for item in promotion['exact_changed_mpc_source_asset_files']:
        add(ui / 'project' / item['path'], 'UI21 project-relative promotion source snapshot', item['sha256'])
    for name in ['project/LICENSE', 'project/baselines/legacy-v0213/src/LICENSE',
                 'project/baselines/pre-popup-new-core/src/LICENSE',
                 'package-source/README.md', 'package-source/plugin.json']:
        add(ui / name, 'explicit license/package-source exception independently reviewed')

    # Inventory the other manifest schemas without interpreting archive members
    # as filesystem paths or donor hashes as current project source hashes.
    for path in sorted(V9.rglob('*.json')):
        if blocked(path) or path.name == 'manifest.json':
            continue
        if any(token in path.name for token in ['FROZEN', 'LOCK', 'HASH', 'ASSEMBLY', 'PACKAGE-VERIFIED', 'CHECKPOINT']):
            add(path, 'manifest/lock itself, including nested state checkpoint omitted by parent field map')
            if not any(row['path'] == rel(path) for row in schema_audit):
                value = json.loads(path.read_text())
                if isinstance(value, dict):
                    record_schema(path, value)

    text, assets, invalid = {}, {}, []
    for path in sorted(reasons):
        actual = sha(path)
        assert not expected_hashes[path] or expected_hashes[path] == {actual}, ('Declared immutable hash mismatch', path, expected_hashes[path], actual)
        data = path.read_bytes()
        item = {'sha256': actual, 'bytes': len(data), 'reasons': sorted(reasons[path]),
                'declared_hash_links_verified': len(expected_hashes[path])}
        if path.suffix.lower() in SOURCE_ASSET_SUFFIXES:
            assets[path] = item
            continue
        try:
            decoded = data.decode('utf-8')
            assert '\0' not in decoded
            assert not any(ord(c) < 32 and c not in '\t\n\r' for c in decoded)
        except (UnicodeDecodeError, AssertionError):
            invalid.append(rel(path))
            continue
        text[path] = item
    assert not invalid, ('Unexpected binary in text-selected evidence', invalid)

    # Prove exclusions against the complete physical tree, without reading audio,
    # compiled artifacts or binary states. Symlink directories are not traversed.
    unselected_text = []
    for path in sorted(V9.rglob('*')):
        if path.is_symlink():
            excluded[rel(path)] = 'symlink; never traversed'
            continue
        if not path.is_file() or path in text or path in assets:
            continue
        why = blocked(path)
        if why:
            excluded[rel(path)] = why
        elif path.suffix.lower() in TEXT_SUFFIXES or path.name == 'LICENSE':
            unselected_text.append(rel(path))
        else:
            excluded[rel(path)] = 'unselected non-text/compiled artifact'
    assert not unselected_text, ('Unaccounted source/evidence text requires review', unselected_text)
    for stem in ['gain-range-candidate', 'gain-parameter-candidate']:
        assert V9 / stem / 'native209-build/framework/LICENSE' in text
        assert V9 / stem / 'native209-build/framework/mpc_plugin.h' in text
        assert V9 / stem / 'project/LICENSE' in text
    assert V9 / 'gain-audit/RESULTS-ATTEMPT1-EMPTY.json' in text
    assert V9 / 'gain-ui21/FAILURE.json' in text
    assert any('attempt1-results' in str(p) for p in text)

    main_paths = write_paths('paths.txt', text)
    asset_paths = write_paths('source-assets.txt', assets)
    union_paths = write_paths('paths-with-source-assets.txt', dict(text) | dict(assets))
    dump('SCHEMA-AUDIT.json', {'checkpoint_schemas': checkpoint_summary, 'manifest_schemas': schema_audit,
        'critical_exceptions': ['UI21 PROMOTION paths resolve under project/',
            'UI21 PACKAGE-VERIFIED.members are archive members, not files to copy',
            'UI21 ASSEMBLY donor/layout hashes remain provenance, not a request to copy external checkouts',
            'native209-build text source/framework/licenses are explicitly included; its compiled library is excluded',
            'three extensionless UI21 LICENSE files require explicit additions',
            'package-source/build absolute symlink is excluded without traversal',
            'empty failed-analysis JSON is intentionally retained as text evidence']})
    report = {
        'status': 'READ_ONLY_V9_SELECTIVE_TRANSFER_PROPOSAL_READY_FOR_ROOT',
        'source_repository': str(REPO), 'scope': str(V9.relative_to(REPO)),
        'no_checkout_source_candidate_or_original_manifest_modified': True,
        'recommended_text_transfer_list': 'paths.txt', 'recommended_text_transfer_nul_list': 'paths.txt.nul',
        'optional_locked_source_assets_list': 'source-assets.txt',
        'optional_combined_source_assets_union_list': 'paths-with-source-assets.txt',
        'text_files_count': len(text), 'text_bytes': sum(v['bytes'] for v in text.values()),
        'source_asset_supplement_count': len(assets), 'source_asset_supplement_bytes': sum(v['bytes'] for v in assets.values()),
        'combined_union_files_count': len(union_paths),
        'selected_text_files': {rel(p): v for p, v in text.items()},
        'locked_source_asset_supplement': {rel(p): v for p, v in assets.items()},
        'per_study_text_counts': dict(Counter(Path(name).parts[2] if len(Path(name).parts) > 3 else 'V9 root' for name in main_paths)),
        'source_snapshot_counts': {study: sum(f'/{study}/project/' in str(p) for p in text)
                                   for study in ['gain-range-candidate', 'gain-parameter-candidate']},
        'native_source_framework_license_counts': {study: sum(f'/{study}/native209-build/' in str(p) for p in text)
                                   for study in ['gain-range-candidate', 'gain-parameter-candidate']},
        'excluded_files_or_links': excluded,
        'schema_audit_sha256': sha(STAGE / 'SCHEMA-AUDIT.json'),
        'list_hashes': {name: sha(STAGE / name) for name in ['paths.txt', 'paths.txt.nul', 'source-assets.txt',
            'source-assets.txt.nul', 'paths-with-source-assets.txt', 'paths-with-source-assets.txt.nul']},
        'generator_sha256': sha(Path(__file__)),
        'copy_not_executed': True}
    original_receipt = REPO / 'dist/0.2.9/VERIFIED-LOCAL-ARTIFACT.json'
    archived_receipt = V9 / 'closeout/VERIFIED-LOCAL-ARTIFACT.json'
    assert sha(original_receipt) == sha(archived_receipt)
    report['local_artifact_receipt_archived_exactly'] = {
        'original': rel(original_receipt), 'copy': rel(archived_receipt), 'sha256': sha(archived_receipt),
        'only_v9_archived_receipt_is_in_copy_union': True}
    dump('TRANSFER-MANIFEST.json', report)
    print('Transfermanifest:', sha(STAGE / 'TRANSFER-MANIFEST.json'))
    print('Text:', len(text), 'files;', report['text_bytes'], 'bytes')
    print('Sourceassetsupplement:', len(assets), 'files;', report['source_asset_supplement_bytes'], 'bytes')
    print('Perstudy:', report['per_study_text_counts'])


if __name__ == '__main__':
    main()
