#!/usr/bin/env python3
"""Frozen differing-mantissa witnesses for common scalar precision constraints."""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import ctypes
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
HOST = ROOT / 'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
PLUGIN = ROOT / 'dist/0.2.7/FATSTACK.vst3'
REFERENCE = Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
SOURCE_SHA = 'ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
RATE, FRAMES, BLOCK = 96000, 96017, 64
FAT_EVENT, KEY_UP, KEY_RELEASE = 24000, 48000, 72000
PROBES = ('w9', 'w11', 'w13')
CASES = ({'name': 'F0', 'initial_fatness': 0., 'event': -1},
         {'name': 'F100', 'initial_fatness': 1., 'event': -1},
         {'name': 'F0_to100', 'initial_fatness': 0., 'event': FAT_EVENT})
MODELS = (
    {'id': 0, 'name': 'wide_scalar_final_round',
     'base': 'round32(X*B*L*C), latentXreal', 'compressed': 'round32(X*D*R*L*C)',
     'note': 'Outward-conservative finalfloat cells; fixedgamma16 double-operation allowance on each scalar path. NofloatX assumption.'},
    {'id': 1, 'name': 'rounded_comp_combined_normalization',
     'base': 'round32(round32(X*B)*(doubleL*doubleC)), latentXfloat',
     'compressed': 'round32(round32(round32(X*D)*R)*(doubleL*doubleC))'},
    {'id': 2, 'name': 'rounded_comp_split_pre_post',
     'base': 'round32(round32(round32(X*B)*L)*C), latentXfloat',
     'compressed': 'round32(round32(round32(round32(X*D)*R)*L)*C)'},
    {'id': 3, 'name': 'reduction_after_linear_shaper',
     'base': 'round32(round32(round32(X*B)*L)*C), latentXfloat',
     'compressed': 'round32(round32(round32(round32(X*D)*L)*C)*R)'},
)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def word(value):
    return int(np.asarray(value, dtype=np.float32).view(np.uint32))


def real(bits):
    return struct.unpack('<f', struct.pack('<I', int(bits)))[0]


def metrics(a, b):
    difference = a.astype(np.float64) - b.astype(np.float64)
    return {'max_abs_error_fs': float(np.max(abs(difference))),
            'rmse_fs': float(np.sqrt(np.mean(difference * difference))),
            'channel_samples': a.size, 'literal_equal_samples': int(np.count_nonzero(a.view(np.uint32) == b.view(np.uint32))),
            'passes_1e_minus6': bool(np.max(abs(difference)) <= 1e-6)}


def library():
    lib = ctypes.CDLL(str(OUT / 'scalar_constraints.dylib'))
    u32 = np.ctypeslib.ndpointer(dtype=np.uint32, flags='C_CONTIGUOUS')
    f32 = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    lib.single.argtypes = [ctypes.c_int, ctypes.c_float, ctypes.c_float, ctypes.c_float, u32]
    lib.makeups.argtypes = [ctypes.c_size_t, ctypes.c_int, ctypes.c_float, f32, f32]
    return lib


def single(lib, model, base, compressed, makeup):
    output = np.zeros(131, dtype=np.uint32)
    lib.single(model, float(base), float(compressed), float(makeup), output)
    ranges = [(int(output[3 + 2 * k]), int(output[4 + 2 * k])) for k in range(int(output[2]))]
    return {'status': 'Complete' if output[0] == 0 else 'Unsupported latent-preimage capacity',
            'latent_X_word_count': None if output[1] == 0xffffffff else int(output[1]), 'ranges': ranges}


def intersect(a, b):
    result = []
    i = j = 0
    while i < len(a) and j < len(b):
        lo, hi = max(a[i][0], b[j][0]), min(a[i][1], b[j][1])
        if lo <= hi:
            result.append((lo, hi))
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1
    return result


