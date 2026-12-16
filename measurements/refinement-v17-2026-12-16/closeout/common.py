"""Shared V17 closeout helpers. No Git mutation, DSP load or experiment work."""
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
V17 = OUT.parent
SOURCE = V17.parents[1]
TARGET = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
PREFIX = Path('measurements/refinement-v17-2026-12-16')
BASE = '5186f37aeee009e80b7b70077dd3f98fd4d6f950'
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
    'ARCHIVE-MANIFEST.json', 'ARCHIVE-MANIFEST-size-adapter.json',
    'FORMAT-EXCEPTIONS.json', 'FINALIZATION-VERIFICATION.json',
    'COPY-RECEIPT.json', 'STAGED-BLOB-VERIFICATION.json'}
ARCHIVE_MANIFEST_NAME = 'ARCHIVE-MANIFEST-size-adapter.json'
FORMAT_STORAGE_TYPE = 'V17_FORMAT_EXCEPTIONS_FULL_JSON_GZIP_V1'
SCIENTIFIC_CSV_HEADER = ['frame', 'quarter_word', 'eighth_word', 'required_scalar_pair',
    'surviving_models', 'common_cells_ticks_2^-150', 'normal_power2_certificate', 'underflow_ambiguity']
STUDY = 'color-transient-feedthrough'
SOURCE_FREEZE_SHA = 'a22a3456126f4b0ab81eb4bc9fe912b2e70e55967116fcee367a75ddefe99865'
CSV_FIRST_FRAME, CSV_END_FRAME, CSV_REQUIRED_FROM = 24000, 276900, 239999
CSV_MODELS = ('gradual', 'fz_after_rne', 'fz_before_rne')
ROLE_RECEIPTS = {'native-h0': 'NATIVE-h0.json', 'h0-arm64': 'RENDER-h0-arm64.json',
    'reference': 'RENDER-reference.json'}
EXPECTED_SCIENTIFIC_CSV = {
    str(Path(STUDY) / 'preflight' / role / f'b{block:03d}-{repeat}-zero-right-cells.csv.gz')
    for role in ROLE_RECEIPTS for block in (64, 127, 128) for repeat in ('repeat-a', 'repeat-b')}
# Semantic requirements are fixed; Root binds exact final receipt paths in its
# hashed ROOT-READY.json only after every writer has finished. Proposals are not
# completion claims and are not accessed by this preparation source.
REQUIRED_RECEIPT_KEYS = {'native-h0', 'actual-h0', 'reference', 'analysis',
    'independent-audit', 'interpretation'}
PROPOSED_RECEIPTS = {
    'native-h0': STUDY + '/NATIVE-h0.json',
    'actual-h0': STUDY + '/RENDER-h0-arm64.json',
    'reference': STUDY + '/RENDER-reference.json',
    'analysis': STUDY + '/analysis/ANALYSIS-COMPLETE.json',
    'independent-audit': 'color-transient-feedthrough-review/DATA-AUDIT-RESULTS.json',
    'interpretation': 'color-transient-interpretation-review/FINAL-RECEIPT.json',
}


def scientific_csv_gzip_path(relative):
    return str(Path(relative)) in EXPECTED_SCIENTIFIC_CSV


