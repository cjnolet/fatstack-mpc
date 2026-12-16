#!/usr/bin/env python3
"""Twelve predeclared public scalar operation orders; no audio or plugin render."""
import ctypes
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
V10 = OUT.parent
BASE = OUT.parents[2]
STARTUP = V10 / 'startup-planning'
ACTIVE = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK/plugins/Fatstack/src')
VARIANTS = [f'L{l}E{e}' for l in range(4) for e in range(3)]
TARGET = 'current_literal/current_double_Gain'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def dump(name, obj):
    with (OUT / name).open('x') as stream:
        stream.write(json.dumps(obj, indent=2, allow_nan=False) + '\n')


def word(x):
    return int(np.float32(x).view(np.uint32))


def floating(u):
    return float(np.uint32(u).view(np.float32))


def enumerate_words(bounds):
    low, high = bounds
    assert 0 <= low <= high and np.isfinite(high)
    unity = low <= 1.
    words = []
    if high > 1:
        first, last = word(max(low, 1.)), word(high)
        assert 0 <= last - first < 16, (low, high, first, last)
        words = list(range(first, last + 1))
    assert unity or words
    return unity, words


def freeze():
    assert not (OUT / 'FROZEN-BEFORE-BUILD.json').exists()
    shutil.copyfile(ACTIVE / 'FastApproxMath.h', OUT / 'FastApproxMath.h')
    original = STARTUP / 'BOUNDS-V2-RESULTS.json'
    data = read(original)
    points = [p for p in data['points'] if p['hypothesis'] == TARGET]
    assert len(points) == 16332
    unique = set()
    for p in points:
        unity, words = enumerate_words(p['ratio_model_bounds'])
        p['include_unity_branch'] = unity
        p['ratio_float_words'] = words
        unique.update(words)
    dump('POINTS-INPUT.json', {'scope': 'Unchanged existing scalar observation/envelope bounds, selected current_literal/current_double_Gain only.',
        'original_results_sha256': sha(original), 'points': points,
        'ratio_words_unique': sorted(unique), 'variants': VARIANTS})
    declaration = {
        'status': 'BEFORE_COMPILE_OR_ANY_NEW_FUNCTION_OUTPUT',
        'purpose': 'Post-observation bounded operation-order identification, not source selection/promotion or unseen validation.',
        'fixed': 'Existing detector/envelope/threshold/normalization/Gain and ratio bounds. Only public compressor pow internals are evaluated; no Gain helper or production source changed.',
        'variants': VARIANTS,
        'log_orders': {
            'L0': 'fma(m,-a,y-A)-b/(m+c); current accepted log graph',
            'L1': '((y-A)-a*m)-b/(m+c); float multiply/subtract, fully unfused',
            'L2': 'fma(m,-a,(y-A)-b/(m+c)); rational first, explicit float subtraction then FMA',
            'L3': '(y-A)-(a*m+b/(m+c)); float multiply and sum, fully unfused'},
        'exp_orders': {
            'E0': 'fma(z,-D,p+C)+B/(A-z); current curve-first FMA',
            'E1': 'fma(z,-D,(p+C)+B/(A-z)); source-order rational-first FMA',
            'E2': '((p+C)+B/(A-z))-D*z; source-order fully unfused'},
        'precision': 'All named/intermediate values are float, std::fma(float,float,float) explicit, -ffp-contract=off and -fno-fast-math. Current float exponent product -.9f*log retained. Bit decoding, clipping, offset and encoding unchanged.',
        'constants': 'Exact existing public/owned float literals and BSD notices in copied FastApproxMath.h; no fitted/arbitrary constants.',
        'points': {'all_selected_existing_points': len(points), 'hypothesis': TARGET,
                   'roles': ['h2-arm64', 'reference'], 'levels': ['full', 'half'],
                   'unique_ratio_float_words': len(unique),
                   'maximum_enumerated_ratio_words_per_point': max(len(p['ratio_float_words']) for p in points)},
        'enumeration': 'Original bounds method: include1 if low<=1; for high>1 enumerate every positive float word from float(max(low,1)) through float(high), inclusive. Fewer than17 words; no sampled interior omission.',
        'compatibility': 'Necessary min/max overlap with each R_observation_bounds exactly reproduces original flag definition. Also retain exact enumerated-gain-word intersection and every output word; do not bridge discrete gaps silently.',
        'controls': ['Every L0E0 scalar output equals current C++ FastApproxMath::pow and existing Python fast_pow for every unique input word.',
                     'L0E0 model gain bounds and necessary compatibility flags equal every saved selected point.',
                     'Current own-H2 L0E0 has no necessary failures; preserve every alternative own-H2 failure and reference regression.'],
        'report': 'All12 variants, every point/output-word set, full/half and own/reference summaries, every new failure and closure relative to L0E0. No source/audio candidate follows without substantial closure and separate root GO.',
        'limitations': 'Conditional necessary scalar bounds in one reused startup pair. Full/half are paired amplitude controls; variants are not independently validated models. Primary raw audio scores remain unchanged.',
        'root_exact_variant_set_message': '4logs x3exps explicitly coordinated before source freeze.'}
    dump('DECLARATION.json', declaration)
    files = [Path(__file__), OUT / 'scalar.cpp', OUT / 'FastApproxMath.h', OUT / 'DECLARATION.json', OUT / 'POINTS-INPUT.json',
             original, STARTUP / 'BOUNDS-V2-FROZEN-BEFORE.json', STARTUP / 'bounded_identification_v2.py', OUT / 'PREPARATION-ATTEMPTS.json',
             ACTIVE / 'FastApproxMath.h', ACTIVE / 'Fatstack.cpp', ACTIVE / 'FloatGainMapping.h']
    command = ['/usr/bin/clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-fno-fast-math', '-DNDEBUG',
               '-arch', 'arm64', '-mmacosx-version-min=11.0', '-fvisibility=hidden', '-shared', '-dynamiclib',
               '-isysroot', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk',
               '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
               str(OUT / 'scalar.cpp'), '-o', str(OUT / 'scalar.dylib')]
    dump('FROZEN-BEFORE-BUILD.json', {'status': 'BEFORE_PUBLIC_SCALAR_HELPER_BUILD_OR_OUTPUT',
        'files': {str(p): sha(p) for p in files}, 'command': command,
        'compiler': subprocess.check_output(['/usr/bin/clang++', '--version'], text=True),
        'no_audio_or_plugin_model': True, 'production_and_existing_Color_corpus_unchanged': True})
    print(json.dumps(declaration['points'], indent=2))
    print('freeze_sha256', sha(OUT / 'FROZEN-BEFORE-BUILD.json'))


