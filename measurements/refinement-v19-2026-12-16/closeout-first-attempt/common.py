"""Shared V19 closeout helpers. No Git mutation, DSP load or experiment work."""
from collections import Counter
import ast
import codecs
import csv
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import struct
import subprocess

OUT = Path(__file__).resolve().parent
V19 = OUT.parent
SOURCE = V19.parents[1]
TARGET = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
PREFIX = Path('measurements/refinement-v19-2026-12-16')
BASE = '9fe375a8c4d4d34d391cd5bb570cbea3421fcae0'
THRESHOLD = 2 * 1024 * 1024
CHUNK = 1024 * 1024
CACHE_PARTS = {'.git', '__pycache__', '.cache', 'CMakeFiles', 'node_modules', '.pytest_cache'}
BINARY_SUFFIXES = {'.wav', '.wave', '.aif', '.aiff', '.flac', '.mp3', '.mp4', '.mov',
    '.f32', '.f64', '.u32', '.u64', '.i32', '.i64', '.npy', '.npz', '.bin', '.dat', '.raw', '.o', '.obj', '.a', '.lib',
    '.so', '.dylib', '.dll', '.exe', '.pyc', '.pyo', '.zip', '.tar', '.gz', '.xz', '.bz2',
    '.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico', '.icns', '.pdf', '.state', '.vstpreset'}
TEXT_SUFFIXES = {'.json', '.jsonl', '.py', '.md', '.rst', '.txt', '.log', '.csv', '.tsv',
    '.h', '.hpp', '.hh', '.c', '.cc', '.cpp', '.cxx', '.inc', '.patch', '.diff', '.sh',
    '.cmake', '.zig', '.toml', '.yml', '.yaml', '.xml', '.html', '.svg', '.css', '.js', '.sha256',
    '.map', '.def', '.ini', '.cfg'}
LOCAL_ONLY_PUBLIC_PAGES = set()


TEXT_NAMES = {'LICENSE', 'COPYING', 'NOTICE', 'AUTHORS', 'Makefile', 'CMakeLists.txt', '.gitignore', '.gitattributes'}
GENERATED_CONTROL = {'TRANSFER-MANIFEST.json', 'TRANSFER-PATHS.txt', 'TRANSFER-PATHS.nul',
    'ARCHIVE-MANIFEST.json',
    'FORMAT-EXCEPTIONS.json', 'FINALIZATION-VERIFICATION.json',
    'COPY-RECEIPT.json', 'STAGED-BLOB-VERIFICATION.json'}
ARCHIVE_MANIFEST_NAME = 'ARCHIVE-MANIFEST.json'
FORMAT_STORAGE_TYPE = 'V19_FORMAT_EXCEPTIONS_FULL_JSON_GZIP_V1'
# Readiness binds final semantic receipts after every active V19 writer finishes.
# No scientific success predicate is a prerequisite for preserving failed work.
EXPECTED_SCIENTIFIC_CSV = set()
REQUIRED_RECEIPT_KEYS = {
    'original-automation-results', 'original-automation-datareview',
    'factorial-results', 'factorial-datareview',
    'static-results', 'static-datareview',
    'candidate-sourcefreeze', 'refactor-compile', 'candidate-compile',
    'refactor-parity', 'candidate-results', 'candidate-datareview',
}
PROPOSED_RECEIPTS = {
    key: str(PREFIX / ('ROOT_BINDS_' + key.upper().replace('-', '_') + '_RECEIPT.json'))
    for key in sorted(REQUIRED_RECEIPT_KEYS)
}
REQUIRED_WRITER_ROLES = {'root-runtime-and-experiments', 'v12-reviews', 'v13-data-audits', 'v19-overview', 'closeout-sources'}
REQUIRED_FALSE_SCOPE_FIELDS = (
    'fresh72_accessed', 'offgrid32_accessed', 'C067_accessed',
    'device_install_or_restart_performed', 'release_or_catalog_publication_performed',
)


def scientific_csv_gzip_path(relative):
    # Generated closeout archives are classified before this predicate.
    return str(Path(relative)).endswith('.csv.gz')


