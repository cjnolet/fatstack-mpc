"""Independent exact arithmetic on the documented V12 one-step witness only.

No WAV, plugin, candidate or measured zero trajectory is loaded. This diagnostic
does not identify the insertion point, numerator or private arithmetic/state.
"""
from fractions import Fraction as Q
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent


def power2(exponent):
    return Q(1 << exponent) if exponent >= 0 else Q(1, 1 << (-exponent))


def exact(word):
    sign = -1 if word & 0x80000000 else 1
    exponent = (word >> 23) & 255
    mantissa = word & 0x7fffff
    assert exponent != 255
    return sign * (mantissa * power2(-149) if exponent == 0
                   else ((1 << 23) + mantissa) * power2(exponent - 150))


def rounded_integer(value):
    quotient, remainder = divmod(value.numerator, value.denominator)
    return quotient + int(2 * remainder > value.denominator or
                          (2 * remainder == value.denominator and quotient & 1))


def rne(value):
    value = Q(value)
    if value == 0:
        return 0
    sign = 0x80000000 if value < 0 else 0
    value = abs(value)
    exponent = value.numerator.bit_length() - value.denominator.bit_length()
    if value < power2(exponent):
        exponent -= 1
    if exponent < -126:
        return sign | rounded_integer(value / power2(-149))
    mantissa = rounded_integer(value / power2(exponent - 23))
    if mantissa == 1 << 24:
        mantissa >>= 1
        exponent += 1
    if exponent > 127:
        return sign | 0x7f800000
    return sign | ((exponent + 127) << 23) | (mantissa - (1 << 23))


def rank(word):
    return (~word) & 0xffffffff if word & 0x80000000 else word ^ 0x80000000


def unrank(position):
    return (~position) & 0xffffffff if position < 0x80000000 else position ^ 0x80000000


def cell(word):
    assert 0 < ((word >> 23) & 255) < 255
    position = rank(word)
    return ((exact(unrank(position - 1)) + exact(word)) / 2,
            (exact(word) + exact(unrank(position + 1))) / 2,
            not bool(word & 1), not bool(word & 1))


def first_rank(predicate):
    low, high = 0x00800000, 0xff800000
    while low < high:
        middle = (low + high) // 2
        if predicate(exact(unrank(middle))):
            high = middle
        else:
            low = middle + 1
    return low


def show_interval(lower, upper, low_closed, high_closed):
    return dict(low_exact=str(lower), high_exact=str(upper),
                low_closed=low_closed, high_closed=high_closed)


def contains(interval, value):
    low, high, low_closed, high_closed = interval
    return (value > low or (low_closed and value == low)) and (
        value < high or (high_closed and value == high))


def intersect(a, b):
    lower, upper = max(a[0], b[0]), min(a[1], b[1])
    lc = (a[2] if lower == a[0] else True) and (b[2] if lower == b[0] else True)
    hc = (a[3] if upper == a[1] else True) and (b[3] if upper == b[1] else True)
    return None if lower > upper or (lower == upper and not (lc and hc)) else (lower, upper, lc, hc)


