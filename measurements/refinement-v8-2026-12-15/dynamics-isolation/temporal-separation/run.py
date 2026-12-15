#!/usr/bin/env python3
"""Frozen temporal separation of Fatness control and stereo-key interventions."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import ctypes
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
PARENT = OUT.parent
ROOT = OUT.parents[3]
RATE, FRAMES, BLOCK = 96000, 288017, 64
FAT_EVENT, KEY_UP, KEY_DOWN = 192000, 240000, 264000
P = 1.011566162109375 * .9885520935058594
HOST = ROOT / 'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
PLUGIN = ROOT / 'dist/0.2.7/FATSTACK.vst3'
REFERENCE = Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
CASES = ({'name': 'F0', 'initial_fatness': 0., 'event': -1},
         {'name': 'F100', 'initial_fatness': 1., 'event': -1},
         {'name': 'F0_to100', 'initial_fatness': 0., 'event': FAT_EVENT})
THRESHOLD_OFFSETS = (0, 31, 63, 127, 255, 511, 1023, 2047, 4095, 8191, 12287, 16383, 24575, 32767, 40959, 47999)
KEY_OFFSETS = (0, 1, 7, 31, 63, 127, 255, 511, 1023, 2047, 4095, 8191)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def metrics(a, b):
    delta = a.astype(np.float64) - b.astype(np.float64)
    return {'max_abs_error_fs': float(np.max(abs(delta))), 'rmse_fs': float(np.sqrt(np.mean(delta * delta))),
            'channel_samples': a.size, 'literal_equal_samples': int(np.count_nonzero(a.view(np.uint32) == b.view(np.uint32))),
            'passes_1e_minus6': bool(np.max(abs(delta)) <= 1e-6)}


def check():
    frozen = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    for name, expected in frozen['files'].items():
        assert sha(name) == expected, name
    return frozen


def prepare():
    assert not (OUT / 'FROZEN-BEFORE.json').exists()
    initial = json.loads((PARENT / 'FROZEN-BEFORE.json').read_text())
    for name, expected in initial['files'].items():
        assert sha(name) == expected
    frames = np.arange(FRAMES)
    sign = np.where(frames % 2 == 0, 1., -1.)
    witness = sign * 2. ** -12
    amplitude = np.full(FRAMES, 2. ** -4)
    amplitude[KEY_UP:KEY_DOWN] = 2. ** -3
    amplitude[KEY_DOWN:] = 2. ** -5
    inputs = OUT / 'input-96000'
    inputs.mkdir()
    for name, key in (('weak', sign * 2. ** -11), ('keyA', sign * amplitude), ('keyB', sign * amplitude * 2.)):
        wavfile.write(inputs / (name + '.wav'), RATE, np.column_stack((witness, key)).astype(np.float32))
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
    public = OUT / 'public-math'
    public.mkdir()
    for filename in ('thresholds.cpp', 'FastApproxMath.h'):
        shutil.copy2(PARENT / 'public-math' / filename, public / filename)
    pinned = [Path(__file__), PARENT / 'MANIFEST.json', PARENT / 'threshold_arithmetic.py',
              ROOT / 'plugins/Fatstack/src/Fatstack.cpp', ROOT / 'mpc-skin/plugins/Fatstack/src/Fatstack.cpp',
              PLUGIN / 'Contents/MacOS/FATSTACK', REFERENCE / 'Contents/MacOS/SausageFattener', HOST,
              *sorted(inputs.glob('*.wav')), *sorted(OUT.glob('plan-*.json')), *sorted(public.iterdir())]
    assert sha(ROOT / 'plugins/Fatstack/src/Fatstack.cpp') == initial['source_sha256']
    dump(OUT / 'FROZEN-BEFORE.json', {
        'before_any_new_audio': True, 'files': {str(p): sha(p) for p in pinned},
        'source_sha256': initial['source_sha256'], 'rate': RATE, 'frames': FRAMES, 'block': BLOCK,
        'cases': CASES, 'renderings_per_role': 9, 'roles': ['reference', 'fatstack'],
        'temporal_interventions': {'constant_key_precondition_seconds': 2., 'Fatness_only_event_frame': FAT_EVENT,
                                    'key_only_double_frame': KEY_UP, 'key_only_quarter_frame': KEY_DOWN},
        'input': 'Left±2^-12 every frame in all3files; right weak±2^-11; keyA±2^-4→2^-3→2^-5; keyB right is exact2×keyA throughout. No zeros/idle transitions.',
        'hypothesis': 'Fatness-only transition with settled constant detector input separates threshold trajectory from envelope timing; later key-only interventions with settled threshold/makeup separate envelope coordinates.',
        'conditioning': ['F0complete strong peak<.4FS; weakcomplete stereo andstrongleftpeak<.2FS; allwitnessdenominators>1e-6FS.',
                         'F0keyB right must equal float32(2×F0keyA right) literally; allF0leftwitnesses equal.',
                         'Report F0_to100 versus F100 at2.35–2.5s and2.9s–end; do not assume a common settled endpoint if they differ materially.'],
        'steady_detector_bound': {'F0_level_window_frames': [19200, KEY_UP], 'broad_minimum_envelope_coefficient': .0001,
                                  'memory_bound_at_fat_event': 'max_complete_F0level*(1-.0001)^(192000-19200)',
                                  'scope': 'Conditional convex peak follower in measuredF0/P² coordinates. No fitted attack; input extrema plus finalfloatquantization and conservative prewindow-memory allowance.'},
        'threshold_points_after_Fatness_event': THRESHOLD_OFFSETS,
        'static_F100_threshold_points_before_key_up': [KEY_UP - k for k in (1, 1025, 4097, 8193)],
        'envelope_points_after_each_key_event': KEY_OFFSETS,
        'quantization': 'Propagate complete quiet strong/weak float-output rounding intervals; enumerate exact publicpow ratio words with frozen prior helper. Keep incompatible/nearunity points. Effective threshold/P² coordinates, not proprietary state observations.',
        'models': 'Current accepted envelope and8prior no-fit threshold algebra/precision formulas only. Coefficients/constants unchanged; no attack/release/threshold/gain fit.',
        'scoring': 'Complete raw stereo andleftwitness actualFAT/reference metrics; phase metrics additionally reported. No alignment,gainfit,normalization,mask,modelselection orpromotion.',
        'limits': 'One96k publicsynthetic experiment; conditional intervals depend on scalar coordinates/rounding/peak topology and do not prove universal equivalence.'})
    print('Frozen18 actual recordings before outputs', flush=True)


def render():
    frozen = check()
    assert not (OUT / 'RENDER-PROVENANCE.json').exists()
    for role in frozen['roles']:
        (OUT / 'renders' / role).mkdir(parents=True)
    def one(role):
        destination = OUT / 'renders' / role
        command = ['/usr/bin/arch', '-arm64', str(HOST), '--plugin', str(REFERENCE if role == 'reference' else PLUGIN),
                   '--input', str(OUT / 'input-96000'), '--output', str(destination), '--plan', str(OUT / ('plan-' + role + '.json')),
                   '--sample-rate', str(RATE), '--block-size', str(BLOCK)]
        result = subprocess.run(command, text=True, capture_output=True)
        (OUT / ('render-' + role + '.log')).write_text(result.stdout + result.stderr)
        record = {'role': role, 'command': command, 'returncode': result.returncode,
                  'wav_sha256': {str(p.relative_to(OUT)): sha(p) for p in sorted(destination.rglob('*.wav'))}}
        result.check_returncode()
        return record
    with ThreadPoolExecutor(max_workers=2) as pool:
        runs = list(pool.map(one, frozen['roles']))
    assert sum(len(r['wav_sha256']) for r in runs) == 18
    check()
    dump(OUT / 'RENDER-PROVENANCE.json', {'frozen_before_sha256': sha(OUT / 'FROZEN-BEFORE.json'), 'runs': runs})
    print('Rendered18 complete actual recordings', flush=True)


def gain_interval(weak, strong):
    x, y = abs(weak), abs(strong)
    xl = (float(x) + float(np.nextafter(x, np.float32(0)))) * .5
    xh = (float(x) + float(np.nextafter(x, np.float32(np.inf)))) * .5
    yl = (float(y) + float(np.nextafter(y, np.float32(0)))) * .5
    yh = (float(y) + float(np.nextafter(y, np.float32(np.inf)))) * .5
    return yl / xh, yh / xl


def analyze():
    frozen = check()
    assert not (OUT / 'RESULTS.json').exists()
    provenance = json.loads((OUT / 'RENDER-PROVENANCE.json').read_text())
    for run in provenance['runs']:
        for name, expected in run['wav_sha256'].items():
            assert sha(OUT / name) == expected
    audio = {}
    for role in frozen['roles']:
        for case in CASES:
            for probe in ('weak', 'keyA', 'keyB'):
                rate, x = wavfile.read(OUT / 'renders' / role / case['name'] / (probe + '.wav'))
                assert rate == RATE and x.shape == (FRAMES, 2) and x.dtype == np.float32 and np.isfinite(x).all()
                assert np.min(abs(x[:, 0])) > 1e-6
                if probe == 'weak':
                    assert np.max(abs(x)) < .2
                else:
                    assert np.max(abs(x[:, 0])) < .2
                audio[role, case['name'], probe] = x
    conditioning = []
    for role in frozen['roles']:
        keyA, keyB = audio[role, 'F0', 'keyA'], audio[role, 'F0', 'keyB']
        assert np.max(abs(keyB)) < .4
        scaled = np.asarray(keyA[:, 1] * np.float32(2), dtype=np.float32)
        assert np.array_equal(scaled.view(np.uint32), keyB[:, 1].view(np.uint32))
        for probe in ('keyA', 'keyB'):
            assert np.array_equal(audio[role, 'F0', probe][:, 0].view(np.uint32), audio[role, 'F0', 'weak'][:, 0].view(np.uint32))
        conditioning.append({'role': role, 'F0peak_fs': float(np.max(abs(keyB))), 'F0right_exact2x': True, 'F0left_all_identical': True})
    phase_ranges = [('precondition', 0, FAT_EVENT), ('Fatness_only', FAT_EVENT, KEY_UP),
                    ('key_attack_only', KEY_UP, KEY_DOWN), ('key_release_only', KEY_DOWN, FRAMES)]
    actual = []
    for case in CASES:
        for probe in ('weak', 'keyA', 'keyB'):
            ref, candidate = audio['reference', case['name'], probe], audio['fatstack', case['name'], probe]
            actual.append({'case': case['name'], 'probe': probe,
                           'complete_stereo': metrics(candidate, ref),
                           'complete_left_witness': metrics(candidate[:, 0], ref[:, 0]),
                           'phases': [{'phase': name, 'first_frame': lo, 'last_frame_exclusive': hi,
                                       'stereo': metrics(candidate[lo:hi], ref[lo:hi]),
                                       'left_witness': metrics(candidate[lo:hi, 0], ref[lo:hi, 0])}
                                      for name, lo, hi in phase_ranges]})
    settled = []
    for role in frozen['roles']:
        for probe in ('weak', 'keyA', 'keyB'):
            for lo, hi in ((225600, KEY_UP), (278400, FRAMES)):
                settled.append({'role': role, 'probe': probe, 'frames': [lo, hi],
                                **metrics(audio[role, 'F0_to100', probe][lo:hi], audio[role, 'F100', probe][lo:hi])})
    public = OUT / 'public-math'
    command = ['clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-fno-fast-math', '-shared', '-dynamiclib',
               '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
               str(public / 'thresholds.cpp'), '-o', str(public / 'thresholds.dylib')]
    result = subprocess.run(command, text=True, capture_output=True)
    (public / 'compile.log').write_text(result.stdout + result.stderr)
    result.check_returncode()
    lib = ctypes.CDLL(str(public / 'thresholds.dylib'))
    pointer = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
    lib.thresholds.argtypes = [ctypes.c_size_t, ctypes.c_int, ctypes.c_float, pointer, pointer]
    lib.inverse.argtypes = [ctypes.c_double, ctypes.c_double, pointer]
    prior = load_module(PARENT / 'threshold_arithmetic.py', 'frozen_threshold_names')
    models = [':'.join(model) for model in prior.MODELS]
    trace = {}
    detector_bounds = {}
    for probe in ('keyA', 'keyB'):
        baseline = audio['reference', 'F0', probe]
        level = np.max(abs(baseline.astype(np.float64)), axis=1)
        late = level[19200:KEY_UP]
        memory = float(np.max(level) * (1 - .0001) ** (FAT_EVENT - 19200))
        rounding = float(np.max(np.spacing(np.asarray(late, dtype=np.float32))) * .5)
        detector_bounds[probe] = {'minimum_F0_level_fs': float(np.min(late)), 'maximum_F0_level_fs': float(np.max(late)),
                                  'prior_memory_allowance_fs': memory, 'F0_final_rounding_allowance_fs': rounding,
                                  'conditional_envelope_interval': [float(np.min(late) - memory - rounding), float(np.max(late) + memory + rounding)]}
        for case in CASES:
            values = np.empty((FRAMES, 17), dtype=np.float64)
            lib.thresholds(FRAMES, case['event'], case['initial_fatness'], np.ascontiguousarray(baseline, dtype=np.float64), values)
            trace[case['name'], probe] = values
    def inverted(case, probe, frame):
        weak = audio['reference', case, 'weak'][frame, 0]
        strong = audio['reference', case, probe][frame, 0]
        low, high = gain_interval(weak, strong)
        row = {'case': case, 'probe': probe, 'frame': frame, 'observed_gain': float(strong) / float(weak),
               'conditional_gain_interval': [low, high]}
        if high >= .999:
            row['status'] = 'Nearunity/uncompressed: inverse uninformative'
            return row
        words = np.empty(6, dtype=np.float64)
        lib.inverse(low, high, words)
        row.update(status='Compatible' if words[2] else 'No compatible public-pow word in fixed bracket',
                   compatible_word_count=int(words[2]), ratio_interval=words[:2].tolist() if words[2] else None,
                   nearest_gain_interval_error=float(words[3]))
        return row
    static_constraints, threshold_constraints, envelope_constraints = [], [], []
    for probe in ('keyA', 'keyB'):
        bound = detector_bounds[probe]['conditional_envelope_interval']
        for frame in frozen['static_F100_threshold_points_before_key_up']:
            row = inverted('F100', probe, frame)
            if row.get('ratio_interval'):
                lo, hi = row['ratio_interval']
                row['conditional_effective_threshold_interval'] = [bound[0] / (hi * P * P), bound[1] / (lo * P * P)]
            static_constraints.append(row)
        for offset in THRESHOLD_OFFSETS:
            frame = FAT_EVENT + offset
            row = inverted('F0_to100', probe, frame)
            if row.get('ratio_interval'):
                lo, hi = row['ratio_interval']
                row['conditional_effective_threshold_interval'] = [bound[0] / (hi * P * P), bound[1] / (lo * P * P)]
            row['fixed_formula_thresholds'] = {name: float(trace['F0_to100', probe][frame, 1 + k]) for k, name in enumerate(models)}
            threshold_constraints.append(row)
    intervals = [row['conditional_effective_threshold_interval'] for row in static_constraints if 'conditional_effective_threshold_interval' in row]
    intersection = [max(x[0] for x in intervals), min(x[1] for x in intervals)] if intervals else None
    common = intersection if intersection and intersection[0] <= intersection[1] else None
    hull = [min(x[0] for x in intervals), max(x[1] for x in intervals)] if intervals else None
    for probe in ('keyA', 'keyB'):
        for event in (KEY_UP, KEY_DOWN):
            for offset in KEY_OFFSETS:
                frame = event + offset
                row = inverted('F100', probe, frame)
                row.update(key_event=event, offset_after_key_event=offset,
                           accepted_fixed_envelope=float(trace['F100', probe][frame, 0]))
                if row.get('ratio_interval') and hull:
                    lo, hi = row['ratio_interval']
                    row['conditional_envelope_interval_from_static_threshold_hull'] = [lo * hull[0] * P * P, hi * hull[1] * P * P]
                    row['common_static_threshold_intersection_exists'] = common is not None
                envelope_constraints.append(row)
    scaling = []
    for group, rows in (('threshold', threshold_constraints), ('envelope', envelope_constraints)):
        for a in [row for row in rows if row['probe'] == 'keyA']:
            b = next(row for row in rows if row['probe'] == 'keyB' and row['frame'] == a['frame'])
            if a.get('ratio_interval') and b.get('ratio_interval'):
                lo, hi = a['ratio_interval'];bl, bh = b['ratio_interval']
                scaling.append({'phase': group, 'frame': a['frame'], 'A_ratio_interval': [lo, hi], 'B_ratio_interval': [bl, bh],
                                'B_compatible_with_exact2x_A': max(2 * lo, bl) <= min(2 * hi, bh)})
    fixed_formula_summary = []
    for k, name in enumerate(models):
        valid = [row for row in threshold_constraints if 'conditional_effective_threshold_interval' in row]
        count = sum(row['conditional_effective_threshold_interval'][0] <= row['fixed_formula_thresholds'][name] <= row['conditional_effective_threshold_interval'][1] for row in valid)
        fixed_formula_summary.append({'threshold_formula': name, 'informative_threshold_points': len(valid), 'inside_conditional_interval': count})
    check()
    dump(OUT / 'RESULTS.json', {
        'scope': frozen['hypothesis'], 'all_conditioning_checks_pass': True, 'conditioning': conditioning,
        'raw_actual_recording_metrics': actual, 'same_final_controls_history_comparisons': settled,
        'conditional_detector_bounds': detector_bounds, 'static_threshold_constraints': static_constraints,
        'common_static_threshold_intersection': common, 'static_threshold_hull': hull,
        'Fatness_only_threshold_constraints': threshold_constraints, 'threshold_formula_interval_summary': fixed_formula_summary,
        'key_only_envelope_constraints': envelope_constraints, 'exact2x_key_ratio_constraints': scaling,
        'public_math_binary_sha256': sha(public / 'thresholds.dylib'),
        'no_fit_no_new_candidate': True, 'all_frozen_files_unchanged': True, 'limits': frozen['limits']})
    print(json.dumps({'conditioning': True,
                      'actual_stereo_worst': max(x['complete_stereo']['max_abs_error_fs'] for x in actual),
                      'actual_left_witness_worst': max(x['complete_left_witness']['max_abs_error_fs'] for x in actual),
                      'common_static_threshold_interval': common,
                      '2x_constraints_pass': sum(x['B_compatible_with_exact2x_A'] for x in scaling),
                      '2x_constraints': len(scaling)}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('prepare', 'render', 'analyze'))
    args = parser.parse_args()
    {'prepare': prepare, 'render': render, 'analyze': analyze}[args.command]()


if __name__ == '__main__':
    main()