def scientific_csv_gzip_record(path):
    raise AssertionError(('V19 expects ZERO precompressed scientific CSV tables; do not silently exclude one', str(path)))


def digest(path):
    h, total = hashlib.sha256(), 0
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(CHUNK), b''):
            h.update(block); total += len(block)
    return total, h.hexdigest()


def sha(path):
    return digest(path)[1]


def read(path):
    path = Path(path)
    value = json.loads(path.read_text())
    if path.name == 'FORMAT-EXCEPTIONS.json' and value.get('storage_type') == FORMAT_STORAGE_TYPE:
        return load_formatting_report(path, value)
    return value


def json_bytes(value):
    return (json.dumps(value, indent=2, allow_nan=False) + '\n').encode('utf-8')


def create(path, value):
    path = Path(path)
    data = json_bytes(value)
    if path.parent == OUT and path.name in GENERATED_CONTROL:
        assert len(data) <= THRESHOLD, ('Control exceeds2MiB before opening output', path, len(data))
    with path.open('xb') as stream:
        stream.write(data)


def load_formatting_report(path, pointer):
    """Read every original named diagnostic with verified lossless storage."""
    path = Path(path)
    assert path.resolve() == (OUT / 'FORMAT-EXCEPTIONS.json').resolve()
    row = pointer['full_exact_json']
    assert safe_relative(row['original_repo_relative_alias']) == Path(reporel(path))
    archive = SOURCE / safe_relative(row['archive_repo_relative_path'])
    assert archive.resolve() == (OUT / 'archives/FORMAT-EXCEPTIONS.full.json.gz').resolve()
    assert archive.is_file() and not archive.is_symlink()
    assert digest(archive) == (row['archive_bytes'], row['archive_sha256'])
    with archive.open('rb') as stream:
        assert stream.read(10) == bytes([31, 139, 8, 0, 0, 0, 0, 0, 2, 255])
    hasher, count, parts = hashlib.sha256(), 0, []
    with gzip.open(archive, 'rb') as stream:
        for block in iter(lambda: stream.read(CHUNK), b''):
            hasher.update(block); count += len(block); parts.append(block)
    assert (count, hasher.hexdigest()) == (row['original_bytes'], row['original_sha256'])
    raw = b''.join(parts)
    assert b'\0' not in raw
    value = json.loads(raw.decode('utf-8'))
    assert json_bytes(value) == raw, 'Exact original JSON serialization must roundtrip'
    assert isinstance(value['files'], dict) and len(value['files']) == pointer['named_file_count']
    return value


def create_formatting_report(path, value):
    """Store full exact JSON plus a bounded pointer; never omit diagnostics."""
    path = Path(path)
    assert path == OUT / 'FORMAT-EXCEPTIONS.json'
    raw = json_bytes(value)
    buffer = io.BytesIO()
    with gzip.GzipFile(filename='', mode='wb', compresslevel=9, fileobj=buffer, mtime=0) as stream:
        stream.write(raw)
    encoded = buffer.getvalue()
    assert gzip.decompress(encoded) == raw
    assert encoded[:10] == bytes([31, 139, 8, 0, 0, 0, 0, 0, 2, 255])
    archive = OUT / 'archives/FORMAT-EXCEPTIONS.full.json.gz'
    row = {'archive_repo_relative_path': reporel(archive), 'archive_bytes': len(encoded),
        'archive_sha256': hashlib.sha256(encoded).hexdigest(),
        'original_repo_relative_alias': reporel(path), 'original_bytes': len(raw),
        'original_sha256': hashlib.sha256(raw).hexdigest(),
        'full_exact_JSON_all_named_diagnostics_retained': True,
        'gzip_roundtrip_byte_exact': True, 'deterministic_header': True}
    pointer = {'storage_type': FORMAT_STORAGE_TYPE, 'scope': value['scope'],
        'named_file_count': len(value['files']), 'full_exact_json': row,
        'load_via': 'common.read expands and verifies the exact full report before any consumer check.',
        'all_original_study_bytes_preserved': value['all_original_study_bytes_preserved'],
        'global_Git_configuration_unchanged': value['global_Git_configuration_unchanged'],
        'live_documentation_rule': value['live_documentation_rule']}
    pointer_bytes = json_bytes(pointer)
    assert len(pointer_bytes) <= THRESHOLD, 'Bound the pointer before opening either output'
    if archive.exists():
        assert archive.read_bytes() == encoded, 'Never overwrite an existing differing full report archive'
    else:
        archive.parent.mkdir(parents=True, exist_ok=True)
        with archive.open('xb') as stream:
            stream.write(encoded)
    if path.exists():
        assert path.read_bytes() == pointer_bytes, 'Never overwrite an existing differing report pointer'
    else:
        create(path, pointer)
    assert json_bytes(read(path)) == raw
    return row