def main():
    declaration = json.loads((HERE / 'DECLARED-BEFORE-MATH.json').read_text())
    source_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    assert declaration['source_sha256'] == source_sha
    # Standalone signed finite IEEE/RNE controls; no inherited math import.
    controls = [
        (Q(0), 0), (Q(1), 0x3f800000), (Q(-1), 0xbf800000),
        (power2(-149), 1), (power2(-126), 0x00800000),
        (Q(1) + power2(-24), 0x3f800000),
        (Q(1) + 3 * power2(-24), 0x3f800002),
        (-Q(1) - power2(-24), 0xbf800000),
    ]
    assert all(rne(x) == wanted for x, wanted in controls)
    u = Q(11212327, 1 << 55)
    w = Q(14249349, 1 << 55)
    a1, a2 = exact(3221144694), exact(1065192668)
    expected, observed = 0x2f7a5b5e, 0x2f7a5b5a
    first_exact = -a1 * u
    first_word = rne(first_exact)
    first_value = exact(first_word)
    final_exact = first_value - a2 * w
    predicted = rne(final_exact)
    assert predicted == expected
    output_cell = cell(observed)
    # Complete real/Float first-intermediate preimage for the observed output.
    intermediate_cell = (output_cell[0] + a2 * w,
                         output_cell[1] + a2 * w, *output_cell[2:])
    first = first_rank(lambda x: x > intermediate_cell[0] or
                       (x == intermediate_cell[0] and intermediate_cell[2]))
    stop = first_rank(lambda x: x > intermediate_cell[1] or
                      (x == intermediate_cell[1] and not intermediate_cell[3]))
    assert stop - first <= 16
    bias_prior = (19342813 * power2(-84), 19342815 * power2(-84), False, False)
    bias_float = 0x219392ef
    assert contains(bias_prior, exact(bias_float))
    low_rank = first_rank(lambda x: x > bias_prior[0])
    stop_rank = first_rank(lambda x: x >= bias_prior[1])
    assert [unrank(r) for r in range(low_rank, stop_rank)] == [bias_float]
    rows = []
    for position in range(first, stop):
        intermediate = unrank(position)
        assert rne(exact(intermediate) - a2 * w) == observed
        rounding_cell = cell(intermediate)
        forcing_cell = (rounding_cell[0] - first_exact,
                        rounding_cell[1] - first_exact, *rounding_cell[2:])
        models = {}
        for sign in (1, -1):
            signed_prior = bias_prior if sign == 1 else (
                -bias_prior[1], -bias_prior[0], bias_prior[3], bias_prior[2])
            shared = intersect(forcing_cell, signed_prior)
            signed_float = sign * exact(bias_float)
            forced_first = rne(first_exact + signed_float)
            forced_output = rne(exact(forced_first) - a2 * w)
            models[str(sign)] = dict(
                prior_intersects_required_pre_first_feedback_addend=shared is not None,
                intersection=None if shared is None else show_interval(*shared),
                fixed_Float_addend_is_in_required_cell=contains(forcing_cell, signed_float),
                fixed_Float_forced_first_word=f'{forced_first:08x}',
                fixed_Float_forced_output_word=f'{forced_output:08x}')
        rows.append(dict(first_intermediate_word=f'{intermediate:08x}',
                         required_pre_first_feedback_addend=show_interval(*forcing_cell),
                         signed_addend_tests=models))
    unforced_cell = cell(first_word)
    report = dict(
        status='DOCUMENTED_WITNESS_EXACT_ARITHMETIC_ONLY',
        source_sha256=source_sha,
        declaration_sha256=hashlib.sha256((HERE / 'DECLARED-BEFORE-MATH.json').read_bytes()).hexdigest(),
        independent_RNE_controls=len(controls),
        u_exact=str(u), w_exact=str(w), a1_exact=str(a1), a2_exact=str(a2),
        unforced_first_exact=str(first_exact), unforced_first_word=f'{first_word:08x}',
        unforced_first_is_exact_midpoint=first_exact in unforced_cell[:2],
        first_exact_minus_lower_rounding_boundary=str(first_exact - unforced_cell[0]),
        upper_rounding_boundary_minus_first_exact=str(unforced_cell[1] - first_exact),
        predicted_word=f'{predicted:08x}', observed_word=f'{observed:08x}',
        absolute_output_difference=str(abs(exact(predicted) - exact(observed))),
        complete_required_real_first_intermediate_cell=show_interval(*intermediate_cell),
        complete_required_Float_first_intermediate_rank_halfopen=[first, stop],
        complete_required_Float_first_intermediates=rows,
        prior_b_interval=show_interval(*bias_prior),
        unique_binary32_b_in_prior_interval=f'{bias_float:08x}',
        prior_does_not_identify_binary64_value_or_insertion_point=True,
        no_input_floor_or_numerator_model_tested=True,
        no_actual_WAV_read_build_renderer_or_private_source=True,
        no_coefficient_search_fit_or_source_candidate_change=True,
        scope='One additive c before the first feedback rounding is a diagnostic, not the declared input-floor placement. Input-floor graph has unobserved numerator/delayed floor terms and requires its own complete source predictions.')
    with (HERE / 'WITNESS-MATH.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'complete_first_intermediate_words':stop-first,
                      'predicted_word':report['predicted_word'],
                      'observed_word':report['observed_word'],
                      'unforced_first_is_exact_midpoint':report['unforced_first_is_exact_midpoint'],
                      'report_sha256':hashlib.sha256((HERE/'WITNESS-MATH.json').read_bytes()).hexdigest()}))


if __name__ == '__main__':
    main()
