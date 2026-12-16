#!/usr/bin/env python3
"""One frozen shared-algebra coefficient calculation; no audio or DSP library."""
from fractions import Fraction
from functools import lru_cache
import argparse
import hashlib
import importlib.util
import json
import math
import operator
from pathlib import Path
import struct

OUT = Path(__file__).resolve().parent
PRIOR = OUT.parent / 'color-state-law'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
def create(name, value):
    with (OUT / name).open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def nodes(rate, hz, gain):
    # Exact same canonical prefix as the closed coefficient calculator.
    w = (2 * math.pi) * min(hz, rate * .45) / rate
    sine, cosine = math.sin(w), math.cos(w)
    amplitude = math.pow(10., gain / 40.)
    alpha = sine * math.sinh((math.log(2.) / 2) * 1.893 * w / sine)
    return amplitude, alpha, cosine


def factor_from_nodes(amplitude, alpha, cosine):
    # One explicit, noncontracted binary64 operation graph. No order variants.
    u = alpha / amplitude
    scale = 1 / (1 + u)
    a2 = (1 - u) * scale
    gain_product = amplitude * amplitude
    gain_difference = gain_product - 1
    first_product = gain_difference * u
    k = first_product * scale
    b0 = 1 + k
    a1 = (-2 * cosine) * scale
    b1 = a1
    b2 = a2 - k
    return b0, b1, b2, a1, a2


@lru_cache(maxsize=None)
def shared_target(rate, hz, gain):
    return factor_from_nodes(*nodes(rate, hz, gain))


def rounded_rational(operation, a, b):
    # Independent integer-rational evaluation followed by correctly rounded
    # binary64 conversion; no ordinary float arithmetic for this operation.
    return float(operation(Fraction(a), Fraction(b)))


def independently_rounded_suffix(amplitude, alpha, cosine):
    add = lambda a, b: rounded_rational(operator.add, a, b)
    sub = lambda a, b: rounded_rational(operator.sub, a, b)
    mul = lambda a, b: rounded_rational(operator.mul, a, b)
    div = lambda a, b: rounded_rational(operator.truediv, a, b)
    u = div(alpha, amplitude)
    scale = div(1, add(1, u))
    a2 = mul(sub(1, u), scale)
    k = mul(mul(sub(mul(amplitude, amplitude), 1), u), scale)
    a1 = mul(mul(-2, cosine), scale)
    return add(1, k), a1, sub(a2, k), a1, a2


def invariant_guards(declaration):
    rows = []
    for point in declaration['shared_algebra_guard_points']:
        rate, hz, gain = point['rate'], point['frequency'], point['gain']
        a, alpha, cosine = nodes(rate, hz, gain)
        actual = shared_target(rate, hz, gain)
        independent = independently_rounded_suffix(a, alpha, cosine)
        aq, pq, cq = Fraction(a), Fraction(alpha), Fraction(cosine)
        uq = pq / aq
        sq = 1 / (1 + uq)
        a2q = (1 - uq) * sq
        kq = (aq * aq - 1) * uq * sq
        factored = (1 + kq, -2 * cq * sq, a2q - kq, -2 * cq * sq, a2q)
        legacy = ((1 + pq * aq) / (1 + pq / aq), -2 * cq / (1 + pq / aq),
                  (1 - pq * aq) / (1 + pq / aq), -2 * cq / (1 + pq / aq),
                  (1 - pq / aq) / (1 + pq / aq))
        same_rounding = all(struct.pack('<d', x) == struct.pack('<d', y) for x, y in zip(actual, independent))
        identities = {'exact_rational_RBJ_equivalence': factored == legacy,
            'exact_rational_DC_unity_identity': factored[0] + factored[2] == 1 + factored[4],
            'exact_rational_b1_equals_a1': factored[1] == factored[3],
            'independent_integer_RNE_reproduces_all_alternative_double_words': same_rounding,
            'alternative_b1_a1_double_words_equal': struct.pack('<d', actual[1]) == struct.pack('<d', actual[3]),
            'finite': all(math.isfinite(x) for x in actual),
            'strict_Jury_stability_at_guard_point': min(1 + actual[3] + actual[4],
                1 - actual[3] + actual[4], 1 - abs(actual[4])) > 0}
        if gain == 0:
            identities['IEEE_zero_gain_exact_identity_target'] = (actual[0] == 1
                and struct.pack('<d', actual[1]) == struct.pack('<d', actual[3])
                and struct.pack('<d', actual[2]) == struct.pack('<d', actual[4]))
        # A nonzero residual is retained rather than forced to zero. The shared
        # real algebra does not guarantee exact unity after every IEEE rounding.
        identity_residual = Fraction(actual[0]) + Fraction(actual[2]) - 1 - Fraction(actual[4])
        rows.append({'point': point, 'passes': identities, 'all_pass': all(identities.values()),
            'alternative_double_coefficients': list(actual),
            'binary64_DC_identity_residual_exact_fraction': {'numerator': identity_residual.numerator,
                                                            'denominator': identity_residual.denominator}})
    return {'all_pass': all(row['all_pass'] for row in rows), 'rows': rows,
        'no_alternative_equals_canonical_double_word_requirement': True,
        'no_numeric_tolerance_or_parameter_fit': True}