def git(*args, input=None):
    return subprocess.check_output(['git', *args], cwd=TARGET, input=input)


def reporel(path):
    return str(Path(path).relative_to(SOURCE))


def safe_relative(name):
    p = Path(name)
    assert not p.is_absolute() and '..' not in p.parts and '\n' not in name and '\0' not in name, name
    return p


def protected(path):
    return not path.endswith('.md') and (path.startswith('plugins/Fatstack/')
        or path.startswith('desktop/') or path.startswith('mpc-skin/plugins/Fatstack/')
        or path in {'mpc-skin/build_skin.py', 'mpc-skin/sync_core.py', 'mpc-skin/CORE-SYNC.json'})


def runtime_audit(require_base_head=True):
    head = git('rev-parse', 'HEAD').decode().strip()
    if require_base_head:
        assert head == BASE, ('Unexpected target HEAD', head)
    records = []
    for item in git('ls-tree', '-rz', BASE).split(b'\0'):
        if not item:
            continue
        meta, raw_path = item.split(b'\t', 1)
        mode, kind, oid = meta.decode().split()
        relative = raw_path.decode()
        if protected(relative):
            assert kind == 'blob' and mode in ('100644', '100755')
            records.append({'path': relative, 'git_blob_oid': oid, 'git_mode': mode})
    assert len(records) == 57, ('Runtime protection set changed', len(records))
    payload = git('cat-file', '--batch', input=('\n'.join(row['git_blob_oid'] for row in records) + '\n').encode())
    offset = 0
    for row in records:
        end = payload.index(b'\n', offset)
        oid, kind, size = payload[offset:end].decode().split()
        assert oid == row['git_blob_oid'] and kind == 'blob'
        start, size = end + 1, int(size)
        data = payload[start:start + size]
        path = TARGET / row['path']
        assert path.is_file() and not path.is_symlink() and path.read_bytes() == data, row['path']
        actual_mode = '100755' if path.stat().st_mode & 0o111 else '100644'
        assert actual_mode == row['git_mode'], row['path']
        row.update({'bytes': size, 'sha256': hashlib.sha256(data).hexdigest(), 'worktree_equals_base_blob': True})
        offset = start + size
        assert payload[offset:offset + 1] == b'\n'; offset += 1
    assert offset == len(payload)
    current = {name for name in git('ls-files', '-z').decode().split('\0') if name and protected(name)}
    assert current == {row['path'] for row in records}, 'Tracked runtime set differs from base'
    return {'target': str(TARGET), 'base_commit': BASE, 'observed_head': head,
        'unchanged_runtime_files': records, 'runtime_count': 57, 'all_exact_base_bytes_and_modes': True,
        'source_staging_runtime_not_used': True, 'read_only_Git_calls': True}


def walk_files():
    """Keep each lexical path; never dereference symlink files/directories."""
    for base, directories, files in os.walk(V19, followlinks=False):
        base = Path(base)
        for name in list(directories):
            path = base / name
            if path.is_symlink() or name in CACHE_PARTS:
                directories.remove(name)
                yield path, 'symlink_directory' if path.is_symlink() else 'cache_directory'
        for name in files:
            path = base / name
            if path.is_symlink():
                yield path, 'symlink_file'
            elif path.is_file():
                yield path, None


