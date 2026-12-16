#!/usr/bin/env python3
"""Freeze a source-only finite-control comparison before scalar execution."""
import hashlib
import json
from pathlib import Path
import platform
import shutil
import struct
import sys

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[2]
ACTIVE = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
RAW = '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
def bits(x): return struct.unpack('<I', struct.pack('<f', x))[0]
def create(name, value):
    with (OUT / name).open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    assert not (OUT / 'FROZEN-BEFORE-CONTROLS.json').exists()
    assert not (OUT / 'ROOT-REVIEW.json').exists() and not (OUT / 'CONTROL-RESULTS.json').exists()
    assert sha(ACTIVE / 'plugins/Fatstack/src/Fatstack.cpp') == RAW
    prior = read(OUT / 'PRIOR-AUDIT.json')
    for path, expected in prior['files_sha256'].items():
        assert sha(path) == expected, path
    static_path = REPO / 'measurements/refinement-v7-2026-12-15/static-color/RESULTS.json'
    static = read(static_path)
    target_controls, control_controls = [], []
    for row in static['rows']:
        target_controls.append({'color': row['native_color_double_fraction'], 'rate': row['rate'],
            'frequency_bits': bits(row['target_frequency_float_hz']), 'gain_bits': bits(row['target_color_gain_float_dB']),
            'double_coefficients': row['c6_double_target_coefficients']})
        for history in row['source_control_convergence']:
            initial_color = 0. if history['initial_extreme'] == 'C0' else 1.
            control_controls.append({'color': row['native_color_double_fraction'], 'rate': row['rate'],
                'initial': history['initial_extreme'], 'initial_frequency': 40. if initial_color == 0 else 6720.05078125,
                'initial_gain': 0. if initial_color == 0 else 8.,
                'target_frequency': row['target_frequency_float_hz'], 'target_gain': row['target_color_gain_float_dB'],
                'frequency_first_equals_target_update_count': history['frequency_first_equals_target_frame'],
                'gain_first_equals_target_update_count': history['gain_first_equals_target_frame']})
    supported_path = REPO / 'measurements/refinement-v6-2026-12-15/color-isolation/float-kernel/SUPPORTED-C1.json'
    loop_path = REPO / 'measurements/refinement-v6-2026-12-15/color-closed-loop/SUMMARY.json'
    plan_path = REPO / 'measurements/refinement-v6-2026-12-15/color-closed-loop/plan-immediate.json'
    loops, plans = read(loop_path), read(plan_path)
    histories = []
    for observed in loops['histories']:
        name = observed['history']
        plan = next(case for case in plans['cases'] if case['name'] == name + '_quarter')
        cold = observed['family'] == 'immediate'
        vector = [observed['b0_bits'], observed['a1_equation_center_bits'], observed['b2_equation_center_bits'],
                  observed['a1_equation_center_bits'], observed['a2_equation_center_bits']]
        status = 'Direct b0; remaining coordinates are conditional equation centers, not exact newly validated words.'
        if cold and name == 'no_loop':
            vector = read(supported_path)['model']['bits']
            status = 'Supported conditional cold C1 vector under float DFI/FMA; endpoint, not intended target.'
        histories.append({'name': 'C1_' + observed['family'] + '_' + name, 'rate': 96000,
            'initial_color': 1., 'first_activation_frame': 0 if cold else 72000,
            'inspect_frames': [240000, 480000], 'public_events': plan['events'],
            'color_events': [{'frame': e['frame'], 'color': e['parameters']['1']} for e in plan['events'] if '1' in e['parameters']],
            'observed_C1': {'bits': vector, 'status': status}})
    histories.append({'name': 'C1_silent8_no_extracted_reference_vector', 'rate': 96000,
        'initial_color': 1., 'first_activation_frame': 768000, 'color_events': [],
        'inspect_frames': [768000, 768032, 1008000],
        'public_events': [{'frame': 936000, 'parameters': {'Gain': 'same public bin'}}],
        'measurement_limit': 'V11 gate remains failed; no inferred silent-first coefficient vector is supplied.'})
    for rate in (44100, 48000, 96000):
        for label, wake in [('cold', 0), ('silent8', 8 * rate)]:
            histories.append({'name': f'C25_{rate}_{label}', 'rate': rate,
                'initial_color': .25, 'first_activation_frame': wake, 'color_events': [], 'public_events': [],
                'inspect_frames': [wake, wake + 32, wake + rate // 10, wake + rate, wake + 5 * rate // 2],
                'measurement_limit': 'Pure source prediction. No unique measured C25 coefficient vector or audio score is supplied.'})
    declaration = {'status': 'FROZEN_SOURCE_ONLY_COEFFICIENT_PLAN_STOP_FOR_ROOT_REVIEW',
        'canonical_raw_sha256': RAW,
        'graphs': ['double_target_minus_float_current', 'double_target_minus_double_previous'],
        'primary_missing_interaction': 'double_target_minus_double_previous',
        'negative_control': 'double_target_minus_float_current; conditional fixed-target C1 stall bound retained.',
        'program': {'target': 'Canonical double colorFilter unchanged: standard math/amplitude, explicit numerator FMA, BW1.893, same normalization.',
            'controls': 'Frequency/gain float FMA, measured decay, stagnation snap; evaluated before target each sample.',
            'epoch': 'Global frame32 from reset; never reset per host call/activation; all states advance during sleep.',
            'current': 'Float only for accumulated variants; round32(double(C)+double(D)) after emitting current.',
            'delta': '(T-double(C))/32 or(T-P)/32 in double; P=T after update; no float target/delta rounding.',
            'first_activation': 'At declared raw activation: T=P=calc(current smoothed controls), C=round32(T), D=0.',
            'endpoint': 'No32-frame endpoint snap; retain measured control stagnation snap.',
            'no_op_events': 'Recorded, but do not alter a global control/coefficient program when knob values are unchanged.',
            'fixed_state_shortcut': 'Skip only when all non-counter states are provably fixed; stop before every event, first activation and inspection.'},
        'arithmetic': {'binary32': 'struct IEEE754 little-endian storage; ordinary float operations round after each named operation; public system fmaf for true single FMA.',
            'binary64': 'Python binary64 operations and public math.fma/sin/cos/log/sinh/pow on the same Mac.',
            'library': 'ctypes.CDLL(None).fmaf resolves public standard math already in process. No owned/plugin/audio DSP library loaded.',
            'port_guard': 'Require exact all saved target doubles, control target words and first-convergence update counts; if any fails retain failure and stop before new recurrence predictions.'},
        'saved_target_positive_controls': target_controls, 'saved_control_positive_controls': control_controls,
        'histories': histories,
        'comparison_policy': 'Every graph/history result retained. C1 vector constraints conditional on old float-audio kernel; loop centers remain centers. C25 results are source predictions, not observed coefficients. No audio/fit/BW/endpoint/setting correction.',
        'root_review_required_before_standard_math_execution': True,
        'V11_failed_silent_first_gate_and_all_prior_failures_unchanged': True,
        'no_new_plugin_reference_audio_build_or_product_Git_UI_device_action': True}
    create('DECLARATION.json', declaration)
    for source, name in [(ACTIVE / 'plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt', 'THIRD_PARTY_NOTICES.txt'),
                         (ACTIVE / 'LICENSE', 'LICENSE')]:
        assert not (OUT / name).exists(); shutil.copy2(source, OUT / name)
    pins = dict(prior['files_sha256'])
    for path in [OUT / 'PRIOR-AUDIT.json', OUT / 'PROPOSAL.md', OUT / 'finite_controls.py',
                 OUT / 'DECLARATION.json', OUT / 'THIRD_PARTY_NOTICES.txt', OUT / 'LICENSE', Path(__file__),
                 Path(sys.executable).resolve(), static_path, supported_path, loop_path, plan_path]:
        pins[str(path)] = sha(path)
    create('FROZEN-BEFORE-CONTROLS.json', {'status': 'PREDECLARED_BEFORE_ANY_NEW_CONTROL_OR_COEFFICIENT_CALCULATION',
        'files': pins, 'scope': 'No audio/kernel/model calculation, compilation, plugin/DSP load or production change.',
        'environment': {'python': sys.version, 'platform': platform.platform()},
        'root_review_schema': {'frozen_before_sha256': 'SHA256ofthisfile', 'coefficient_only_public_math_allowed': True},
        'new_predictions_absent': not (OUT / 'CONTROL-RESULTS.json').exists()})
    print(json.dumps({'histories': len(histories), 'graphs': len(declaration['graphs']),
        'freeze_sha256': sha(OUT / 'FROZEN-BEFORE-CONTROLS.json'), 'no_new_control_or_coefficient_prediction': True}))


if __name__ == '__main__':
    main()
