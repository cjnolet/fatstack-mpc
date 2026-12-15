#!/usr/bin/env python3
"""Frozen new low-frequency identification, public plugin audio only."""
import argparse
import hashlib
import importlib.util
import json
import platform
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
import scipy
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
HOST = ROOT / 'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
REFERENCE = Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
BASELINE = ROOT / 'dist/0.2.7/FATSTACK.vst3'
PRIOR = OUT.parent / 'static-color-id/arithmetic-comparison'
RATES = [44100, 48000, 96000]
FREQUENCIES = [6, 9, 13, 17, 21, 25, 29, 33, 37, 41, 45, 49, 55, 63,
               75, 91, 115, 149, 199, 271, 383, 607, 997, 1999, 4093, 8191, 12289, 17519]
COLORS = {'dense': [0., .04, .11, .23], 'impulse': [0., .04, .11], 'reserved': [.067]}
BOUNDARY = float.fromhex('0x1.4f8bp-17')


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def dump(path, value):
    assert not path.exists(), path
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def f32word(word):
    return np.float32(struct.unpack('<f', struct.pack('<I', word))[0])


def hp_coefficients(rate):
    # Fixed owned-model endpoints, used only to pre-emphasize an input waveform.
    if rate == 44100:
        result = []
        for increments in [[0x3cff7183, 0xbdfe5e50, None], [0x3cff2c09, 0xbdfe3b7e, None]]:
            values = [f32word(word) for word in [0x38529c89, 0x3ffd47f6, 0x3f7a9d15]]
            delta = [f32word(increments[0]), f32word(increments[1]),
                     np.float32(.00052487850189208984375 if not result else .000458776950836181640625)]
            for _ in range(32):
                values = [np.float32(a + b) for a, b in zip(values, delta)]
            result.append([float(x) for x in values])
        return result
    words = ([[0x3f7f8019, 0xbfff7ffc, 0x3f7f006c], [0x3f7f4040, 0xbfff4000, 0x3f7e8101]]
             if rate == 48000 else [[0x3f7fc004, 0xbfffbffd, 0x3f7f8016], [0x3f7fa00c, 0xbfff9ffc, 0x3f7f4039]])
    return [[float(f32word(word)) for word in row] for row in words]


def hp_response(rate, frequencies):
    z = np.exp(-2j * np.pi * np.asarray(frequencies) / rate)
    response = np.ones(len(z), complex)
    for b0, a1, a2 in hp_coefficients(rate):
        response *= b0 * (1 - 2*z + z*z) / (1 + a1*z + a2*z*z)
    return response


def case_name(color):
    return 'C' + str(color).replace('.', 'p')


def plan(product, kind):
    cases = []
    for color in COLORS[kind]:
        parameters = ({'0': 0., '1': color, '2': .5} if product == 'reference'
                      else {'Output': .8, 'Fatness': 0., 'Color': color, 'Gain': .5})
        cases.append({'name': case_name(color), 'parameters': parameters, 'events': []})
    return {'cases': cases}