def scientific_csv_gzip_record(path):
    """Validate frozen 8-column storage structure; never accept/reject its science."""
    path = Path(path)
    relative = path.relative_to(V17)
    assert scientific_csv_gzip_path(relative), path
    assert path.is_file() and not path.is_symlink()
    role = relative.parts[2]
    job = path.name.removesuffix('-zero-right-cells.csv.gz')
    before = path.stat()
    with path.open('rb') as stream:
        fixed = stream.read(10)
        assert len(fixed) == 10
        magic1, magic2, method, flags, mtime, xfl, system = struct.unpack('<BBBBIBB', fixed)
        # The frozen producer uses gzip.open(..., compresslevel=6). Preserve its
        # existing filename/timestamp bytes; deterministic encoding is not claimed.
        assert (magic1, magic2, method, flags, xfl, system) == (31, 139, 8, 8, 0, 255), path
        filename = bytearray()
        for _ in range(4096):
            value = stream.read(1)
            assert value, ('Unterminated gzip original filename', path)
            if value == b'\0':
                break
            filename.extend(value)
        else:
            raise AssertionError(('Oversized gzip original filename', path))
        assert bytes(filename) == path.name[:-3].encode('ascii'), path
    hasher, total, rows, required_count = hashlib.sha256(), 0, 0, 0
    decoder = codecs.getincrementaldecoder('utf-8')()
    header = None
    with gzip.open(path, 'rb') as stream:
        for line in stream:
            hasher.update(line); total += len(line)
            assert b'\0' not in line, ('NUL in scientific CSV', path)
            text = decoder.decode(line)
            fields = list(csv.reader([text], strict=True))
            assert len(fields) == 1, ('Unexpected multiline scientific CSV record', path)
            row = fields[0]
            if header is None:
                assert row == SCIENTIFIC_CSV_HEADER, ('Unexpected scientific CSV header', path, row)
                header = row
                continue
            assert len(row) == 8, path
            assert re.fullmatch(r'\d+', row[0]) and int(row[0]) == CSV_FIRST_FRAME + rows, ('Unexpected row order', path, rows)
            frame = int(row[0])
            assert frame < CSV_END_FRAME
            assert all(re.fullmatch(r'[0-9a-f]{8}', word) for word in row[1:3]), path
            assert row[3] == ('1' if frame >= CSV_REQUIRED_FROM else '0'), path
            assert row[6] in {'0', '1'} and row[7] in {'0', '1'}, path
            surviving = row[4].split(';') if row[4] else []
            assert len(surviving) == len(set(surviving)) and set(surviving) <= set(CSV_MODELS), path
            cells = ast.literal_eval(row[5])
            assert type(cells) is dict and set(cells) == set(surviving), path
            for cell in cells.values():
                assert type(cell) is tuple and len(cell) == 4, path
                assert type(cell[0]) is int and type(cell[1]) is int, path
                assert type(cell[2]) is bool and type(cell[3]) is bool, path
            # Empty/incompatible model sets and every result flag are retained.
            # No numerical cell bound, model survival, or scientific pass is required.
            rows += 1; required_count += int(row[3])
    assert decoder.decode(b'', final=True) == '' and header is not None
    assert rows == CSV_END_FRAME - CSV_FIRST_FRAME
    assert required_count == CSV_END_FRAME - CSV_REQUIRED_FROM
    after = path.stat()
    assert (before.st_size, before.st_mtime_ns, before.st_ino) == (after.st_size, after.st_mtime_ns, after.st_ino)
    compressed_sha = sha(path)
    producer_path = V17 / STUDY / 'preflight' / role / 'RESULTS.json'
    receipt_path = V17 / STUDY / ROLE_RECEIPTS[role]
    receipt = read(receipt_path)
    assert receipt['source_freeze_sha256'] == SOURCE_FREEZE_SHA
    if role == 'native-h0':
        assert receipt['role'] == role
    else:
        # Frozen run.py render() does not write a top-level role key. Bind
        # actual/reference identity through the exact expected receipt path,
        # pinned host metadata/plugin identity, and preflight producer role.
        freeze = V17 / STUDY / 'FROZEN-BEFORE.json'
        assert sha(freeze) == SOURCE_FREEZE_SHA
        bindings = read(freeze)['bindings']
        expected_plugin = bindings['reference_bundle' if role == 'reference' else 'h2_bundle']
        expected_name = 'SausageFattener' if role == 'reference' else 'Fatstack'
        expected_version = '1.4.1.0' if role == 'reference' else '0.2.9'
        expected_pairs = {(f'b{block:03d}-{repeat}', scalar) for block in (64, 127, 128)
            for repeat in ('repeat-a', 'repeat-b') for scalar in ('quarter', 'eighth')}
        assert len(receipt['metadata']) == 12
        assert {(item['job'], item['case']) for item in receipt['metadata']} == expected_pairs
        for item in receipt['metadata']:
            manifest = V17 / STUDY / 'renders' / role / item['job'] / item['case'] / 'manifest.json'
            assert Path(item['manifest_file']) == manifest and item['sha256'] == sha(manifest)
            assert item['all_metadata_checks_pass'] is True
            metadata = read(manifest)
            assert Path(metadata['plugin']).resolve() == Path(expected_plugin).resolve()
            assert metadata['plugin_name'] == expected_name and metadata['plugin_version'] == expected_version
            assert metadata['host'] == 'JUCE 8.0.12' and metadata['sample_rate'] == 96000
            assert metadata['buffer_size'] == int(item['job'][1:4])
    preflight = receipt['preflight']
    assert preflight['role'] == role
    assert Path(preflight['details_file']) == producer_path
    assert preflight['details_sha256'] == sha(producer_path)
    assert preflight['files'][str(path.resolve())] == compressed_sha
    assert preflight['files'][str(producer_path.resolve())] == sha(producer_path)
    details = read(producer_path)
    assert details['role'] == role
    matches = [item for item in details['activity'] if item['job'] == job]
    assert len(matches) == 1
    producer = matches[0]
    assert Path(producer['common_cell_csv']) == path and producer['common_cell_csv_sha256'] == compressed_sha
    cursor, producer_rows = CSV_FIRST_FRAME, 0
    for chunk in producer['chunks']:
        begin, end = chunk['begin'], chunk['end']
        assert type(begin) is int and type(end) is int and 0 < end - begin <= 64
        if end <= CSV_FIRST_FRAME:
            continue
        start = max(begin, CSV_FIRST_FRAME)
        assert start == cursor and end <= CSV_END_FRAME, ('Producer chunk coverage mismatch', path)
        producer_rows += end - start; cursor = end
    assert cursor == CSV_END_FRAME and producer_rows == rows
    assert producer['required_scalar_pairs'] == required_count
    return {'decompressed_bytes': total, 'decompressed_sha256': hasher.hexdigest(),
        'UTF8_valid_no_NUL': True, 'CSV_header': header, 'CSV_data_rows': rows,
        'CSV_first_frame': CSV_FIRST_FRAME, 'CSV_end_frame_exclusive': CSV_END_FRAME,
        'CSV_required_scalar_pairs': required_count, 'CSV_all_rows_match_frozen_structure': True,
        'gzip_stream_CRC_verified': True, 'producer_receipt': str(producer_path),
        'producer_receipt_sha256': sha(producer_path), 'producer_role_receipt': str(receipt_path),
        'producer_role_receipt_sha256': sha(receipt_path), 'source_freeze_sha256': SOURCE_FREEZE_SHA,
        'producer_chunk_coverage_equals_data_rows': True,
        'producer_required_scalar_pairs_equals_flag_count': True,
        'gzip_header': {'fixed_header_hex': fixed.hex(), 'flags': flags,
            'mtime_unix': mtime, 'original_filename': bytes(filename).decode('ascii'),
            'xfl': xfl, 'OS': system},
        'original_gzip_metadata_preserved_not_required_deterministic': True,
        'exact_original_gzip_bytes_selected_separately': True, 'no_semantic_reencoding': True,
        'no_scientific_pass_flag_required_or_reclassified': True}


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
    for base, directories, files in os.walk(V17, followlinks=False):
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
    relative = path.relative_to(V17)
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
                if reason == 'local_only_full_manufacturer_page':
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
    assert value['source_freeze_sha256'] == SOURCE_FREEZE_SHA
    partial = value['preserved_partial_archive_manifest']
    partial_path = SOURCE / safe_relative(partial['repo_relative_path'])
    assert partial_path == OUT / 'ARCHIVE-MANIFEST.json'
    assert partial_path.is_file() and not partial_path.is_symlink()
    assert digest(partial_path) == (partial['bytes'], partial['sha256'])
    bindings = value['receipt_bindings']
    completed = value['completed_studies']
    assert set(bindings) >= REQUIRED_RECEIPT_KEYS and set(completed) >= REQUIRED_RECEIPT_KEYS
    for name in REQUIRED_RECEIPT_KEYS:
        bound = safe_relative(bindings[name])
        bound.relative_to(PREFIX)
        assert safe_relative(completed[name]['repo_relative_receipt']) == bound, name
    for name, record in completed.items():
        receipt = SOURCE / safe_relative(record['repo_relative_receipt'])
        receipt.relative_to(V17)
        assert receipt.is_file() and not receipt.is_symlink() and sha(receipt) == record['sha256'], (name, receipt)
    assert (V17 / 'README.md').is_file() and sha(V17 / 'README.md') == value['v17_readme_sha256']
    # Root binds completion, not a scientific success condition. In particular,
    # reference causal failure and an optional H1 branch that was never run do
    # not discard evidence or require a nonexistent optional receipt/key.
    for relative, expected in value.get('live_documentation', {}).items():
        p = safe_relative(relative)
        assert not protected(str(p)), 'Runtime changes are outside evidence closeout'
        assert (p.suffix.lower() in TEXT_SUFFIXES or p.name in TEXT_NAMES), p
        assert sha(TARGET / p) == expected
    return value
