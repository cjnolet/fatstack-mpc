#!/usr/bin/env python3
"""Prepare and freeze the fresh scalar cohort; never load/render any DSP."""
import ast
import ctypes
import hashlib
import importlib.util
import json
import platform
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
import scipy
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PROJECT = OUT.parent / 'scalar-candidate/project'
SDK = ROOT.parent / 'mpc-plugin-builder-sdk/framework'
SOURCE = PROJECT / 'plugins/Fatstack/src/Fatstack.cpp'
HEADER = PROJECT / 'plugins/Fatstack/src/FastApproxMath.h'
HOST = ROOT / 'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
REFERENCE = Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
GAIN_SOURCE = ROOT / 'measurements/refinement-v7-2026-12-15/unseen-actual-v027/run.py'
SEED = 2026121589
RATES = [44100, 48000, 96000]
ROLES = ['reference', 'old-arm64', 'new-arm64', 'new-x86_64']
SETTINGS = [
    ('F0_C0_G0', 0., 0., 0.),
    ('F0_C0_Gn1137', 0., 0., -11.37),
    ('F0_C0_Gp583', 0., 0., 5.83),
    ('F317_C0_Gn279', .317, 0., -2.79),
    ('F863_C0_Gp237', .863, 0., 2.37),
    ('F271_C083_Gn419', .271, .083, -4.19),
    ('F613_C59_Gp171', .613, .59, 1.71),
    ('combined_events', .283, .43, -1.91),
]
EVENT_VALUES = [
    (.749, .023, 6.47), (.107, .67, -9.23), (.919, .47, 3.41),
    (.043, .097, -12.61), (.587, .31, 5.17), (.359, .041, -6.83),
    (.827, .79, 8.53), (.127, .21, -4.73), (.493, .113, 2.93),
]
PROBES = ['digital_silence', 'quiet_periodic_multitone', 'stepped_full_band_white', 'bus_chirp_impulses']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def run(command):
    result = subprocess.run(command, text=True, capture_output=True)
    result.check_returncode()
    return {'command': command, 'returncode': result.returncode,
            'stdout': result.stdout, 'stderr': result.stderr}


def gain_module():
    """Copy the exact prior parameter-only selection, never fit output audio."""
    text = GAIN_SOURCE.read_text()
    tree = ast.parse(text)
    names = ['fma', 'bits', 'word', 'gain_pair']
    pieces = {node.name: ast.get_source_segment(text, node)
              for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names}
    assert set(pieces) == set(names)
    preamble = ("import ctypes\nimport numpy as np\n"
                "lib=ctypes.CDLL('/usr/lib/libSystem.B.dylib')\n"
                "lib.fmaf.argtypes=[ctypes.c_float]*3\nlib.fmaf.restype=ctypes.c_float\n")
    path = OUT / 'gain_mapping.py'
    path.write_text(preamble + '\n\n'.join(pieces[name] for name in names) + '\n')
    module_spec = importlib.util.spec_from_file_location('frozen_gain_mapping', path)
    module = importlib.util.module_from_spec(module_spec)
    sys.dont_write_bytecode = True
    module_spec.loader.exec_module(module)
    return module, {'source': str(GAIN_SOURCE), 'source_sha256': sha(GAIN_SOURCE),
                    'copied_functions': names,
                    'copied_function_sha256': {name: hashlib.sha256(pieces[name].encode()).hexdigest() for name in names}}


def event_frames(rate):
    return [1, 31, 63, 64, 65, round(.479 * rate) + 13,
            round(1.687 * rate) + 19, round(1.733 * rate) + 23,
            round(2.247 * rate) + 31]


def plan(rate, reference, gain_pair, odd=False):
    def parameters(fatness, color, gain):
        pair = gain_pair(gain)
        return ({'0': fatness, '1': color, '2': pair['reference_normalized']} if reference else
                {'Output': .8, 'Fatness': fatness, 'Color': color, 'Gain': pair['fatstack_normalized']})
    cases = []
    for name, fatness, color, gain in SETTINGS:
        if odd and name != 'combined_events':
            continue
        case = {'name': name, 'parameters': parameters(fatness, color, gain)}
        if name == 'combined_events':
            case['events'] = [{'frame': frame, 'parameters': parameters(*values)}
                              for frame, values in zip(event_frames(rate), EVENT_VALUES)]
        cases.append(case)
    return {'cases': cases}


