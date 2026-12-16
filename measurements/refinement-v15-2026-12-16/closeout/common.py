"""Shared V15 closeout helpers. No Git mutation, DSP load or experiment work."""
from collections import Counter
import codecs
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import subprocess

OUT = Path(__file__).resolve().parent
V15 = OUT.parent
SOURCE = V15.parents[1]
TARGET = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
PREFIX = Path('measurements/refinement-v15-2026-12-16')
BASE = '9d4eb9c531ce8bffb8792ae0085941b860bc9051'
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
    'ARCHIVE-MANIFEST.json', 'FORMAT-EXCEPTIONS.json', 'FINALIZATION-VERIFICATION.json',
    'COPY-RECEIPT.json', 'STAGED-BLOB-VERIFICATION.json'}
SCIENTIFIC_CSV_HEADER = ['frequency_Hz', 'magnitude', 'phase_radians_unwrapped',
    'phase_defined', 'phase_segment', 'group_delay_samples', 'group_delay_defined']


def scientific_csv_gzip_path(relative, completed=True):
    parts = Path(relative).parts
    directory = 'analysis-complete' if completed else 'analysis'
    return (len(parts) == 6 and parts[:2] == ('latency-check', directory)
        and parts[2] in {'native-h2', 'native-candidate', 'h2-arm64', 'reference'}
        and re.fullmatch(r'(warm|cold)-(44100|48000|96000)-b(64|127|128)', parts[3]) is not None
        and parts[4] in {'C000', 'C0250', 'C1000'}
        and parts[5] == 'frequency-phase-group-delay.csv.gz')


def scientific_csv_gzip_record(path):
    """Validate only this frozen runner's exact gzip/CSV format; never rewrite it."""
    assert scientific_csv_gzip_path(Path(path).relative_to(V15)), path
    before = Path(path).stat()
    with Path(path).open('rb') as stream:
        fixed = stream.read(10)
        assert len(fixed) == 10
        magic1, magic2, method, flags, mtime, xfl, system = struct.unpack('<BBBBIBB', fixed)
        # gzip.open(...,compresslevel=3) keeps its original timestamp/filename.
        # These are observed metadata, NOT a deterministic encoding claim.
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
        assert bytes(filename) == b'frequency-phase-group-delay.csv', path
    hasher, total, rows = hashlib.sha256(), 0, 0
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
            else:
                assert len(row) == len(SCIENTIFIC_CSV_HEADER) and row[0] and row[1], path
                assert row[3] in {'True', 'False'} and row[6] in {'True', 'False'}, path
                assert bool(row[2]) == bool(row[4]) == (row[3] == 'True'), path
                assert bool(row[5]) == (row[6] == 'True'), path
                assert row[6] != 'True' or row[3] == 'True', path
                rows += 1
    assert decoder.decode(b'', final=True) == '' and header is not None and rows > 0
    after = Path(path).stat()
    assert (before.st_size, before.st_mtime_ns, before.st_ino) == (after.st_size, after.st_mtime_ns, after.st_ino)
    return {'decompressed_bytes': total, 'decompressed_sha256': hasher.hexdigest(),
        'UTF8_valid_no_NUL': True, 'CSV_header': header, 'CSV_data_rows': rows,
        'CSV_all_rows_match_frozen_structure': True, 'gzip_stream_CRC_verified': True,
        'gzip_header': {'fixed_header_hex': fixed.hex(), 'flags': flags,
            'mtime_unix': mtime, 'original_filename': bytes(filename).decode('ascii'),
            'xfl': xfl, 'OS': system},
        'original_gzip_metadata_preserved_not_required_deterministic': True,
        'exact_original_gzip_bytes_selected_separately': True, 'no_semantic_reencoding': True}


def digest(path):
    h, total = hashlib.sha256(), 0
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(CHUNK), b''):
            h.update(block); total += len(block)
    return total, h.hexdigest()


def sha(path):
    return digest(path)[1]


def read(path):
    return json.loads(Path(path).read_text())


def json_bytes(value):
    return (json.dumps(value, indent=2, allow_nan=False) + '\n').encode('utf-8')


def create(path, value):
    path = Path(path)
    data = json_bytes(value)
    if path.parent == OUT and path.name in GENERATED_CONTROL:
        assert len(data) <= THRESHOLD, ('Control exceeds2MiB before opening output', path, len(data))
    with path.open('xb') as stream:
        stream.write(data)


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
    for base, directories, files in os.walk(V15, followlinks=False):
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
    relative = path.relative_to(V15)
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
    if scientific_csv_gzip_path(relative, completed=False):
        return 'partial_timed_out_scientific_csv_local_only'
    if path.suffix.lower() in BINARY_SUFFIXES:
        return 'audio_binary_array_image_or_preexisting_compressed_file'
    text = utf8_text(path)
    if path.suffix.lower() in TEXT_SUFFIXES or path.name in TEXT_NAMES:
        assert text, ('Declared text contains NUL or invalid UTF-8', path)
        return 'source_or_text'
    return 'other_utf8_text' if text else 'unrecognized_binary'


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
                if reason in {'local_only_full_manufacturer_page', 'partial_timed_out_scientific_csv_local_only'}:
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
    assert set(value['completed_studies']) >= {
        'broad-checks', 'exact-color-tdf2', 'latency-check', 'color-mechanism-review'}
    for name, record in value['completed_studies'].items():
        receipt = SOURCE / safe_relative(record['repo_relative_receipt'])
        receipt.relative_to(V15)
        assert receipt.is_file() and sha(receipt) == record['sha256'], (name, receipt)
    assert (V15 / 'README.md').is_file() and sha(V15 / 'README.md') == value['v15_readme_sha256']
    for relative, expected in value.get('live_documentation', {}).items():
        p = safe_relative(relative)
        assert not protected(str(p)), 'Runtime changes are outside evidence closeout'
        assert (p.suffix.lower() in TEXT_SUFFIXES or p.name in TEXT_NAMES), p
        assert sha(TARGET / p) == expected
    return value