def range_summary(ranges):
    count = sum(hi - lo + 1 for lo, hi in ranges)
    lattice = []
    for lo, hi in ranges:
        first = ((max(lo, word(2. ** -8)) + 63) // 64) * 64
        last = (min(hi, word(1.)) // 64) * 64
        if first <= last:
            lattice.append((first, last))
    lattice_count = sum((hi - lo) // 64 + 1 for lo, hi in lattice)
    return {'float_word_count': count, 'necessary_public_lattice_word_count': lattice_count,
            'common_contains_R1': any(lo <= word(1.) <= hi for lo, hi in ranges),
            'float_gain_minmax': [real(ranges[0][0]), real(ranges[-1][1])] if ranges else None,
            'lattice_gain_minmax': [real(lattice[0][0]), real(lattice[-1][1])] if lattice else None}


def prepare():
    assert not (OUT / 'FROZEN-BEFORE.json').exists()
    assert sha(ROOT / 'plugins/Fatstack/src/Fatstack.cpp') == SOURCE_SHA
    assert sha(PLUGIN / 'Contents/MacOS/FATSTACK') == '56b19f3d84766a15e8809a541e651f0acbbf3c98674226fd660adcd4adb6ad12'
    header = ROOT / 'plugins/Fatstack/src/FastApproxMath.h'
    assert sha(header) == '045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4'
    shutil.copy2(header, OUT / 'FastApproxMath.h')
    command = ['clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-fno-fast-math', '-shared', '-dynamiclib',
               '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
               str(OUT / 'scalar_constraints.cpp'), '-o', str(OUT / 'scalar_constraints.dylib')]
    result = subprocess.run(command, text=True, capture_output=True)
    (OUT / 'compile.log').write_text(result.stdout + result.stderr)
    dump(OUT / 'BUILD.json', {'command': command, 'returncode': result.returncode})
    result.check_returncode()
    lib = library()
    def f(x):
        return np.float32(x)
    B, L, C = f(1.1219635009765625), f(1.011566162109375), f(.9885520935058594)
    tested = 0
    for model in MODELS:
        for numerator in (9, 11, 13):
            for offset in (-1, 0, 1):
                x = np.asarray(word(numerator * 2. ** -18) + offset, dtype=np.uint32).view(np.float32)
                for D in (B, f(2), f(10), f(100)):
                    for R in (f(1), f(.5), f(.1735973358154297), f(.01)):
                        if model['id'] == 0:
                            base, observed = f(float(x) * float(B) * float(L) * float(C)), f(float(x) * float(D) * float(R) * float(L) * float(C))
                        elif model['id'] == 1:
                            base, observed = f(float(f(x * B)) * (float(L) * float(C))), f(float(f(f(x * D) * R)) * (float(L) * float(C)))
                        elif model['id'] == 2:
                            base, observed = f(f(f(x * B) * L) * C), f(f(f(f(x * D) * R) * L) * C)
                        else:
                            base, observed = f(f(f(x * B) * L) * C), f(f(f(f(x * D) * L) * C) * R)
                        answer = single(lib, model['id'], base, observed, D)
                        assert answer['status'] == 'Complete' and any(lo <= word(R) <= hi for lo, hi in answer['ranges'])
                        tested += 1
    dump(OUT / 'PRE-AUDIO-SELF-CHECK.json', {'status': 'PASS', 'independent_python_float_order_cases': tested,
                                            'check': 'Known latentX/R words are retained by complete monotone preimage search; Python computes each declared scalar order independently.'})
    n = np.arange(FRAMES)
    sign = np.where(n % 2 == 0, 1., -1.)
    right = np.full(FRAMES, 2. ** -4)
    right[KEY_UP:KEY_RELEASE] = 2. ** -3
    right[KEY_RELEASE:] = 2. ** -8
    inputs = OUT / 'input-96000'
    inputs.mkdir()
    metadata = []
    for numerator, probe in zip((9, 11, 13), PROBES):
        amplitude = np.float32(numerator * 2. ** -18)
        audio = np.column_stack((sign * amplitude, sign * right)).astype(np.float32)
        path = inputs / (probe + '.wav')
        wavfile.write(path, RATE, audio)
        metadata.append({'probe': probe, 'left_amplitude': float(amplitude),
                         'positive_left_word': word(amplitude), 'negative_left_word': word(-amplitude),
                         'right_words_by_segment': [word(2. ** -4), word(2. ** -3), word(2. ** -8)],
                         'file_sha256': sha(path)})
    for role in ('reference', 'fatstack'):
        plan = []
        for case in CASES:
            params = {'0': case['initial_fatness'], '1': 0., '2': .5} if role == 'reference' else {
                'Output': .8, 'Fatness': case['initial_fatness'], 'Color': 0., 'Gain': .5}
            row = {'name': case['name'], 'parameters': params}
            if case['event'] >= 0:
                row['events'] = [{'frame': FAT_EVENT, 'parameters': {'0' if role == 'reference' else 'Fatness': 1.}}]
            plan.append(row)
        dump(OUT / ('plan-' + role + '.json'), {'cases': plan})
    points = set(range(128)) | set(range(128, FRAMES, 257))
    for event in (FAT_EVENT, KEY_UP, KEY_RELEASE):
        points |= set(range(event - 64, event + 65))
    points = sorted(points)
    dump(OUT / 'CONSTRAINT-POINTS.json', {'points': points, 'selection': 'First128, every257th thereafter, and±64frames around all3declared interventions; frozen before audio. Raw primary scores use every sample.'})
    traces = {}
    for case in CASES:
        gain, db = np.empty(FRAMES, np.float32), np.empty(FRAMES, np.float32)
        lib.makeups(FRAMES, case['event'], case['initial_fatness'], gain, db)
        traces[case['name']] = [{'frame': frame, 'makeup_gain': float(gain[frame]), 'makeup_gain_word': word(gain[frame]),
                                'db_state': float(db[frame]), 'db_state_word': word(db[frame])} for frame in points]
    dump(OUT / 'PUBLIC-MAKEUP-PREDICTIONS.json', traces)
    files = [Path(__file__), OUT / 'scalar_constraints.cpp', OUT / 'scalar_constraints.dylib', OUT / 'FastApproxMath.h',
             OUT / 'BUILD.json', OUT / 'PRE-AUDIO-SELF-CHECK.json', OUT / 'CONSTRAINT-POINTS.json', OUT / 'PUBLIC-MAKEUP-PREDICTIONS.json',
             ROOT / 'plugins/Fatstack/src/Fatstack.cpp', ROOT / 'mpc-skin/plugins/Fatstack/src/Fatstack.cpp', HOST,
             PLUGIN / 'Contents/MacOS/FATSTACK', REFERENCE / 'Contents/MacOS/SausageFattener',
             *sorted(inputs.glob('*.wav')), *sorted(OUT.glob('plan-*.json'))]
    dump(OUT / 'FROZEN-BEFORE.json', {
        'before_any_plugin_output': True, 'source_sha256': SOURCE_SHA,
        'files': {str(p): sha(p) for p in files}, 'cases': CASES, 'inputs': metadata,
        'rate': RATE, 'frames': FRAMES, 'block': BLOCK, 'renderings_per_role': 9, 'roles': ['reference', 'fatstack'],
        'models': MODELS, 'B': float(B), 'L': float(L), 'C': float(C),
        'coordinates': 'X is an unobserved effective pre-makeup scalar sample. Models1–3 hypothesize a floatX; model0 permits realX. R is a common linked reduction word in[0,1], not an observed proprietary state. D follows the unchanged public makeup recurrence; its exactness is a hypothesis.',
        'quantization': 'Use both F0 and compressed float observations. Models1–3 enumerate complete positive-float baseline preimages and all admissible Rword intervals by monotone binary search; no local word fit. Model0 uses outward-conservative final cells plus fixedgamma16 binary64 error budget.',
        'public_lattice': 'Necessary exp2 output-word lattice modulo64, only inRrange[2^-8,1]. Report unrestricted float sets and lattice-filtered counts separately; lattice compatibility is not proof of a reachable hidden ratio.',
        'conditioning': ['Literal identical right input bytes; allF0right samples at least32× everyleftsample magnitude.',
                         'Actual right outputs must be literallyequal acrosswitnesses in each case/role; report full andbelow-knee release separately.',
                         'All F0 right peaks<.4FS; quietleftpeaks<.05FS; F0leftdenominators>1e-6FS; release right peaks<.6FS.',
                         'No common-R interpretation if public equality or dominance checks fail; complete raw primary scores still retained.'],
        'classification': 'No scalar values are selected to render predictions. Report every witness union, intersection, empty/unique/multiple word counts, F0R1calibration, transient versus predicted-settled-makeup cohorts, and results for both reference and actualFAT baseline.',
        'own_positive_control': 'Known wide-scalar FATSTACK model0 should contain a common gain at each informative point. If it fails, report the analysis/control limitation before interpreting reference precision.',
        'limits': 'Four declared scalar hypotheses do not exhaust possible arithmetic. Makeup, latentX, linkage and rounding assumptions remain conditional; no attack/threshold/scalar fit or exact-match claim.',
    })
    print(f'Frozen18 actual outputs and {len(points)} constraint frames before audio', flush=True)


def check():
    lock = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    for name, expected in lock['files'].items():
        assert sha(name) == expected, name
    return lock


def render():
    lock = check()
    assert not (OUT / 'RENDER-PROVENANCE.json').exists()
    for role in lock['roles']:
        (OUT / 'renders' / role).mkdir(parents=True)
    def one(role):
        destination = OUT / 'renders' / role
        command = ['/usr/bin/arch', '-arm64', str(HOST), '--plugin', str(REFERENCE if role == 'reference' else PLUGIN),
                   '--input', str(OUT / 'input-96000'), '--output', str(destination), '--plan', str(OUT / ('plan-' + role + '.json')),
                   '--sample-rate', str(RATE), '--block-size', str(BLOCK)]
        result = subprocess.run(command, text=True, capture_output=True)
        (OUT / ('render-' + role + '.log')).write_text(result.stdout + result.stderr)
        row = {'role': role, 'command': command, 'returncode': result.returncode,
               'wav_sha256': {str(p.relative_to(OUT)): sha(p) for p in sorted(destination.rglob('*.wav'))}}
        result.check_returncode()
        return row
    with ThreadPoolExecutor(max_workers=2) as pool:
        runs = list(pool.map(one, lock['roles']))
    assert sum(len(r['wav_sha256']) for r in runs) == 18
    check()
    dump(OUT / 'RENDER-PROVENANCE.json', {'frozen_before_sha256': sha(OUT / 'FROZEN-BEFORE.json'), 'runs': runs})
    print('Rendered18 complete actual recordings', flush=True)


def analyze():
    lock = check()
    assert not (OUT / 'RESULTS.json').exists()
    render = json.loads((OUT / 'RENDER-PROVENANCE.json').read_text())
    assert render['frozen_before_sha256'] == sha(OUT / 'FROZEN-BEFORE.json')
    audio = {}
    for run in render['runs']:
        for name, expected in run['wav_sha256'].items():
            path = OUT / name
            assert sha(path) == expected
            rate, x = wavfile.read(path)
            assert rate == RATE and x.shape == (FRAMES, 2) and x.dtype == np.float32 and np.isfinite(x).all()
            audio[run['role'], path.parent.name, path.stem] = x
    actual = []
    for case in CASES:
        for probe in PROBES:
            a, b = audio['fatstack', case['name'], probe], audio['reference', case['name'], probe]
            actual.append({'case': case['name'], 'probe': probe, 'complete_stereo': metrics(a, b),
                           'complete_left_witness': metrics(a[:, 0], b[:, 0])})
    conditioning = []
    for role in lock['roles']:
        f0 = [audio[role, 'F0', probe] for probe in PROBES]
        right = abs(f0[0][:, 1].astype(float))
        left = np.max(np.column_stack([abs(x[:, 0].astype(float)) for x in f0]), axis=1)
        dominance = float(np.min(right / left))
        for case in CASES:
            data = [audio[role, case['name'], probe] for probe in PROBES]
            comparisons = [metrics(x[:, 1], data[0][:, 1]) for x in data[1:]]
            release = [metrics(x[KEY_RELEASE:, 1], data[0][KEY_RELEASE:, 1]) for x in data[1:]]
            left_peak = max(float(np.max(abs(x[:, 0]))) for x in data)
            release_peak = max(float(np.max(abs(x[KEY_RELEASE:, 1]))) for x in data)
            f0_peak = max(float(np.max(abs(x[:, 1]))) for x in f0)
            denominator = min(float(np.min(abs(x[:, 0]))) for x in f0)
            equality = all(x['literal_equal_samples'] == x['channel_samples'] for x in comparisons)
            passed = dominance > 32 and left_peak < .05 and release_peak < .6 and f0_peak < .4 and denominator > 1e-6 and equality
            conditioning.append({'role': role, 'case': case['name'], 'passes': passed,
                                 'minimum_F0_right_dominance_ratio': dominance, 'F0_right_peak_fs': f0_peak,
                                 'left_peak_fs': left_peak, 'minimum_F0_left_denominator_fs': denominator,
                                 'release_right_peak_fs': release_peak, 'right_equality_full': comparisons,
                                 'right_equality_below_knee_release': release})
    common_allowed = all(r['passes'] for r in conditioning)
    rows, summaries = [], []
    if common_allowed:
        lib = library()
        traces = json.loads((OUT / 'PUBLIC-MAKEUP-PREDICTIONS.json').read_text())
        for role in lock['roles']:
            for case in CASES:
                for point in traces[case['name']]:
                    frame, D = point['frame'], np.float32(point['makeup_gain'])
                    y0 = [abs(audio[role, 'F0', probe][frame, 0]) for probe in PROBES]
                    yc = [abs(audio[role, case['name'], probe][frame, 0]) for probe in PROBES]
                    cohort = 'F0_calibration' if case['name'] == 'F0' else ('predicted_makeup_settled' if point['db_state'] == 40. else 'makeup_transient')
                    for model in MODELS:
                        witness = [single(lib, model['id'], x, y, D) for x, y in zip(y0, yc)]
                        common = [(0, word(1.))]
                        for w in witness:
                            common = intersect(common, w['ranges'])
                        rows.append({'role': role, 'case': case['name'], 'frame': frame, 'cohort': cohort,
                                     'model': model['name'], 'model_id': model['id'],
                                     'F0_observed_words': [word(x) for x in y0], 'compressed_observed_words': [word(x) for x in yc],
                                     'makeup_gain_word': point['makeup_gain_word'], 'witness_constraints': witness,
                                     'common_ranges': common, **range_summary(common)})
        for role in lock['roles']:
            for model in MODELS:
                for cohort in ('F0_calibration', 'makeup_transient', 'predicted_makeup_settled'):
                    selected = [r for r in rows if r['role'] == role and r['model_id'] == model['id'] and r['cohort'] == cohort]
                    summaries.append({'role': role, 'model': model['name'], 'cohort': cohort, 'points': len(selected),
                                      'no_common_float': sum(r['float_word_count'] == 0 for r in selected),
                                      'one_common_float': sum(r['float_word_count'] == 1 for r in selected),
                                      'multiple_common_floats': sum(r['float_word_count'] > 1 for r in selected),
                                      'no_necessary_public_lattice_word': sum(r['necessary_public_lattice_word_count'] == 0 for r in selected),
                                      'one_necessary_public_lattice_word': sum(r['necessary_public_lattice_word_count'] == 1 for r in selected),
                                      'multiple_necessary_public_lattice_words': sum(r['necessary_public_lattice_word_count'] > 1 for r in selected),
                                      'F0_R1_failures': sum(not r['common_contains_R1'] for r in selected) if cohort == 'F0_calibration' else None,
                                      'latent_baseline_incompatibility_points': sum(any(w['latent_X_word_count'] == 0 for w in r['witness_constraints']) for r in selected),
                                      'unsupported_capacity_points': sum(any(w['status'] != 'Complete' for w in r['witness_constraints']) for r in selected)})
    check()
    dump(OUT / 'CONSTRAINTS.json', {'scope': lock['coordinates'], 'rows': rows,
                                    'no_scalar_selected_or_used_to_render_audio': True})
    own_m0_empty = sum(r['role'] == 'fatstack' and r['model_id'] == 0 and r['float_word_count'] == 0 for r in rows)
    dump(OUT / 'RESULTS.json', {
        'scope': 'Three different-mantissa quiet witnesses with identical dominant right key; four frozen common-scalar quantization hypotheses.',
        'frozen_before_sha256': sha(OUT / 'FROZEN-BEFORE.json'), 'conditioning': conditioning,
        'common_reduction_interpretation_allowed_by_public_checks': common_allowed,
        'complete_raw_actual_FATSTACK_vs_reference': actual, 'constraint_summaries': summaries,
        'own_wide_scalar_control_empty_intersections': own_m0_empty,
        'own_wide_scalar_control_pass': common_allowed and own_m0_empty == 0,
        'constraint_file_sha256': sha(OUT / 'CONSTRAINTS.json'),
        'no_attack_threshold_gain_fit_no_candidate': True, 'all_frozen_files_unchanged': True,
        'limits': lock['limits']})
    print(json.dumps({'conditioning_pass': common_allowed, 'own_M0_empty': own_m0_empty,
                      'raw_stereo_worst': max(r['complete_stereo']['max_abs_error_fs'] for r in actual),
                      'raw_witness_worst': max(r['complete_left_witness']['max_abs_error_fs'] for r in actual),
                      'summaries': summaries}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('prepare', 'render', 'analyze'))
    args = parser.parse_args()
    {'prepare': prepare, 'render': render, 'analyze': analyze}[args.command]()


if __name__ == '__main__':
    main()