def signals(rate):
    frames = round(2.65 * rate) + 29
    t = np.arange(frames, dtype=np.float64) / rate
    rng = np.random.default_rng(SEED + rate)
    period_frames = round(.05 * rate)
    pt = np.arange(period_frames, dtype=np.float64) / rate
    pilot = 20 * int(rng.integers(13, 49))
    pilot_phase = rng.uniform(-np.pi, np.pi)
    period = np.column_stack((np.cos(2 * np.pi * pilot * pt + pilot_phase),
                              np.sin(2 * np.pi * pilot * pt + pilot_phase)))
    available = np.array([k for k in range(1, int(min(.45 * rate, 21000) / 20)) if 20 * k != pilot])
    frequencies = sorted((20 * rng.choice(available, 9, replace=False)).tolist())
    phases = rng.uniform(-np.pi, np.pi, (9, 2))
    for k, frequency in enumerate(frequencies):
        period += (.055 / (1 + .21 * k)) * np.sin(2 * np.pi * frequency * pt[:, None] + phases[k])
    period = (period * (.00013 / np.max(np.abs(period)))).astype(np.float32)
    quiet = np.tile(period, (int(np.ceil(frames / period_frames)), 1))[:frames].copy()
    joint_minimum = float(np.min(np.max(np.abs(quiet), axis=1)))
    assert joint_minimum > 2.5e-5
    assert float(np.max(np.abs(quiet))) == float(np.float32(.00013))
    white = rng.standard_normal((frames, 2))
    white /= np.max(np.abs(white))
    envelope = np.select([t < .139, t < .593, t < 1.071, t < 1.421, t < 1.987],
                         [.00013, .041, .33, .0000011, .082], default=.61)
    white *= envelope[:, None]
    endpoint = min(.475 * rate, 23000.)
    ratio = np.log(endpoint / 20.)
    phase = 2 * np.pi * 20 * 2.65 / ratio * np.expm1(ratio * np.minimum(t, 2.65) / 2.65)
    bus = np.column_stack((.083 * np.sin(phase + .173), .071 * np.cos(phase + .419)))
    for k, onset in enumerate([.023, .157, .281, 1.719, 1.897, 2.131, 2.387]):
        u = np.maximum(t - onset, 0.)
        active = (t >= onset) & (u < .173)
        kick = .37 * np.exp(-u / .043) * np.sin(2 * np.pi * (47 * u + 101 * .021 * -np.expm1(-u / .021)) + .37)
        transient = .047 * np.exp(-u / .013) * rng.standard_normal(frames)
        hat = .021 * np.exp(-u / .0067) * np.sin(2 * np.pi * 14321 * t + .19 * k)
        bus[:, k % 2] += active * (kick + transient + hat)
        bus[:, 1 - k % 2] += active * (.67 * kick - .37 * transient + .41 * hat)
    for k, position in enumerate([.071, .233, 1.751, 2.017, 2.519]):
        frame = round(position * rate) + [3, 5, 7, 11, 17][k]
        bus[frame] += np.array([.31, -.27]) * (-1 if k % 2 else 1)
    quiet_mask = (t >= .397) & (t < 1.703)
    bus[quiet_mask] *= 1e-7
    bus[:19] = 0.
    arrays = {'digital_silence': np.zeros((frames, 2), np.float32),
              'quiet_periodic_multitone': quiet,
              'stepped_full_band_white': white.astype(np.float32),
              'bus_chirp_impulses': bus.astype(np.float32)}
    assert np.all(arrays['digital_silence'].view(np.uint32) == 0)
    assert np.count_nonzero(quiet_mask) > rate
    assert all(x.shape == (frames, 2) and x.dtype == np.float32 and np.isfinite(x).all() for x in arrays.values())
    return arrays, {'period_frames': period_frames, 'pilot_hz': pilot,
                    'additional_frequencies_hz': frequencies, 'phases': phases.tolist(),
                    'pilot_phase': pilot_phase, 'quiet_joint_min_abs': joint_minimum,
                    'quiet_peak': float(np.max(np.abs(quiet))),
                    'bus_quiet_seconds': [.397, 1.703],
                    'bus_quiet_frames': int(np.count_nonzero(quiet_mask)),
                    'bus_chirp_hz': [20., endpoint]}


