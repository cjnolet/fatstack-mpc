#!/usr/bin/env python3
"""Read-only staged Git blob and named whitespace preservation audit."""
import argparse
from collections import Counter
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'measurements/refinement-v19-2026-12-16/closeout'))
import common as c
import select_archive as storage


def write_receipt(destination, value):
    """V15-tested storage adapter, installed BEFORE the first V19 audit.

    Every exact default/CRLF-aware diagnostic remains in the full JSON gzip;
    the named receipt is a bounded pointer plus the original summary fields.
    No auditor check, scientific byte or Git setting is changed.
    """
    raw = c.json_bytes(value)
    archive = c.OUT / 'archives' / Path(str(destination.relative_to(c.OUT)) + '.gz')
    buffer = io.BytesIO()
    with gzip.GzipFile(filename='', mode='wb', compresslevel=9, fileobj=buffer, mtime=0) as stream:
        stream.write(raw)
    encoded = buffer.getvalue()
    assert gzip.decompress(encoded) == raw
    assert encoded[:10] == bytes([31, 139, 8, 0, 0, 0, 0, 0, 2, 255])
    compact = {key: item for key, item in value.items() if not key.startswith('whitespace_')}
    compact['whitespace_checks'] = {
        key: {name: item for name, item in result.items() if name != 'diagnostics'}
        for key, result in value.items() if key.startswith('whitespace_')}
    compact['full_exact_audit_report'] = {
        'archive_repo_relative_path': c.reporel(archive),
        'archive_sha256': hashlib.sha256(encoded).hexdigest(), 'archive_bytes': len(encoded),
        'original_repo_relative_alias': c.reporel(destination), 'original_bytes': len(raw),
        'original_sha256': hashlib.sha256(raw).hexdigest(), 'all_diagnostics_preserved': True,
        'gzip_roundtrip_byte_exact': True, 'deterministic_header': True}
    compact['receipt_storage'] = {
        'full_default_and_CRLF_aware_diagnostics_preserved': True,
        'installed_before_first_V19_audit': True, 'only_receipt_storage_changes': True,
        'auditor_source_sha256': c.sha(Path(__file__)),
        'common_source_sha256': c.sha(c.OUT / 'common.py')}
    # Avoid creating even a partial output when a compact-control size guard
    # fails. Original V15's first2MiB failure is not repeated or copied here.
    assert len(c.json_bytes(compact)) <= c.THRESHOLD
    assert not destination.exists() and not archive.exists()
    archive.parent.mkdir(parents=True, exist_ok=True)
    with archive.open('xb') as stream: stream.write(encoded)
    c.create(destination, compact)


def expected_rows(extra):
    manifest = c.read(c.OUT / 'TRANSFER-MANIFEST.json')
    rows = dict(manifest['selected_files'])
    for relative in manifest['metadata_paths_self_excluded_from_selected_hashes']:
        source = c.SOURCE / relative
        size, digest = c.digest(source)
        rows[relative] = {'bytes': size, 'sha256': digest,
            'git_mode': '100755' if source.stat().st_mode & 0o111 else '100644'}
    for relative, expected in manifest['live_documentation'].items():
        source = c.TARGET / c.safe_relative(relative)
        assert c.sha(source) == expected
        try:
            unchanged = c.git('show', c.BASE + ':' + relative) == source.read_bytes()
        except subprocess.CalledProcessError:
            unchanged = False
        if not unchanged:
            rows[relative] = {'bytes': source.stat().st_size, 'sha256': expected,
                'git_mode': '100755' if source.stat().st_mode & 0o111 else '100644'}
    for item in extra:
        relative, expected = item.rsplit('=', 1)
        c.safe_relative(relative)
        assert relative not in rows
        source = c.TARGET / relative
        assert c.sha(source) == expected
        rows[relative] = {'bytes': source.stat().st_size, 'sha256': expected,
            'git_mode': '100755' if source.stat().st_mode & 0o111 else '100644'}
    return rows