def run():
    lock = read(OUT / 'FROZEN-BEFORE-CONTROLS.json')
    for path, expected in lock['files'].items():
        assert sha(path) == expected, path
    review = read(OUT / 'ROOT-REVIEW.json')
    assert review['frozen_before_sha256'] == sha(OUT / 'FROZEN-BEFORE-CONTROLS.json')
    assert review['one_shared_algebra_coefficient_graph_allowed'] is True
    assert not (OUT / 'FACTOR-RESULTS.json').exists()
    declaration = read(OUT / 'DECLARATION.json')
    spec = importlib.util.spec_from_file_location('frozen_v12_coefficient_program', PRIOR / 'finite_controls.py')
    program = importlib.util.module_from_spec(spec); spec.loader.exec_module(program)
    program.initialize_standard_math_only()
    baseline = program.positive_controls(read(PRIOR / 'DECLARATION.json'))
    create('BASELINE-POSITIVE-CONTROLS.json', baseline)
    if not baseline['all_pass']:
        create('FACTOR-RESULTS.json', {'status': 'STOP_CANONICAL_BASELINE_PORT_FAILURE',
                                     'no_alternative_prediction': True})
        return
    guards = invariant_guards(declaration)
    create('SHARED-ALGEBRA-GUARDS.json', guards)
    if not guards['all_pass']:
        create('FACTOR-RESULTS.json', {'status': 'STOP_SHARED_ALGEBRA_GUARD_FAILURE',
                                     'no_recurrence_prediction': True})
        return
    canonical_target = program.target
    # One whole target-function binding, shared by all coefficients/histories.
    # The closed program source, state transitions and observations are intact.
    program.target = shared_target
    rows = []
    for history in declaration['histories']:
        row = program.simulate(history, 'double_target_minus_double_previous')
        deltas = []
        for record in row['records']:
            old = canonical_target(history['rate'], record['frequency_state'], record['gain_state'])
            new = shared_target(history['rate'], record['frequency_state'], record['gain_state'])
            deltas.append({'frame': record['frame'], 'canonical_double_target': list(old),
                'shared_algebra_double_target': list(new), 'alternative_minus_canonical_double': [b - a for a, b in zip(old, new)],
                'canonical_double_hex': [x.hex() for x in old], 'alternative_double_hex': [x.hex() for x in new]})
        row['both_double_targets_and_deltas'] = deltas
        rows.append(row)
    c1 = {row['history']: row['old_coefficient_comparison'] for row in rows if 'old_coefficient_comparison' in row}
    b0_all = all(row['b0_word_equal'] for row in c1.values())
    loop_names = ['C1_immediate_no_loop', 'C1_immediate_one_loop', 'C1_immediate_four_loops']
    predicted = [c1[name]['predicted_float_bits'][0] for name in loop_names]
    necessary = {'all4_old_direct_C1_b0_words_exact': b0_all,
        'no_unobserved_b0_walk_across_declared_loops': len(set(predicted)) == 1,
        'all_frozen_inspection_vectors_finite_and_stable': all(record['current_used']['finite']
            and record['current_used']['strictly_stable'] for row in rows for record in row['records'])}
    for path, expected in lock['files'].items():
        assert sha(path) == expected, path
    create('FACTOR-RESULTS.json', {'status': 'ONE_FROZEN_SHARED_ALGEBRA_COEFFICIENT_GRAPH_EVALUATED',
        'canonical_baseline_positives_exact': True, 'independent_shared_algebra_guards_pass': True,
        'necessary_old_C1_constraints': necessary, 'necessary_constraints_all_pass': all(necessary.values()),
        'new_C25_and_silent_C1_vectors_are_predictions_not_measured_targets': True,
        'no_old_failed_gate_or_family_overwritten': True, 'rows': rows,
        'all_frozen_files_unchanged': True,
        'no_audio_model_build_DSP_plugin_extraction_fit_endpoint_correction_product_Git_UI_device_action': True})
    print(json.dumps({'histories': len(rows), 'necessary_constraints': necessary,
                      'results_sha256': sha(OUT / 'FACTOR-RESULTS.json')}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('command', choices=('run',))
    parser.parse_args(); run()