def main():
    assert not (OUT / 'FROZEN-BEFORE.json').exists()
    assert not list(OUT.glob('renders*')) and not list(OUT.glob('native-output*'))
    artifacts = json.loads((OUT / 'ARTIFACT-LOCK.json').read_text())
    assert sha(SOURCE) == artifacts['candidate_source_sha256']
    for rel, digest in artifacts['candidate_bundle_files'].items():
        assert sha(Path(artifacts['new_bundle']) / rel) == digest, rel
    for rel, digest in artifacts['old_bundle_files'].items():
        assert sha(Path(artifacts['old_bundle']) / rel) == digest, rel
    assert sha(HOST) == '245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341'
    assert sha(REFERENCE / 'Contents/MacOS/SausageFattener') == '0d71d09dc70f47df0932d73c9d23a4ca288f9b08789ffede5262801e6dadc93f'
    module, gain_provenance = gain_module()
    gains = sorted({row[3] for row in SETTINGS} | {row[2] for row in EVENT_VALUES})
    dump(OUT / 'GAIN-MAPPING.json', {
        'provenance': gain_provenance,
        'scope': 'Exact reused deterministic parameter-only selection. No audio fitting and no claim to opaque reference internal plain values.',
        'rows': [module.gain_pair(gain) for gain in gains]})
    inputs, signal_details = [], {}
    for rate in RATES:
        folder = OUT / f'input-{rate}'
        folder.mkdir()
        arrays, signal_details[rate] = signals(rate)
        for name, x in arrays.items():
            path = folder / (name + '.wav')
            wavfile.write(path, rate, x)
            actual_rate, actual = wavfile.read(path)
            assert actual_rate == rate and actual.tobytes() == x.tobytes()
            inputs.append({'file': str(path.relative_to(OUT)), 'rate': rate, 'frames': len(x),
                           'sha256': sha(path), 'raw_audio_sha256': hashlib.sha256(x.tobytes()).hexdigest(),
                           'probe': name, 'kind': 'silence' if name == 'digital_silence' else 'audio',
                           'peak': float(np.max(np.abs(x)))})
        bus_folder = OUT / f'input-bus-{rate}'
        bus_folder.mkdir()
        (bus_folder / 'bus_chirp_impulses.wav').symlink_to(Path('..') / folder.name / 'bus_chirp_impulses.wav')
        for suite in ['main', 'odd']:
            for role in ['reference', 'fatstack']:
                dump(OUT / f'plan-{suite}-{role}-{rate}.json',
                     plan(rate, role == 'reference', module.gain_pair, suite == 'odd'))
    dump(OUT / 'INPUT-DETAILS.json', signal_details)
    dump(OUT / 'DECLARATION.json', {
        'status': 'PREPARATION_ONLY_STOP_BEFORE_ANY_NATIVE_OR_ACTUAL_AUDIO',
        'seed': SEED, 'rates': RATES, 'frames': 'round(2.65*rate)+29', 'roles': ROLES,
        'cases': SETTINGS, 'event_values': EVENT_VALUES,
        'event_frames': {rate: event_frames(rate) for rate in RATES}, 'probes': PROBES,
        'main': {'cases': 8, 'probes': 4, 'rates': 3, 'block': 128, 'outputs_per_role': 96,
                 'audio_conditions': 72, 'silence_controls': 24},
        'odd': {'case': 'combined_events', 'probe': 'bus_chirp_impulses', 'blocks': [63, 65],
                'outputs_per_role': 6, 'reuse': 'Same input and combined plan as main; not six new independent waveforms.'},
        'output_count_per_role': 102,
        'render_order_after_review': ['native208_predictions_then_freeze_all102', 'reference', 'old-arm64', 'new-arm64', 'new-x86_64'],
        'comparison': 'Complete raw unaligned/unscaled float32 stereo samples. No startup removal, warmup, latency shift, gain fitting or discarded regressions.',
        'summary_cohorts': ['main audio', 'main silence', 'reused odd audio', 'main+odd audio (clearly labelled reused)'],
        'gates': [
            'All outputs finite; exact declared frame count, sample rate, float32 stereo, event and normalized parameter metadata; warmup_cycles=0.',
            'All own-product digital-silence controls are numerically exactly zero; report sign-bit equality separately.',
            'Each of three main F0_C0_G0 quiet_periodic_multitone new-arm64 recordings is bitwise exact against reference.',
            'All102 new-arm64 actual recordings bitwise equal the frozen native208 predictions.',
            'All102 new-x86_64 actual recordings have maximum absolute difference <=1e-6 FS against new-arm64.',
            'At each rate, main audio mean recording RMS error strictly decreases against reference versus old-arm64.',
            'At each rate, main audio worst raw maximum error does not exceed old-arm64 by more than1e-6 FS.',
            'At each rate, main C0 audio tolerance-pass count (max<=1e-6 FS) does not decrease versus old-arm64.',
            'Report the same aggregates for reused odd and main+odd; retain every per-case regression, including worse RMS/max/equal-count.',
        ],
        'reference_behavior_goal': 'Reproduce all measured reference behavior, including measured persistent state; no history-independent self-equality acceptance gate.',
        'constraints': 'No LUT, per-setting correction, audio fitting or wholesale smoothing changes. This study changes no source, SDK, UI or installed/device artifact.',
        'limitations': 'Finite fresh signals, parameters and sample rates cannot establish whole-plugin sample identity. White is unfiltered full-sample-band noise; chirp reaches min(.475Fs,23kHz).',
        'preparation_only': True})
    build = OUT / 'native208-build'
    build.mkdir()
    (build / 'model.cpp').write_bytes(SOURCE.read_bytes())
    (build / 'FastApproxMath.h').write_bytes(HEADER.read_bytes())
    (build / 'bridge.cpp').write_bytes((OUT / 'native-bridge.cpp').read_bytes())
    shutil.copytree(SDK, build / 'framework')
    sdk_path = run(['/usr/bin/xcrun', '--show-sdk-path'])['stdout'].strip()
    compiler = run(['/usr/bin/clang++', '--version'])
    command = ['/usr/bin/clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-fno-fast-math',
               '-DNDEBUG', '-arch', 'arm64', '-mmacosx-version-min=11.0', '-fvisibility=hidden',
               '-shared', '-dynamiclib', '-isysroot', sdk_path,
               '-isystem', sdk_path + '/usr/include/c++/v1', '-I' + str(build / 'framework'),
               str(build / 'bridge.cpp'), '-o', str(build / 'render.dylib')]
    compiled = run(command)
    (OUT / 'native-compile.log').write_text(compiled['stdout'] + compiled['stderr'])
    architectures = run(['/usr/bin/lipo', '-archs', str(build / 'render.dylib')])
    assert architectures['stdout'].strip() == 'arm64'
    environment = {
        'python': {'executable': sys.executable, 'version': sys.version, 'numpy': np.__version__, 'scipy': scipy.__version__},
        'platform': platform.platform(), 'machine': platform.machine(),
        'compiler': compiler, 'compile': compiled, 'native_architecture': architectures,
        'sdk_path': sdk_path, 'sdk_metadata': {str(p): sha(p) for p in [Path(sdk_path) / 'SDKSettings.json', Path(sdk_path) / 'SDKSettings.plist'] if p.exists()},
        'compiler_executable': {'path': '/usr/bin/clang++', 'sha256': sha('/usr/bin/clang++')},
        'no_native_library_loaded_or_executed': True,
    }
    dump(OUT / 'ENVIRONMENT.json', environment)
    dump(OUT / 'INPUTS-LOCK.json', {'status': 'INPUTS_AND_PLANS_PREPARED_BEFORE_ANY_OUTPUT', 'inputs': inputs})
    deps = [Path(__file__), OUT / 'artifacts.py', OUT / 'ARTIFACT-PRE-SIGN.json', OUT / 'ARTIFACT-LOCK.json',
            OUT / 'codesign.log', OUT / 'GAIN-MAPPING.json', OUT / 'gain_mapping.py', OUT / 'DECLARATION.json',
            OUT / 'INPUT-DETAILS.json', OUT / 'INPUTS-LOCK.json', OUT / 'ENVIRONMENT.json',
            OUT / 'native-compile.log', OUT / 'native-bridge.cpp', GAIN_SOURCE, SOURCE, HEADER,
            PROJECT / 'desktop/PluginProcessor.cpp', PROJECT.parent / 'SOURCE-FROZEN-BEFORE-BUILD.json',
            PROJECT / 'build-mac/CMakeFiles/FATSTACK.dir/flags.make',
            PROJECT / 'build-mac/CMakeFiles/FATSTACK_VST3.dir/flags.make', HOST,
            ROOT / 'desktop/OfflineRender.cpp']
    deps += sorted(OUT.glob('plan-*.json')) + [OUT / row['file'] for row in inputs]
    deps += [p for p in sorted(build.rglob('*')) if p.is_file()]
    for bundle in [Path(artifacts['old_bundle']), Path(artifacts['new_bundle']), REFERENCE]:
        deps += [p for p in sorted(bundle.rglob('*')) if p.is_file()]
    dump(OUT / 'FROZEN-BEFORE.json', {
        'status': 'STOP_FOR_PARENT_AND_INDEPENDENT_REVIEW_BEFORE_NATIVE_OR_ACTUAL_AUDIO',
        'before_any_native_or_actual_audio': True, 'seed': SEED,
        'new_bundle': artifacts['new_bundle'], 'old_bundle': artifacts['old_bundle'], 'reference_bundle': str(REFERENCE),
        'new_binary_sha256': artifacts['new_binary_sha256'],
        'native_predictor': str(build / 'render.dylib'), 'native_predictor_sha256': sha(build / 'render.dylib'),
        'files': {str(p): sha(p) for p in sorted(set(deps))},
        'bus_input_symlinks': {str(OUT / f'input-bus-{rate}/bus_chirp_impulses.wav'): '../input-' + str(rate) + '/bus_chirp_impulses.wav' for rate in RATES},
        'no_audio_outputs_produced': True})
    print(json.dumps({'status': 'PREPARED_AND_COMPILED_ONLY_STOPPED_BEFORE_OUTPUT',
                      'frozen_sha256': sha(OUT / 'FROZEN-BEFORE.json'),
                      'native_predictor_sha256': sha(build / 'render.dylib'),
                      'inputs': len(inputs), 'conditions_per_role': 102}, indent=2))


if __name__ == '__main__':
    main()