def utf8_text(path):
    decoder = codecs.getincrementaldecoder('utf-8')()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(CHUNK), b''):
            if b'\0' in block:
                return False
            try:
                decoder.decode(block)
            except UnicodeDecodeError:
                return False
    try:
        decoder.decode(b'', final=True)
    except UnicodeDecodeError:
        return False
    return True


def classify(path, marker):
    relative = path.relative_to(V19)
    if marker:
        return marker
    if str(relative) in LOCAL_ONLY_PUBLIC_PAGES:
        return 'local_only_full_manufacturer_page'
    if relative.parts[0] == 'closeout' and (len(relative.parts) > 1 and relative.parts[1] == 'archives'):
        return 'generated_archive_storage'
    if path.parent == OUT and path.name in GENERATED_CONTROL:
        return 'generated_closeout_control'
    if any(part in CACHE_PARTS for part in relative.parts):
        return 'cache'
    if scientific_csv_gzip_path(relative):
        return 'precompressed_scientific_csv'
    if path.suffix.lower() in BINARY_SUFFIXES:
        return 'audio_binary_array_image_or_preexisting_compressed_file'
    text = utf8_text(path)
    if path.suffix.lower() in TEXT_SUFFIXES or path.name in TEXT_NAMES:
        assert text, ('Declared text contains NUL or invalid UTF-8', path)
        return 'source_or_text'
    return 'other_utf8_text' if text else 'unrecognized_binary'


DIRECT_SOURCE_SUFFIXES = {'.py', '.h', '.hpp', '.hh', '.c', '.cc', '.cpp', '.cxx', '.inc',
    '.patch', '.diff', '.sh', '.cmake', '.zig', '.toml', '.yml', '.yaml', '.xml', '.html',
    '.svg', '.css', '.js', '.map', '.def', '.ini', '.cfg'}


def directly_usable_source_or_license(path):
    path = Path(path)
    return (bool(path.stat().st_mode & 0o111) or path.suffix.lower() in DIRECT_SOURCE_SUFFIXES
        or path.name in TEXT_NAMES or path.name in {'AGENTS.md', 'SKILL.md'}
        or path.name.upper().startswith(('LICENSE', 'COPYING', 'NOTICE', 'AUTHORS')))


def source_inventory():
    selected, excluded = {}, []
    for path, marker in sorted(walk_files(), key=lambda item: str(item[0])):
        reason = classify(path, marker)
        relative = reporel(path)
        if reason in {'source_or_text', 'other_utf8_text', 'precompressed_scientific_csv'}:
            size, h = digest(path)
            selected[relative] = {'source': str(path), 'bytes': size, 'sha256': h,
                'source_mode': stat.S_IMODE(path.stat().st_mode),
                'git_mode': '100755' if path.stat().st_mode & 0o111 else '100644', 'kind': reason}
            if reason == 'precompressed_scientific_csv':
                selected[relative]['precompressed_scientific_csv'] = scientific_csv_gzip_record(path)
        elif reason not in {'generated_archive_storage', 'generated_closeout_control'}:
            row = {'path': relative, 'reason': reason}
            if path.is_symlink():
                row['link_target'] = os.readlink(path)
            elif path.is_file():
                row['bytes'] = path.stat().st_size
                # Local audio, libraries, PDFs, PNGs and other excluded file
                # artifacts stay local but remain exact-byte hash-bound.
                row['sha256'] = sha(path)
            excluded.append(row)
    return selected, excluded