def whitespace_check(crlf_aware, exceptions):
    whitespace = 'blank-at-eol,blank-at-eof,space-before-tab' + (',cr-at-eol' if crlf_aware else '')
    command = ['git', '-c', 'core.whitespace=' + whitespace, 'diff', '--cached', '--check']
    process = subprocess.run(command, cwd=c.TARGET, capture_output=True, text=True)
    assert not process.stderr
    rx = re.compile(r'^(.*?):(\d+): (trailing whitespace\.|new blank line at EOF\.|space before tab in indent\.)$')
    records = []
    for line in process.stdout.splitlines():
        match = rx.match(line)
        if match is None:
            assert line.startswith('+') or line == '', ('Unknown Git whitespace diagnostic', line)
            continue
        relative, number, issue = match.groups(); number = int(number)
        assert relative.startswith(str(c.PREFIX) + '/'), ('Live documentation whitespace defect', relative, issue)
        assert relative in exceptions, ('Unnamed research formatting exception', relative, number, issue)
        record = exceptions[relative]
        assert c.sha(c.TARGET / relative) == record['sha256']
        if issue == 'new blank line at EOF.':
            # Git also calls a trailing whitespace-only suffix blank at EOF.
            # The exact hashed study file and original named line must match;
            # every following line must consist solely of spaces/tabs/newlines.
            source_lines = (c.TARGET / relative).read_bytes().splitlines()
            named_whitespace_suffix = (
                number in record['literal_trailing_space_or_tab_lines'] and
                1 <= number <= len(source_lines) and
                all(not line.strip(b' \t\r') for line in source_lines[number - 1:]))
            allowed = number in record['terminal_blank_line_numbers'] or named_whitespace_suffix
        elif issue == 'space before tab in indent.':
            allowed = number in record.get('space_before_tab_in_indent_lines', [])
        else:
            allowed = number in record['literal_trailing_space_or_tab_lines'] or (
                not crlf_aware and number in record['CRLF_line_numbers'])
        assert allowed, ('Unclassified formatting exception', relative, number, issue)
        records.append({'path': relative, 'line': number, 'issue': issue, 'sha256': record['sha256']})
    assert process.returncode == (2 if records else 0), ('Unexpected Git check return', process.returncode)
    return {'command': command, 'returncode': process.returncode, 'diagnostic_count': len(records),
            'types': dict(Counter(row['issue'] for row in records)), 'diagnostics': records}


def main(manifest_sha, extra, output):
    assert c.sha(c.OUT / 'TRANSFER-MANIFEST.json') == manifest_sha
    storage.verify()
    c.runtime_audit()
    rows = expected_rows(extra)
    staged = {p for p in c.git('diff', '--cached', '--name-only', '-z').decode().split('\0') if p}
    assert staged == set(rows), {'unexpected_staged': sorted(staged - set(rows)), 'missing': sorted(set(rows) - staged)}
    index = {}
    for item in c.git('ls-files', '--stage', '-z').split(b'\0'):
        if not item:
            continue
        meta, name = item.split(b'\t', 1); relative = name.decode()
        if relative in rows:
            mode, oid, stage = meta.decode().split()
            assert stage == '0' and mode == rows[relative]['git_mode'], relative
            index[relative] = oid
    assert set(index) == set(rows)
    payload = c.git('cat-file', '--batch', input=('\n'.join(index.values()) + '\n').encode())
    offset = 0
    for relative, oid in index.items():
        end = payload.index(b'\n', offset)
        actual_oid, kind, size = payload[offset:end].decode().split(); size = int(size)
        assert actual_oid == oid and kind == 'blob' and size == rows[relative]['bytes'], relative
        start = end + 1; blob = payload[start:start + size]
        assert hashlib.sha256(blob).hexdigest() == rows[relative]['sha256'], relative
        assert c.digest(c.TARGET / relative) == (size, rows[relative]['sha256']), relative
        offset = start + size
        assert payload[offset:offset + 1] == b'\n'; offset += 1
    assert offset == len(payload)
    exceptions = c.read(c.OUT / 'FORMAT-EXCEPTIONS.json')['files']
    original, aware = whitespace_check(False, exceptions), whitespace_check(True, exceptions)
    value = {'status': 'V19_STAGED_BLOB_HASH_AND_NAMED_FORMATTING_AUDIT_PASS',
        'base_commit': c.BASE, 'staged_blob_count': len(rows), 'every_staged_blob_SHA256_equals_reviewed_bytes': True,
        'runtime_all57_exact_base': True, 'live_documentation_whitespace_clean': True,
        'whitespace_original': original, 'whitespace_CRLF_aware': aware,
        'no_file_index_config_or_Git_mutation': True,
        'report_self_excluded_from_audited_index_until_root_explicitly_stages_and_reverifies': True}
    destination = Path(output).resolve(); destination.relative_to(c.OUT.resolve())
    write_receipt(destination, value)
    print(json.dumps({'staged_blobs_verified': len(rows), 'report': str(destination), 'report_sha256': c.sha(destination)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--manifest-sha', required=True)
    parser.add_argument('--extra', action='append', default=[], help='Explicit root-reviewed additional staged path=SHA256, e.g. COPY-RECEIPT.json')
    parser.add_argument('--output', default=str(c.OUT / 'STAGED-BLOB-VERIFICATION.json'))
    args = parser.parse_args(); main(args.manifest_sha, args.extra, args.output)
