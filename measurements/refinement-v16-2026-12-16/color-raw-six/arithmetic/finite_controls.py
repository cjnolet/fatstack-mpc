#!/usr/bin/env python3
"""Standalone control/coefficient arithmetic only; never process or read audio.

The float public power port is adapted from FastApproxMath.h / Paul Mineiro's
fastapprox, BSD-3-Clause. Its complete copyright/conditions are retained in
THIRD_PARTY_NOTICES.txt beside this script. Other formulas mirror owned raw209.
"""
from functools import lru_cache
import argparse
import ctypes
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

OUT = Path(__file__).resolve().parent
IDENTITY = (1., 0., 0., 0., 0.)
DECAY = {44100: .99773406982421875, 48000: .997920989990234375, 96000: .99896240234375}
fmaf = None


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def create(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def f32(value):
    return struct.unpack('<f', struct.pack('<f', value))[0]


def bits(value):
    return struct.unpack('<I', struct.pack('<f', value))[0]


def from_bits(value):
    return struct.unpack('<f', struct.pack('<I', value))[0]


def add(a, b): return f32(a + b)
def sub(a, b): return f32(a - b)
def mul(a, b): return f32(a * b)
def div(a, b): return f32(a / b)


def initialize_standard_math_only():
    global fmaf
    assert hasattr(math, 'fma'), 'Use the pinned Python3.13 environment'
    # Resolve the public standard-math fmaf already linked in this process.
    # This is not a plugin, audio predictor, owned DSP library or new build.
    process = ctypes.CDLL(None)
    fmaf = process.fmaf
    fmaf.argtypes = [ctypes.c_float, ctypes.c_float, ctypes.c_float]
    fmaf.restype = ctypes.c_float


def public_exp2(p):
    offset = 1. if p < 0 else 0.
    clipped = -126. if p < -126. else p
    z = add(sub(clipped, f32(int(clipped))), offset)
    base = add(clipped, f32(121.2740575))
    curved = fmaf(z, f32(-1.49012907), base)
    value = add(curved, div(f32(27.7280233), sub(f32(4.84252568), z)))
    return from_bits(int(mul(value, 8388608.)))


def public_log2(x):
    raw = bits(x)
    mantissa = from_bits((raw & 0x007fffff) | 0x3f000000)
    y = mul(f32(raw), 1.1920928955078125e-7)
    first = fmaf(mantissa, f32(-1.498030302), sub(y, f32(124.22551499)))
    return add(first, div(f32(-1.72587999), add(mantissa, f32(.3520887068))))


def frequency(color):
    if color <= 0:
        return 40.
    power = public_exp2(mul(f32(3.219), public_log2(f32(color))))
    return fmaf(6680., power, 40.)


def smooth(state, target, decay):
    next_state = fmaf(decay, sub(state, target), target)
    return target if next_state == state else next_state


@lru_cache(maxsize=None)
def target(rate, hz, gain):
    w = (2 * math.pi) * min(hz, rate * .45) / rate
    sine, cosine = math.sin(w), math.cos(w)
    amplitude = math.pow(10., gain / 40.)
    alpha = sine * math.sinh((math.log(2.) / 2) * 1.893 * w / sine)
    scale = 1 / (1 + alpha / amplitude)
    return (math.fma(alpha, amplitude, 1.) * scale, -2 * cosine * scale,
            math.fma(-alpha, amplitude, 1.) * scale, -2 * cosine * scale,
            (1 - alpha / amplitude) * scale)


def ulp(value):
    if abs(value) < math.ldexp(1., -126):
        return math.ldexp(1., -149)
    return math.ldexp(1., math.frexp(abs(value))[1] - 24)


def describe(coefficients, intended):
    b0, b1, b2, a1, a2 = coefficients
    denominator, numerator = 1 + a1 + a2, b0 + b1 + b2
    margins = [denominator, 1 - a1 + a2, 1 - abs(a2)]
    return {'coefficients': list(coefficients), 'float_bits': [bits(x) for x in coefficients],
        'finite': all(math.isfinite(x) for x in coefficients), 'Jury_margins': margins,
        'strictly_stable': min(margins) > 0, 'DC_denominator': denominator,
        'DC_numerator': numerator, 'DC_ratio_if_defined': numerator / denominator if denominator != 0 else None,
        'denominator_in_2_minus24_units': denominator * 2.**24,
        'numerator_in_2_minus24_units': numerator * 2.**24,
        'intended_target_minus_current_float_ULP': [(t - x) / ulp(x) for x, t in zip(coefficients, intended)]}


def positive_controls(declaration):
    rows, all_pass = [], True
    for expected in declaration['saved_target_positive_controls']:
        color, rate = expected['color'], expected['rate']
        hz, gain = frequency(color), f32(8 * color)
        actual = target(rate, hz, gain)
        same = (bits(hz) == expected['frequency_bits'] and bits(gain) == expected['gain_bits']
                and all(struct.pack('<d', a) == struct.pack('<d', b)
                        for a, b in zip(actual, expected['double_coefficients'])))
        all_pass &= same
        rows.append({'color': color, 'rate': rate, 'target_frequency': hz, 'target_gain': gain,
            'double_coefficients': list(actual), 'exact_saved_target_reproduction': same})
    control_rows = []
    for expected in declaration['saved_control_positive_controls']:
        rate = expected['rate']; hz, gain = expected['initial_frequency'], expected['initial_gain']
        first_hz = first_gain = None
        for count in range(1, 20 * rate + 1):
            hz = smooth(hz, expected['target_frequency'], DECAY[rate])
            gain = smooth(gain, expected['target_gain'], DECAY[rate])
            if first_hz is None and hz == expected['target_frequency']: first_hz = count
            if first_gain is None and gain == expected['target_gain']: first_gain = count
            if first_hz is not None and first_gain is not None:
                break
        same = (first_hz == expected['frequency_first_equals_target_update_count']
                and first_gain == expected['gain_first_equals_target_update_count'])
        all_pass &= same
        control_rows.append({'rate': rate, 'color': expected['color'], 'initial': expected['initial'],
            'frequency_first_equals_target_update_count': first_hz,
            'gain_first_equals_target_update_count': first_gain, 'exact_saved_control_reproduction': same,
            'post_convergence_skip_justification': 'State==target is an exact fixed point of the declared FMA/snap recurrence.'})
    return {'all_pass': bool(all_pass), 'targets': rows, 'controls': control_rows}


class CoefficientProgram:
    def __init__(self, graph):
        self.graph = graph
        self.current = self.previous = self.intended = IDENTITY
        self.delta = (0.,) * 5

    def sample(self, rate, hz, gain, frame, first_activation):
        current_target = None
        if frame % 32 == 0:
            current_target = target(rate, hz, gain)
            origin = self.current if self.graph == 'double_target_minus_float_current' else self.previous
            self.delta = tuple((t - p) / 32 for t, p in zip(current_target, origin))
            self.previous = current_target
            self.intended = current_target
        if first_activation:
            current_target = target(rate, hz, gain)
            self.intended = self.previous = current_target
            self.current = tuple(f32(x) for x in current_target)
            self.delta = (0.,) * 5
        used = self.current
        self.current = tuple(f32(x + d) for x, d in zip(self.current, self.delta))
        return used

    def stationary(self, exact_target):
        if self.intended != exact_target:
            return False
        if self.graph == 'double_target_minus_double_previous':
            return self.previous == exact_target and self.delta == (0.,) * 5
        next_delta = tuple((t - x) / 32 for t, x in zip(exact_target, self.current))
        return (self.previous == exact_target and self.delta == next_delta
                and all(f32(x + d) == x for x, d in zip(self.current, self.delta)))


def simulate(history, graph):
    rate, inspections = history['rate'], history['inspect_frames']
    events = {row['frame']: row['color'] for row in history['color_events']}
    color, hz, gain, frame = history['initial_color'], 40., 0., 0
    requested_hz, requested_gain = frequency(color), f32(8 * color)
    program, records, skipped = CoefficientProgram(graph), [], []
    inspections_set = set(inspections)
    boundaries = sorted(set(inspections) | set(events) | {history['first_activation_frame']}
                        | {row['frame'] for row in history['public_events']})
    while frame <= inspections[-1]:
        if frame in events:
            color = events[frame]
            requested_hz, requested_gain = frequency(color), f32(8 * color)
        hz = smooth(hz, requested_hz, DECAY[rate])
        gain = smooth(gain, requested_gain, DECAY[rate])
        used = program.sample(rate, hz, gain, frame, frame == history['first_activation_frame'])
        if frame in inspections_set:
            record = {'frame': frame, 'phase32': frame % 32, 'frequency_state': hz, 'gain_state': gain,
                'controls_exact_target': hz == requested_hz and gain == requested_gain,
                'current_used': describe(used, target(rate, hz, gain)),
                'stored_target_double': list(program.intended), 'stored_previous_target_double': list(program.previous),
                'stored_delta_double': list(program.delta), 'current_after_add': list(program.current)}
            records.append(record)
        next_frame = frame + 1
        if hz == requested_hz and gain == requested_gain and program.stationary(target(rate, hz, gain)):
            future = [point for point in boundaries if point > frame]
            stop = min(future) if future else inspections[-1] + 1
            if stop > next_frame:
                skipped.append({'begin': next_frame, 'end': stop,
                    'reason': 'All non-counter states provably fixed under unchanged controls; jump stops before every event, activation and inspection.'})
                next_frame = stop
        frame = next_frame
    result = {'history': history['name'], 'graph': graph, 'records': records, 'exact_fixed_state_skips': skipped}
    if history.get('observed_C1'):
        actual = records[-1]['current_used']['float_bits']
        observed = history['observed_C1']
        result['old_coefficient_comparison'] = {
            'status': observed['status'], 'observed_bits': observed['bits'], 'predicted_float_bits': actual,
            'raw_word_differences_predicted_minus_observed': [p - o for p, o in zip(actual, observed['bits'])],
            'all5_words_equal': actual == observed['bits'], 'b0_word_equal': actual[0] == observed['bits'][0],
            'conditional_not_full_plugin_accuracy': True}
    return result


def run():
    lock = json.loads((OUT / 'FROZEN-BEFORE-CONTROLS.json').read_text())
    for path, expected in lock['files'].items():
        assert sha(path) == expected, path
    declaration = json.loads((OUT / 'DECLARATION.json').read_text())
    approval = json.loads((OUT / 'ROOT-REVIEW.json').read_text())
    assert approval['frozen_before_sha256'] == sha(OUT / 'FROZEN-BEFORE-CONTROLS.json')
    assert approval['coefficient_only_public_math_allowed'] is True
    assert not (OUT / 'CONTROL-RESULTS.json').exists()
    initialize_standard_math_only()
    checks = positive_controls(declaration)
    create(OUT / 'POSITIVE-CONTROLS.json', checks)
    if not checks['all_pass']:
        create(OUT / 'CONTROL-RESULTS.json', {'status': 'STOP_PORT_POSITIVE_CONTROL_FAILURE', 'positive_controls': checks,
            'no_recurrence_predictions_after_failed_port_guard': True})
        return
    results = []
    for history in declaration['histories']:
        for graph in declaration['graphs']:
            results.append(simulate(history, graph))
    for path, expected in lock['files'].items():
        assert sha(path) == expected, path
    create(OUT / 'CONTROL-RESULTS.json', {'scope': 'Frozen finite controls and coefficients only, using public system standard math. No audio, DSP/plugin library, compiler, fit or production candidate.',
        'freeze_sha256': sha(OUT / 'FROZEN-BEFORE-CONTROLS.json'),
        'root_review_sha256': sha(OUT / 'ROOT-REVIEW.json'), 'positive_controls_all_exact': True,
        'results': results, 'all_source_and_operand_hashes_unchanged': True,
        'V11_failed_silent_first_extraction_gate_unchanged': True,
        'no_bandwidth_target_or_endpoint_selected': True})
    print(json.dumps({'histories': len(declaration['histories']), 'graphs': len(declaration['graphs']),
                      'control_results_sha256': sha(OUT / 'CONTROL-RESULTS.json')}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('command', choices=('run',))
    parser.parse_args(); run()