def prepare():
    assert not (OUT / 'FROZEN-BEFORE.json').exists()
    rngs = {kind: np.random.default_rng(seed) for kind, seed in [('dense', 2026121587), ('reserved', 2026121591)]}
    phases = {kind: rng.uniform(-np.pi, np.pi, (2, len(FREQUENCIES))) for kind, rng in rngs.items()}
    signal_details = []
    for rate in RATES:
        t = np.arange(rate, dtype=np.float64) / rate
        weights = np.minimum(64., 1 / np.abs(hp_response(rate, FREQUENCIES)))
        for kind in ['dense', 'reserved']:
            period = np.column_stack([
                sum(weights[k] * np.sin(2*np.pi*frequency*t + phases[kind][channel, k])
                    for k, frequency in enumerate(FREQUENCIES)) for channel in [0, 1]])
            normalization = .125 / float(np.max(np.abs(period)))
            period = (period * normalization).astype(np.float32)
            audio = np.tile(period, (22, 1))
            folder = OUT / 'inputs' / kind / str(rate)
            folder.mkdir(parents=True)
            for label, data in [('full', audio), ('half', audio * np.float32(.5))]:
                wavfile.write(folder / (label + '.wav'), rate, data)
            signal_details.append({'kind': kind, 'rate': rate, 'period_frames': rate,
                                   'frames': len(audio), 'weights': weights.tolist(), 'normalization': normalization,
                                   'peak': float(np.max(np.abs(period))), 'period_audio_sha256': hashlib.sha256(period.tobytes()).hexdigest(),
                                   'HP_preemphasis_coefficients_b0_a1_a2': hp_coefficients(rate)})
        right = np.sin(2*np.pi*1009*t + .173) + np.sin(2*np.pi*11003*t + 1.413)
        right = (right * (.03125 / np.max(np.abs(right)))).astype(np.float32)
        audio = np.zeros((16*rate, 2), np.float32)
        audio[:, 1] = np.tile(right, 16)
        audio[8*rate, 0] = np.float32(-.125)
        folder = OUT / 'inputs/impulse' / str(rate)
        folder.mkdir(parents=True)
        for label, data in [('full', audio), ('half', audio * np.float32(.5))]:
            wavfile.write(folder / (label + '.wav'), rate, data)
        signal_details.append({'kind': 'impulse', 'rate': rate, 'frames': len(audio), 'impulse_frame': 8*rate,
                               'left_impulse': -.125, 'right_peak': float(np.max(np.abs(right))),
                               'right_period_audio_sha256': hashlib.sha256(right.tobytes()).hexdigest()})
    for product in ['reference', 'fatstack']:
        for kind in COLORS:
            dump(OUT / f'plan-{kind}-{product}.json', plan(product, kind))

    declaration = {
        'scope': 'New fixed-setting low-frequency identification and zero-left-state impulse study. Public audio/parameters only. No production changes, previous-knob modifiers, LUT, old-ramp endpoints, or proprietary code inspection.',
        'rates': RATES, 'block_size': 128, 'warmup_cycles': 0, 'parameters': 'F0, Gain normalized .5 (0 dB), Color fixed before first process with no events; FATSTACK Output normalized .8 is its exact anchored 0 dB.',
        'counts': {'dense_identification_per_plugin': 24, 'impulse_identification_per_plugin': 18,
                   'identification_actual_recordings': 84, 'reserved_per_plugin': 6, 'reserved_actual_recordings': 12, 'maximum_actual_recordings': 96},
        'reserved_policy': 'C=.067 plans and new-seed input bytes are frozen now; neither product is rendered on them until a general deterministic current-setting model/source is frozen. There is deliberately no reserved C0 output; known HP/scalar de-embedding is conditional.',
        'frequencies_hz': FREQUENCIES, 'dense_seed': 2026121587, 'reserved_seed': 2026121591,
        'phases_radians': {kind: value.tolist() for kind, value in phases.items()},
        'dense_input': 'One literal float32 one-second period, identically tiled 22 times. Before float conversion, amplitudes are min(64, 1/abs(fixed owned HP pair)) with one common normalization to peak .125 FS per rate/phase set. Stereo phases differ. Half input is exact float32 multiplication by .5.',
        'impulse_input': 'Left is exact +0 until one -.125 FS impulse at exactly 8 seconds, then exact +0 through 16 seconds. Right is one literal float32 one-second 1009/11003 Hz guard, phases .173/1.413 radians, common peak .03125 FS, tiled 16 times. Half scales the whole stereo waveform exactly by .5.',
        'signal_details': signal_details,
        'primary_score': 'Complete raw stereo baseline-vs-reference at original level and sample positions, including startup, every zero, guard and tail. Report exact words, max/RMS, relative RMS and count above 1e-6 FS. No fitted output gain, normalization, alignment, shift, latency correction or startup deletion.',
        'diagnostic_windows_seconds': {'dense_primary': [14, 22], 'dense_time_controls': [[2, 4], [10, 12]], 'impulse_left': [8, 16], 'right_cycles': [5, 6, 7, 8, 9, 10]},
        'guard_diagnostics': [
            'Verify product manifests, rates, block128, zero warmup, no events and exact requested normalized float bits. Every planned output must be finite and complete.',
            'Report full-versus2*half complete raw equality, errors and all diagnostic windows. A failure blocks a purely linear isolated interpretation; preserve it without changing levels or cases.',
            'Dense input/output after .25 seconds: report every 64-frame chunk per-channel and stereo peaks against measured activity boundary. Impulse guard: report right/stereo activity after .25 seconds; left inactivity before impulse is intentional.',
            'Report exact numeric/positive-zero left output before impulse. Nonzero pre-impulse output blocks the zero-left-state interpretation.',
            'Report right-cycle raw differences around the left impulse, baseline drift from cycles5->6 and6->7, then7->8 and8->9. Label no observable linked effect only if post-impulse max difference <= max(pre-impulse drift)+1e-7 FS and <=1e-6 FS. Tone amplitude/phase changes are diagnostic only; no fitted right gain is applied.',
            'Report every output peak and require <.2 FS. No waveform retuning or additional actual output under this lock.'
        ],
        'identification': 'Stable generic real biquad, five free coefficients through [log(fp),log(zeta),n0,n1,n2]; primary does not assume b1=a1. Fit complex C/C0 transfer at the 28 fixed tones, dense left/full14-22 seconds only. Other channels, times, half amplitude and zero-left impulse are diagnostic checks. Optional b1=a1 constrained diagnostic is labeled separately. Fixed bounds fp5..300Hz,zeta.05..5,n0-2..4,n1-20..20,n2.5..1.5. DC is extrapolated, not directly measured. Report all coefficient covariance, float-word uncertainty and identifiable combinations; do not force unique words.',
        'mechanism_models': 'Only already frozen H0, rejected H1, and rejected OLD-RAMP libraries may be reused as mechanism diagnostics. Any new model must be separately frozen before its outputs. Native H0 must reproduce all42 new actual baseline outputs exactly. Rejected models remain ineligible for promotion irrespective of a narrow transfer agreement.',
        'limitations': 'This is identification, not a sample-equality claim. A general source law needs complete raw unseen prediction and broader regressions; no per-setting coefficient interpolation or selection.'}
    dump(OUT / 'DECLARATION.json', declaration)

    def capture(command):
        result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True)
        return {'command': command, 'output': result.stdout}

    compiler = Path(subprocess.check_output(['xcrun', '--find', 'clang++'], text=True).strip())
    sdk = Path(subprocess.check_output(['xcrun', '--show-sdk-path'], text=True).strip())
    dump(OUT / 'TOOLCHAIN.json', {'scope': 'Current execution environment and exact reused native artifacts. No compiler is invoked to create a new model in this study; original build commands and frozen SDK/header copies are separately pinned. Current compiler version is not asserted to prove an unrecorded historical compiler version.',
         'python': sys.version, 'python_executable': sys.executable, 'platform': platform.platform(),
         'numpy': np.__version__, 'scipy': scipy.__version__, 'clang': capture([str(compiler), '--version']),
         'sdk_path': str(sdk), 'sdk_version': capture(['xcrun', '--show-sdk-version']),
         'reused_native_build_commands': json.loads((PRIOR / 'FROZEN-BEFORE.json').read_text())['builds']})
    files = [Path(__file__), OUT / 'analysis.py', OUT / 'DECLARATION.json', OUT / 'TOOLCHAIN.json', HOST,
             compiler, Path(sys.executable), REFERENCE / 'Contents/MacOS/SausageFattener',
             ROOT / 'measurements/refinement-v7-2026-12-15/candidate/Fatstack-v027.cpp',
             ROOT / 'desktop/PluginProcessor.cpp', ROOT / 'desktop/OfflineRender.cpp', ROOT / 'desktop/CMakeLists.txt',
             ROOT / 'tools/validate_idle_gate_regression_v5.py', ROOT / 'dist/0.2.7/SOURCE-SHA256.json', ROOT / 'dist/0.2.7/SHA256.json',
             PRIOR / 'FROZEN-BEFORE.json', PRIOR / 'broad1056/BUILD-FROZEN-BEFORE.json',
             sdk / 'SDKSettings.json', sdk / 'usr/include/c++/v1/__config']
    files += [p for root in [BASELINE, REFERENCE] for p in sorted(root.rglob('*')) if p.is_file()]
    files += [p for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts]
    files += [p for p in sorted((PRIOR / 'sdk').rglob('*')) if p.is_file()]
    files += [p for model in ['H0', 'H1', 'OLD-RAMP'] for p in sorted((PRIOR / 'native-build' / model).rglob('*')) if p.is_file()]
    for name in ['H0.cpp', 'H1.cpp', 'OLD-RAMP.cpp']:
        files.append(PRIOR / name)
    assert sha(BASELINE / 'Contents/MacOS/FATSTACK') == '56b19f3d84766a15e8809a541e651f0acbbf3c98674226fd660adcd4adb6ad12'
    assert sha(ROOT / 'measurements/refinement-v7-2026-12-15/candidate/Fatstack-v027.cpp') == 'ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
    assert sha(ROOT / 'desktop/PluginProcessor.cpp') == '9dfd6ca5538d1c3bfdd1eb94b2cdb39c750ffb99ab66ad951955ffafdc12fcc7'
    dump(OUT / 'FROZEN-BEFORE.json', {'status': 'BEFORE_ANY_NEW_ACTUAL_OR_NATIVE_OUTPUT', 'files': {str(p): sha(p) for p in sorted(set(files))}})
    print('Frozen 84 identification recordings and 12 unrendered reserved plans/inputs.', flush=True)