def formatting_record(path):
    data = Path(path).read_bytes()
    if not utf8_text(path):
        return None
    chunks = data.split(b'\n')
    lines = [chunk + b'\n' for chunk in chunks[:-1]]
    if chunks[-1]:
        lines.append(chunks[-1])
    crlf, literal, indent = [], [], []
    for number, line in enumerate(lines, 1):
        body = line[:-2] if line.endswith(b'\r\n') else line[:-1] if line.endswith(b'\n') else line
        if line.endswith(b'\r\n'):
            crlf.append(number)
        if body.endswith((b' ', b'\t')):
            literal.append(number)
        leading = re.match(rb'[ \t]*', body).group()
        if b' \t' in leading:
            indent.append(number)
    terminal = []
    for number in range(len(lines), 0, -1):
        if lines[number - 1].rstrip(b'\r\n') != b'':
            break
        terminal.append(number)
    if not crlf and not literal and not terminal and not indent:
        return None
    return {'sha256': hashlib.sha256(data).hexdigest(), 'CRLF_line_numbers': crlf,
        'literal_trailing_space_or_tab_lines': literal, 'terminal_blank_line_numbers': sorted(terminal),
        'space_before_tab_in_indent_lines': indent,
        'preservation': 'Named original research bytes retained; no global whitespace setting changed.'}


def verify_rows(rows, root=SOURCE):
    for relative, row in rows.items():
        path = Path(root) / safe_relative(relative)
        assert path.is_file() and not path.is_symlink(), relative
        assert digest(path) == (row['bytes'], row['sha256']), relative


def readiness(path, expected_sha):
    path = Path(path).resolve()
    assert path.parent == OUT and path.name == 'ROOT-READY.json', 'Root owns this explicit completion receipt'
    assert sha(path) == expected_sha
    value = read(path)
    assert value['base_commit'] == BASE and value['all_studies_finished'] is True
    assert value['all_writers_finished'] is True
    writers = value['writer_completion']
    assert set(writers) >= REQUIRED_WRITER_ROLES
    assert all(status == 'finished' for status in writers.values()), 'Wait until every V19 writer is finished'
    certification = value['scope_certification']
    assert all(certification.get(name) is False for name in REQUIRED_FALSE_SCOPE_FIELDS), 'Root certifies reserved data/device/publication untouched'
    bindings, completed = value['receipt_bindings'], value['completed_studies']
    assert set(bindings) >= REQUIRED_RECEIPT_KEYS and set(completed) >= REQUIRED_RECEIPT_KEYS
    for name in REQUIRED_RECEIPT_KEYS:
        bound = safe_relative(bindings[name]); bound.relative_to(PREFIX)
        assert safe_relative(completed[name]['repo_relative_receipt']) == bound, name
    for name, record in completed.items():
        receipt = SOURCE / safe_relative(record['repo_relative_receipt'])
        receipt.relative_to(V19)
        assert receipt.is_file() and not receipt.is_symlink() and sha(receipt) == record['sha256'], (name, receipt)
    assert completed['candidate-sourcefreeze']['sha256'] == value['candidate_source_freeze_sha256']
    assert (V19 / 'README.md').is_file() and sha(V19 / 'README.md') == value['v19_readme_sha256']
    # Completion, failed or blocked study receipts are eligible regardless of outcome.
    # This checks explicit Root state accounting, not a scientific acceptance gate.
    outcome = value['candidate_initial_outcome']
    assert outcome in {'initial_gates_passed', 'initial_gates_failed', 'blocked_by_refactor_failure', 'not_run_with_retained_reason'}
    extras = value['extra_guards']
    assert isinstance(extras['executed'], bool) and isinstance(extras['reason'], str) and extras['reason'].strip()
    if outcome != 'initial_gates_passed':
        assert extras['executed'] is False
        assert extras['status'] in {'not_run_initial_candidate_failed', 'pending_not_run_initial_candidate_failed',
            'not_run_refactor_failed', 'not_run_with_retained_reason'}, 'Do not invent extra-guard execution after a failed/blocked initial trial'
    else:
        assert extras['status'] in {'pending_not_run_after_initial_pass', 'completed_with_bound_receipt'}
        if extras['status'] == 'pending_not_run_after_initial_pass':
            assert extras['executed'] is False
        else:
            assert extras['executed'] is True and extras['receipt_key'] in completed
    for relative, expected in value.get('live_documentation', {}).items():
        p = safe_relative(relative)
        assert not protected(str(p)), 'Runtime changes are outside evidence closeout'
        assert (p.suffix.lower() in TEXT_SUFFIXES or p.name in TEXT_NAMES), p
        assert sha(TARGET / p) == expected
    return value
