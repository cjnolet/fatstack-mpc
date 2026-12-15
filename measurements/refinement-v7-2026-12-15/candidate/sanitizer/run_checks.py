#!/usr/bin/env python3
"""Frozen metadata-207 actual-source sanitizer replay using unchanged v6 bodies."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
CANDIDATE = ROOT.parent / 'Fatstack-v027.cpp'
EXPECTED = 'ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
HEADER = PROJECT / 'plugins/Fatstack/src/FastApproxMath.h'
HEADER_HASH = '045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def imported(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    assert sha(CANDIDATE) == EXPECTED
    assert sha(HEADER) == HEADER_HASH
    lock = ROOT.parent / 'MODEL-LOCK.json'
    assert json.loads(lock.read_text())['source_sha256'] == EXPECTED
    paths = {
        'candidate': CANDIDATE, 'header': HEADER, 'model_lock': lock,
        'established_harness': PROJECT / 'tools/test_model_v2.py',
        'prior_edge_harness': PROJECT / 'measurements/refinement-v5-2026-12-15/native-candidate/run_checks.py',
        'v6_wake_fixture_harness': PROJECT / 'measurements/refinement-v6-2026-12-15/candidate/sanitizer/run_checks.py',
        'driver': Path(__file__),
    }
    pinned = {key: {'path': str(path), 'sha256': sha(path)} for key, path in paths.items()}
    established = imported(paths['established_harness'], 'v7_established')
    edges = imported(paths['prior_edge_harness'], 'v7_edges')
    v6 = imported(paths['v6_wake_fixture_harness'], 'v7_wake_fixtures')
    destination = ROOT / 'results'
    destination.mkdir(exist_ok=False)
    source = destination / 'Fatstack.cpp'
    source.write_bytes(CANDIDATE.read_bytes())
    (destination / 'FastApproxMath.h').write_bytes(HEADER.read_bytes())
    (destination / 'MODEL-LOCK.json').write_bytes(lock.read_bytes())
    fixture_rows = v6.fixtures()
    fixture_records = []
    for row in fixture_rows:
        assert row['input'].is_file() and row['reference'].is_file()
        fixture_records.append({
            **{key: str(value) if isinstance(value, Path) else value for key, value in row.items()},
            'input_sha256': sha(row['input']), 'reference_sha256': sha(row['reference']),
        })
    assert len(fixture_records) == 32
    dump(destination / 'FIXTURES.json', fixture_records)
    rows = ',\n'.join('{' + ','.join([
        json.dumps(str(row['input'])), json.dumps(str(row['reference'])),
        str(row['block']), str(row['warmup']), repr(row['tolerance'])]) + '}' for row in fixture_rows)
    anchor = '  std::cout<<std::setprecision(16)<<'
    assert established.CPP.count(anchor) == 1
    extended = established.CPP.replace('int main() {', v6.HELPERS + '\nint main() {')
    extended = extended.replace(anchor, edges.EDGE_CPP + '\n' + v6.WAKE_CPP.replace('FIXTURE_ROWS', rows) + '\n' + anchor)
    sdk = PROJECT.parent / 'mpc-plugin-builder-sdk'
    common = [
        'clang++', '-std=c++17', '-g', '-ffp-contract=off', '-fno-fast-math',
        '-fno-omit-frame-pointer', '-fsanitize=address,undefined', '-fno-sanitize-recover=all',
        '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
        '-I', str(sdk / 'framework'),
    ]
    dump(destination / 'DECLARATION.json', {
        'purpose': 'Replay unchanged established/v6 native runtime assertions against frozen metadata207 actual source.',
        'pinned_files_before_compile': pinned,
        'compile_common': common,
        'established_coverage': '3,726,800 stress sample checks and304,920 alias comparisons atO1 andO3; complete unchanged table, nonfinite, reset, gain-settling assertions.',
        'extended_coverage': 'Unchanged44rate/I-O edge matrix, canaries, null zero-frame calls, own-wake/idle contracts and32 frozen public-audio fixtures from v6.',
        'body_reuse': {'baseline': 'established.CPP unchanged',
                       'extension': 'prior.EDGE_CPP plusv6.HELPERS/v6.WAKE_CPP unchanged, onlyfixture path literals substituted'},
        'scope': 'Actual source snapshot only. No candidate/root product, SDK, UI, Git, device or reference-plugin writes.',
    })
    env = os.environ.copy()
    env['ASAN_OPTIONS'] = 'detect_leaks=0:halt_on_error=1:abort_on_error=1'
    env['UBSAN_OPTIONS'] = 'halt_on_error=1:print_stacktrace=1'
    reports = {}
    for name, body, optimization in [('baseline', established.CPP, '-O1'), ('edge-and-own-wake', extended, '-O3')]:
        cpp, exe = destination / (name + '.cpp'), destination / name
        cpp.write_text(body.replace('FATSTACK_SOURCE_PATH', str(source)))
        command = [*common, optimization, str(cpp), '-o', str(exe)]
        result = subprocess.run(command, text=True, capture_output=True)
        (destination / (name + '-compile.log')).write_text(result.stdout + result.stderr)
        dump(destination / (name + '-compile.json'), {'command': command, 'returncode': result.returncode})
        result.check_returncode()
        result = subprocess.run([str(exe)], text=True, capture_output=True, env=env)
        (destination / (name + '.stdout.log')).write_text(result.stdout)
        (destination / (name + '.stderr.log')).write_text(result.stderr)
        dump(destination / (name + '-run.json'), {
            'returncode': result.returncode, 'ASAN_OPTIONS': env['ASAN_OPTIONS'], 'UBSAN_OPTIONS': env['UBSAN_OPTIONS']})
        result.check_returncode()
        report = json.loads(result.stdout)
        report.update(source_sha256=sha(source), header_sha256=sha(destination / 'FastApproxMath.h'),
                      harness_sha256=sha(cpp), binary_sha256=sha(exe), optimization=optimization)
        for line in result.stderr.splitlines():
            if line.startswith('EDGE_JSON '):
                report['edge'] = json.loads(line[10:])
            elif line.startswith('WAKE_JSON '):
                report['own_wake_and_fixtures'] = json.loads(line[10:])
            elif line:
                raise RuntimeError('Unexpected sanitizer stderr: ' + line)
        dump(destination / (name + '-report.json'), report)
        reports[name] = report
        print(name, json.dumps(report), flush=True)
    for key, record in pinned.items():
        assert sha(paths[key]) == record['sha256'], key
    for row, record in zip(fixture_rows, fixture_records):
        assert sha(row['input']) == record['input_sha256']
        assert sha(row['reference']) == record['reference_sha256']
    dump(destination / 'SUMMARY.json', {
        'status': 'PASS', 'source_sha256': EXPECTED, 'header_sha256': HEADER_HASH,
        'all_pinned_originals_and_fixtures_unchanged': True, 'reports': reports,
        'limitation': 'macOS ASan leak detection disabled; address/undefined checks active with recovery disabled.',
    })


if __name__ == '__main__':
    main()