def check():
    data = read(OUT / 'FROZEN-BEFORE-BUILD.json')
    for p, digest in data['files'].items():
        assert sha(p) == digest, p
    return data


def build():
    frozen = check()
    assert not (OUT / 'scalar.dylib').exists()
    result = subprocess.run(frozen['command'], capture_output=True, text=True)
    with (OUT / 'compile.log').open('x') as stream:
        stream.write(result.stdout + result.stderr)
    receipt = {'source_freeze_sha256': sha(OUT / 'FROZEN-BEFORE-BUILD.json'),
               'returncode': result.returncode, 'command': frozen['command'], 'compile_log_sha256': sha(OUT / 'compile.log')}
    if result.returncode:
        dump('BUILD-FAILURE.json', receipt)
        raise RuntimeError(result.stderr)
    receipt['library_sha256'] = sha(OUT / 'scalar.dylib')
    check()
    dump('COMPILED-BEFORE-OUTPUT.json', receipt)
    print(json.dumps(receipt, indent=2))


def evaluate():
    check()
    receipt = read(OUT / 'COMPILED-BEFORE-OUTPUT.json')
    assert receipt['library_sha256'] == sha(OUT / 'scalar.dylib')
    data = read(OUT / 'POINTS-INPUT.json')
    words = np.ascontiguousarray(data['ratio_words_unique'], dtype=np.uint32)
    output = np.full((len(words), 12), 0xffffffff, np.uint32)
    positive = np.full(len(words), 0xffffffff, np.uint32)
    api = ctypes.CDLL(str(OUT / 'scalar.dylib')).evaluate
    pointer = np.ctypeslib.ndpointer(dtype=np.uint32, flags='C_CONTIGUOUS')
    api.argtypes = [ctypes.c_size_t, pointer, pointer, pointer]
    api.restype = None
    api(len(words), words, output, positive)
    assert np.isfinite(output.view(np.float32)).all() and np.all(output.view(np.float32) > 0)
    spec = importlib.util.spec_from_file_location('frozen_startup_bounds_v2', STARTUP / 'bounded_identification_v2.py')
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    python = old.fast_pow(words.view(np.float32)).view(np.uint32)
    assert np.array_equal(output[:, 0], positive)
    assert np.array_equal(output[:, 0], python)
    lookup = {int(w): output[n].tolist() for n, w in enumerate(words)}
    dump('RATIO-EVALUATIONS.json', {'variants': VARIANTS,
        'rows': [{'ratio_word': int(w), 'output_gain_words': lookup[int(w)]} for w in words],
        'all_L0E0_equal_Cpp_current_and_Python_current': True})
    summaries = []
    point_results = []
    counts = {(variant, level, role): {'eligible': 0, 'necessary_compatible': 0, 'discrete_compatible': 0,
                'new_necessary_failures': [], 'closed_baseline_failures': [], 'all_necessary_failures': []}
              for variant in VARIANTS for level in ['full', 'half'] for role in ['h2-arm64', 'reference']}
    for p in data['points']:
        point = {key: p[key] for key in ['level', 'role', 'live_frame', 'R_observation_bounds', 'ratio_model_bounds']}
        point['variants'] = {}
        rlo, rhi = p['R_observation_bounds']
        for v, variant in enumerate(VARIANTS):
            gains = {0x3f800000} if p['include_unity_branch'] else set()
            gains.update(lookup[u][v] for u in p['ratio_float_words'])
            ordered = sorted(gains)
            minimum, maximum = floating(ordered[0]), floating(ordered[-1])
            necessary = maximum >= rlo and minimum <= rhi
            discrete = any(rlo <= floating(u) <= rhi for u in ordered)
            if v == 0:
                assert necessary is p['compatible'], (p['level'], p['role'], p['live_frame'])
                assert [minimum, maximum] == p['gain_model_bounds']
            stats = counts[variant, p['level'], p['role']]
            stats['eligible'] += 1
            stats['necessary_compatible'] += necessary
            stats['discrete_compatible'] += discrete
            if not necessary:
                stats['all_necessary_failures'].append(p['live_frame'])
            if p['compatible'] and not necessary:
                stats['new_necessary_failures'].append(p['live_frame'])
            if not p['compatible'] and necessary:
                stats['closed_baseline_failures'].append(p['live_frame'])
            point['variants'][variant] = {'output_gain_words': ordered,
                'necessary_minmax_compatible': necessary, 'exact_enumerated_word_compatible': discrete,
                'new_failure_vs_L0E0': p['compatible'] and not necessary,
                'closes_L0E0_failure': not p['compatible'] and necessary}
        point_results.append(point)
    for (variant, level, role), stats in counts.items():
        if variant == 'L0E0' and role == 'h2-arm64':
            assert not stats['all_necessary_failures']
        summaries.append({'variant': variant, 'level': level, 'role': role} | stats)
    check()
    dump('RESULTS.json', {'status': 'BOUNDED_EXISTING_SCALAR_IDENTIFICATION_ONLY_NO_CANDIDATE',
        'source_freeze_sha256': sha(OUT / 'FROZEN-BEFORE-BUILD.json'),
        'compiled_receipt_sha256': sha(OUT / 'COMPILED-BEFORE-OUTPUT.json'),
        'ratio_evaluations_sha256': sha(OUT / 'RATIO-EVALUATIONS.json'),
        'controls': {'all_L0E0_equal_Cpp_header_and_Python': True,
                     'all16332_saved_model_gain_bounds_and_compatibility_flags_reproduced': True,
                     'current_own_H2_no_necessary_failures': True},
        'summaries': summaries, 'points': point_results,
        'interpretation': 'Min/max overlap is necessary only; exact enumerated gain-word intersection is separately retained. No primary waveform scores altered; no source/audio model selected.'})
    for row in summaries:
        print(row['variant'], row['level'], row['role'], row['necessary_compatible'], '/', row['eligible'],
              'newfails', len(row['new_necessary_failures']), 'closed', len(row['closed_baseline_failures']),
              'discrete', row['discrete_compatible'])
    print('results_sha256', sha(OUT / 'RESULTS.json'))


if __name__ == '__main__':
    {'freeze': freeze, 'build': build, 'evaluate': evaluate}[sys.argv[1]]()
