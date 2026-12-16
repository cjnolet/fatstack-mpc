#!/usr/bin/env python3
"""Prepare a contextual revisit of per-callback Color phase; no DSP execution."""
import difflib
import hashlib
import json
from pathlib import Path
import shutil
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
BASE = OUT.parents[2]
V11 = BASE/'measurements/refinement-v11-2026-12-15/color-own-wake'
DATA = Path('/Users/cnolet/Documents/New project 2/FATSTACK-three-knob-benchmark-20261215-01a27bbe')
CANONICAL = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
OLD = BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
RAW_SHA = '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
NATIVE_SHA = '4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def read(p):
    return json.loads(Path(p).read_text())


def dump(p, x):
    with Path(p).open('x') as f:
        f.write(json.dumps(x, indent=2, allow_nan=False)+'\n')


def inventory(p):
    return {str(q): sha(q) for q in sorted(Path(p).rglob('*')) if q.is_file()}


def verify(files):
    for p, h in files.items():
        assert sha(p) == h, p


def prepare():
    assert not (OUT/'RECORDS.json').exists() and not (OUT/'renders').exists()
    assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp') == sha(OLD/'model.cpp') == RAW_SHA
    assert sha(OLD/'render.dylib') == NATIVE_SHA
    s = (OLD/'model.cpp').read_text()
    assert s.count('frameCount&31u') == 2
    candidate = s.replace('frameCount&31u', 'unsigned(offset+n)&31u')
    snap = OUT/'source209'
    snap.mkdir()
    for name in ['model.cpp', 'bridge.cpp', 'FastApproxMath.h', 'FloatGainMapping.h', 'LICENSE']:
        shutil.copy2(OLD/name, snap/name)
    shutil.copytree(OLD/'framework', snap/'framework')
    commands = {}
    for name, text in [('refactor', s), ('callback-phase', candidate)]:
        folder = OUT/'models'/name
        folder.mkdir(parents=True)
        (folder/'model.cpp').write_text(text)
        shutil.copy2(OLD/'bridge.cpp', folder/'bridge.cpp')
        commands[name] = ['/usr/bin/clang++', '-std=c++17', '-O3', '-fno-fast-math',
            '-ffp-contract=off', '-dynamiclib', '-isysroot', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk',
            '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
            '-I', str(snap), '-I', str(snap/'framework'), str(folder/'bridge.cpp'),
            '-o', str(folder/'render.dylib')]
    assert sha(OUT/'models/refactor/model.cpp') == RAW_SHA
    (OUT/'SOURCE-DIFF.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),
        candidate.splitlines(True), fromfile='canonical209', tofile='callback-phase')))
    shutil.copy2(V11/'RECORDS.json', OUT/'RECORDS.json')
    records = read(OUT/'RECORDS.json')
    assert records['count'] == 822 and records['holdout_selected'] == 0
    assert {r['family'] for r in records['records']} == {'grid', 'automation'}
    source_run = (V11/'run.py').read_text()
    shutil.copy2(V11/'run.py', OUT/'SOURCE-run-v11.py')
    (OUT/'run.py').write_text(source_run.replace('own-wake', 'callback-phase'))
    dump(OUT/'BUILD-COMMANDS.json', {'commands': commands, 'no_build_executed': True,
        'baseline_library': str(OLD/'render.dylib'), 'baseline_library_sha256': NATIVE_SHA})
    old_protocol = read(V11/'PROTOCOL.json')
    dump(OUT/'PROTOCOL.json', {
        'status': 'PREPARED_ONLY_NO_BUILD_OR_AUDIO',
        'hypothesis': 'ONLY Color target-update and interpolation phase changes from global frameCount mod32 to sample offset within each actual process callback mod32. Coefficient start/end state persists across callbacks.',
        'diff': 'Exactly two frameCount&31u tokens become unsigned(offset+n)&31u; no other canonical DSP text changes.',
        'prior': 'Contextual revisit, not novel math. research_sample_color_schedule.py compared precisely this clock in an older96k Color-only/C0-proxy prototype; per-host full RMS was slightly worse on all3 odd-event DF1double probes. New question is complete current209 behavior under44.1k delayed rapid callbacks and joint controls.',
        'control_model': 'refactor label retained by verified v11 executor, but this library contains byte-identical canonical209 source, not a scheduling refactor.',
        'unchanged': ['All sample/control arithmetic, double Color targets/audio and absolute interpolation',
            'Original raw first-activation snap', 'All other clocks and states, HP ownwake, scalar/compressor/limiter graph',
            'Public IDs/ranges, Gain inverse, accepted H2 bridge and lifecycle', 'All822 retained inputs/settings/events and complete raw stereo scoring'],
        'selection': old_protocol['selection'], 'primary': old_protocol['primary'],
        'baseline_gate': 'Freshly compiled canonical209 and pinned native209 must each match all822 retained actual H2 golden recordings exactly before candidate output.',
        'candidate_gates': old_protocol['candidate_gates'],
        'metrics': old_protocol['metrics'], 'phase_diagnostics': old_protocol['phase_diagnostics'],
        'retention': old_protocol['data_retention'],
        'stop': 'Retain all failures/ties; no clock variants, parameter changes or gate adjustment after outputs. Any pass is an existing-data selection result requiring independent validation.',
        'excluded': ['32 off-grid benchmark settings', 'reserved C.067 dense recordings', 'new reference outputs', 'production/Git/UI/device changes']})
    print('Prepared two-token phase candidate, unchanged source control and822-case executor; no DSP load.')


def freeze():
    assert not (OUT/'FROZEN-BEFORE-BUILD.json').exists()
    assert not (OUT/'renders').exists()
    assert not list((OUT/'models').glob('*/render.dylib'))
    files = inventory(OUT)
    deps = [CANONICAL/'plugins/Fatstack/src/Fatstack.cpp', OLD/'render.dylib',
            V11/'BASELINE-REFACTOR-PARITY.json', V11/'FINAL-RECEIPT.json',
            CANONICAL/'tools/research_sample_color_schedule.py',
            BASE/'measurements/sample-accuracy-2026-12-14/color-schedule/results.json',
            DATA/'RESULTS.json', DATA/'OUTPUT-HASHES.json']
    for p in deps:
        files[str(p)] = sha(p)
    for r in read(OUT/'RECORDS.json')['records']:
        for key in ['input', 'golden', 'reference']:
            files[r[key]] = sha(r[key])
        for p in r['manifests'].values():
            files[p] = sha(p)
        assert files[r['golden']] == r['golden_sha256']
        assert files[r['reference']] == r['reference_sha256']
    dump(OUT/'FROZEN-BEFORE-BUILD.json', {'records': 822, 'holdout_records': 0,
        'canonical_source_sha256': RAW_SHA, 'files': files,
        'review': 'Contextual revisit; earlier unfavorable clock evidence retained. Fixed822 conditions and five strict gates, no retune.',
        'root_GO_required': 'ROOT-GO.json binding frozen_before_build_sha256 with stages build/parity/variant.',
        'no_library_build_load_or_audio': True})
    print(sha(OUT/'FROZEN-BEFORE-BUILD.json'))


if __name__ == '__main__':
    assert len(sys.argv) == 2 and sys.argv[1] in ['prepare', 'freeze']
    globals()[sys.argv[1]]()