def check():
    lock = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    for filename, expected in lock['files'].items():
        assert sha(Path(filename)) == expected, filename
    return lock


def render(product):
    check()
    for rate in RATES:
        for kind in ['dense', 'impulse']:
            destination = OUT / 'renders' / product / f'{kind}-{rate}'
            assert not destination.exists(), destination
            command = [str(HOST), '--plugin', str(REFERENCE if product == 'reference' else BASELINE),
                       '--input', str(OUT / 'inputs' / kind / str(rate)), '--output', str(destination),
                       '--plan', str(OUT / f'plan-{kind}-{product}.json'), '--sample-rate', str(rate), '--block-size', '128']
            with (OUT / f'render-{product}-{kind}-{rate}.log').open('w') as log:
                result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
            check()
            dump(OUT / f'RENDER-{product}-{kind}-{rate}.json', {
                'command': command, 'returncode': result.returncode, 'frozen_before_sha256': sha(OUT / 'FROZEN-BEFORE.json'),
                'files': {str(p.relative_to(OUT)): sha(p) for p in sorted(destination.rglob('*')) if p.is_file()}})
            assert result.returncode == 0, command
            print(f'Rendered {product} {kind} {rate}.', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['prepare', 'render'])
    parser.add_argument('--product', choices=['reference', 'fatstack'], default='reference')
    arguments = parser.parse_args()
    prepare() if arguments.stage == 'prepare' else render(arguments.product)
