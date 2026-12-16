#!/usr/bin/env python3
"""One Root-gated raw-six scalar test; no audio, fitting, compiler or DSP import.

The unchanged helper supplies the independently checked public Float controls
and canonical Double target. All new execution is after source freeze/Root GO.
"""
import argparse
from collections import Counter
import ctypes
from fractions import Fraction
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
IDENTITY5 = (1., 0., 0., 0., 0.)
IDENTITY6 = (1., 0., 0., 1., 0., 0.)
INDICES = (0, 1, 2, 4, 5)
ANCHOR_FRAMES = {name: 480000 for name in ['C1_immediate_no_loop', 'C1_delayed_no_loop',
                'C1_immediate_one_loop', 'C1_immediate_four_loops']}
HELD_C25 = {44100: (110250, 463050), 48000: (120000, 504000), 96000: (240000, 1008000)}


def read(path): return json.loads(Path(path).read_text())
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def create(name, value):
    with (OUT / name).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False); stream.write('\n')
def verify(files):
    for path, digest in files.items(): assert sha(path) == digest, path
def words64(values): return [struct.pack('<d', x).hex() for x in values]
def rank32(word): return (~word & 0xffffffff) if word & 0x80000000 else word ^ 0x80000000
def rational(value): return dict(numerator=value.numerator, denominator=value.denominator)


def rounding_mode():
    process = ctypes.CDLL(None)
    function = process.fegetround; function.argtypes = []; function.restype = ctypes.c_int
    return int(function())


def failure_encode(p, value):
    if isinstance(value, Fraction): return rational(value)
    if isinstance(value, float):
        result = dict(value_repr=repr(value), binary64_word=struct.pack('<d', value).hex())
        try: result['binary32_word_after_rounding'] = p.bits(value)
        except Exception as error: result['binary32_conversion_error'] = repr(error)
        return result
    if isinstance(value, dict): return {k: failure_encode(p, v) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return [failure_encode(p, v) for v in value]
    return value


def decode_color_request(p, requested):
    # Canonical209 value(2): normalized Float -> explicit Float FMA plain percent,
    # promoted to Double, then Double *.01/clamp. Not direct normalized-as-plain.
    normalized = min(1., max(0., p.f32(requested)))
    # Unchanged accepted native/desktop bridge sets the Float plain parameter,
    # and SDK set() stores its Float normalized roundtrip before value(2).
    bridge_plain = p.fmaf(100., normalized, 0.)
    sdk_normalized = min(1., max(0., p.div(bridge_plain, 100.)))
    plain_percent = p.fmaf(100., sdk_normalized, 0.)
    effective_color = min(1., max(0., float(plain_percent) * .01))
    return dict(requested_normalized=requested, normalized_float_word=p.bits(normalized),
        bridge_plain_percent_float=bridge_plain, sdk_normalized_float_word=p.bits(sdk_normalized),
        plain_percent_float=plain_percent, effective_color_double=effective_color,
        target_frequency_float=p.frequency(effective_color), target_gain_float=p.f32(8 * effective_color))


def setup():
    freeze = read(OUT / 'FROZEN-BEFORE-CONTROLS.json'); verify(freeze['files'])
    go = read(OUT / 'ROOT-REVIEW.json')
    assert go['frozen_before_sha256'] == sha(OUT / 'FROZEN-BEFORE-CONTROLS.json')
    assert go['one_raw_six_and_current209_baseline_scalar_only_allowed'] is True
    declaration = read(OUT / 'EXECUTION-DECLARATION.json')
    assert len(declaration['histories']) == 11 and declaration['new_graphs'] == 1
    assert not (OUT / 'SCALAR-RESULTS.json').exists()
    mode = rounding_mode()
    create('FP-ENVIRONMENT.json', dict(public_standard_API='fegetround', platform=sys.platform,
        Darwin_FE_TONEAREST=0, observed_rounding_code=mode,
        RNE_guard_pass=sys.platform == 'darwin' and mode == 0,
        checked_before_helper_initialization_controls_or_predictions=True,
        floating_environment_not_modified=True))
    assert sys.platform == 'darwin' and mode == 0, 'Darwin public FE_TONEAREST required before any model math.'
    spec = importlib.util.spec_from_file_location('unchanged_v12_public_controls', OUT / 'arithmetic/finite_controls.py')
    p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
    p.initialize_standard_math_only()
    return freeze, declaration, p


def raw_target(rate, hz, gain):
    # Canonical209 prefix and explicit numerator FMAs, before normalization.
    w = (2 * math.pi) * min(hz, rate * .45) / rate
    sine, cosine = math.sin(w), math.cos(w)
    amplitude = math.pow(10., gain / 40.)
    alpha = sine * math.sinh((math.log(2.) / 2) * 1.893 * w / sine)
    u = alpha / amplitude
    middle = -2 * cosine
    return (math.fma(alpha, amplitude, 1.), middle, math.fma(-alpha, amplitude, 1.),
            1 + u, middle, 1 - u)


def canonical_normalize(raw):
    # Positive control ONLY: canonical209 uses reciprocal then Double products.
    # The candidate's post-current Double division intentionally differs.
    scale = 1 / raw[3]
    return tuple(raw[j] * scale for j in INDICES)


class AbsoluteDoubleBaseline:
    def __init__(self):
        self.start = self.end = IDENTITY5
        self.current_used = IDENTITY5

    def sample(self, p, rate, hz, gain, frame, activation):
        phase = frame % 32
        if phase == 0:
            self.start = self.end
            self.end = p.target(rate, hz, gain)
        if activation:
            self.start = self.end = p.target(rate, hz, gain)
        self.current_used = tuple(math.fma(phase / 32, b - a, a) for a, b in zip(self.start, self.end))
        return self.current_used

    def snapshot(self):
        return dict(start_double=list(self.start), end_double=list(self.end))

    def stationary(self, p, exact_target):
        if words64(self.start) != words64(exact_target) or words64(self.end) != words64(exact_target): return False
        # Signed-zero-aware proof for the actual 32-phase Double FMA emitter.
        expected = words64(self.current_used)
        return all(words64(tuple(math.fma(phase / 32, b - a, a)
                   for a, b in zip(self.start, self.end))) == expected for phase in range(32))


class RawSix:
    def __init__(self):
        self.current = self.previous = self.intended = IDENTITY6
        self.delta = (0.,) * 6
        self.used_raw = IDENTITY6

    def sample(self, p, rate, hz, gain, frame, activation):
        if frame % 32 == 0:
            target = raw_target(rate, hz, gain)
            self.delta = tuple((t - old) / 32 for t, old in zip(target, self.previous))
            self.previous = self.intended = target
        if activation:
            self.previous = self.intended = raw_target(rate, hz, gain)
            self.current = tuple(p.f32(value) for value in self.intended)
            self.delta = (0.,) * 6
        self.used_raw = self.current
        denominator = float(self.current[3])
        assert denominator != 0 and all(math.isfinite(v) for v in self.current), 'Nonfinite/zero raw a0; no fallback.'
        used = tuple(p.f32(float(self.current[j]) / denominator) for j in INDICES)
        # Deliberate Double addition followed by exactly one Float conversion.
        self.current = tuple(p.f32(float(c) + d) for c, d in zip(self.current, self.delta))
        return used

    def snapshot(self):
        return dict(raw_used_float=list(self.used_raw), raw_current_after_add_float=list(self.current),
            raw_target_double=list(self.intended), raw_previous_double=list(self.previous),
            raw_delta_double=list(self.delta))

    def stationary(self, p, exact_target):
        return (words64(self.intended) == words64(exact_target)
                and words64(self.previous) == words64(exact_target)
                and words64(self.delta) == words64((0.,) * 6)
                and all(p.bits(p.f32(float(c) + d)) == p.bits(c) for c, d in zip(self.current, self.delta)))


def emitted(p, coefficients):
    b0, b1, b2, a1, a2 = coefficients
    denominator, numerator = 1 + a1 + a2, b0 + b1 + b2
    finite = all(math.isfinite(v) for v in coefficients)
    assert finite, 'Nonfinite emitted state; no finite-value substitute.'
    b0q, b1q, b2q, a1q, a2q = map(Fraction, coefficients)
    nq, dq = b0q+b1q+b2q, 1+a1q+a2q
    margins = (dq, 1-a1q+a2q, 1-abs(a2q))
    return dict(coefficients=list(coefficients), binary64_words=words64(coefficients),
        projected_float_words=[p.bits(v) for v in coefficients], finite=finite,
        Jury_margins=[float(m) for m in margins], exact_Jury_margins=[rational(m) for m in margins],
        strictly_stable=finite and min(margins) > 0,
        N0=numerator, D0=denominator, N0_over_D0=numerator / denominator if denominator else None,
        N0_in_2_minus24_units=numerator * 2.**24, D0_in_2_minus24_units=denominator * 2.**24,
        exact_N0=rational(nq), exact_D0=rational(dq),
        exact_N0_over_D0=rational(nq/dq) if dq else None,
        exact_N0_in_2_minus24_units=rational(nq * 2**24), exact_D0_in_2_minus24_units=rational(dq * 2**24))


def safety_new():
    return dict(evaluated_frames=0, skipped_fixed_frames=0, nonfinite_frames=0, unstable_frames=0,
                minimum_Jury_margins=[None, None, None], _minimum_exact=[None, None, None],
                minimum_abs_raw_a0=None, failures=[])


def safety_add(safety, description, program, frame, hz, gain):
    safety['evaluated_frames'] += 1
    finite = description['finite']
    if isinstance(program, RawSix):
        finite &= all(math.isfinite(v) for v in (*program.used_raw, *program.current,
                      *program.previous, *program.intended, *program.delta)) and program.used_raw[3] != 0
        value = abs(program.used_raw[3])
        previous = safety['minimum_abs_raw_a0']
        safety['minimum_abs_raw_a0'] = value if previous is None else min(previous, value)
    if not finite: safety['nonfinite_frames'] += 1
    if not description['strictly_stable']: safety['unstable_frames'] += 1
    for j, value in enumerate(description['exact_Jury_margins']):
        exact = Fraction(value['numerator'], value['denominator'])
        previous = safety['_minimum_exact'][j]
        safety['_minimum_exact'][j] = exact if previous is None else min(previous, exact)
        safety['minimum_Jury_margins'][j] = float(safety['_minimum_exact'][j])
    if not finite or not description['strictly_stable']:
        # Every failure frame retained, not capped/sampled or silently repaired.
        safety['failures'].append(dict(frame=frame, frequency_state=hz, gain_state=gain,
                                      emitted=description, state=program.snapshot()))


def simulate(p, history, graph):
    program = AbsoluteDoubleBaseline() if graph == 'current209_double_absolute' else RawSix()
    rate, inspections = history['rate'], history['inspect_frames']
    events = {event['frame']: event['color'] for event in history['color_events']}
    color = history['initial_color']; hz, gain, frame = 40., 0., 0
    decoding = decode_color_request(p, color)
    requested_hz, requested_gain = decoding['target_frequency_float'], decoding['target_gain_float']
    boundaries = sorted(set(inspections) | set(events) | {history['first_activation_frame']}
                        | {event['frame'] for event in history['public_events']})
    inspect = set(inspections); records = []; skips = []; safety = safety_new()
    before_state = program.snapshot(); description = None
    try:
        while frame <= inspections[-1]:
            before_state = program.snapshot()
            if frame in events:
                color = events[frame]; decoding = decode_color_request(p, color)
                requested_hz, requested_gain = decoding['target_frequency_float'], decoding['target_gain_float']
            hz = p.smooth(hz, requested_hz, p.DECAY[rate])
            gain = p.smooth(gain, requested_gain, p.DECAY[rate])
            coefficients = program.sample(p, rate, hz, gain, frame, frame == history['first_activation_frame'])
            description = emitted(p, coefficients)
            safety_add(safety, description, program, frame, hz, gain)
            if frame in inspect:
                records.append(dict(frame=frame, phase32=frame % 32, frequency_state=hz, gain_state=gain,
                    controls_exact_target=hz == requested_hz and gain == requested_gain,
                    parameter_request_decoding=decoding, emitted=description, state=program.snapshot()))
            stop = frame + 1
            if p.bits(hz) == p.bits(requested_hz) and p.bits(gain) == p.bits(requested_gain):
                target = p.target(rate, hz, gain) if graph == 'current209_double_absolute' else raw_target(rate, hz, gain)
                if program.stationary(p, target):
                    future = [boundary for boundary in boundaries if boundary > frame]
                    end = min(future) if future else inspections[-1] + 1
                    if end > stop:
                        skips.append(dict(begin=stop, end=end,
                            proof='Independent graph pass; controls bitwise at exact fixed point; all coefficient non-counter states bitwise fixed. Baseline target/start/end and32phaseFMAemitter checked in Double words; raw-six target/P Double words,Dpositivezero,C Floatwordfixed. Same emitted state/exactJury margins. Stops before every public event/activation/inspection.'))
                        safety['skipped_fixed_frames'] += end-stop
                        stop = end
            frame = stop
    except Exception as error:
        create('SIMULATION-FAILURE-' + graph + '-' + history['name'] + '.json', dict(
            status='MID_HISTORY_FAILURE_NO_SUBSTITUTION_OR_RETRY', error=repr(error),
            context=failure_encode(p, dict(graph=graph, history=history['name'], rate=rate, frame=frame,
                phase32=frame % 32, frequency_state=hz, gain_state=gain,
                requested_frequency=requested_hz, requested_gain=requested_gain,
                parameter_request_decoding=decoding, state_before_sample=before_state,
                state_at_failure=program.snapshot(), last_completed_emission=description,
                completed_inspections=records, safety_so_far=safety, fixed_skips=skips)),
            binary64_and_binary32_words_recorded_even_for_nonfinite_values=True,
            all_prior_outputs_retained=True, no_identity_fallback=True))
        raise
    assert safety['evaluated_frames'] + safety['skipped_fixed_frames'] == inspections[-1] + 1
    safety['minimum_Jury_margins_exact'] = [rational(value) for value in safety.pop('_minimum_exact')]
    return dict(history=history['name'], graph=graph, records=records, safety=safety,
                exact_fixed_state_skips=skips)


def controls(p, declaration):
    positive = p.positive_controls(declaration['original_control_declaration'])
    raw_rows = []
    # Saved target points are old metadata, never selected from the new model.
    for point in declaration['original_control_declaration']['saved_target_positive_controls']:
        rate, color = point['rate'], point['color']
        decoding = decode_color_request(p, color)
        hz, gain = decoding['target_frequency_float'], decoding['target_gain_float']
        raw = raw_target(rate, hz, gain)
        actual = canonical_normalize(raw); canonical = p.target(rate, hz, gain)
        equal = words64(actual) == words64(canonical) == words64(point['double_coefficients'])
        decoded_equal = p.bits(hz) == point['frequency_bits'] and p.bits(gain) == point['gain_bits']
        raw_rows.append(dict(rate=rate, color=color, raw_target=list(raw),
            raw_then_canonical_reciprocal_products=list(actual), canonical=list(canonical),
            canonical_double_words_exact=equal, parameter_request_decoding=decoding,
            decoded_public_targets_match_saved_words=decoded_equal,
            candidate_post_current_division_not_required_to_equal_canonical=True))
    decoded_controls = []
    for point in declaration['original_control_declaration']['saved_control_positive_controls']:
        decoding = decode_color_request(p, point['color'])
        same = (p.bits(decoding['target_frequency_float']) == p.bits(point['target_frequency'])
                and p.bits(decoding['target_gain_float']) == p.bits(point['target_gain']))
        decoded_controls.append(dict(rate=point['rate'], color=point['color'], parameter_request_decoding=decoding,
            target_words_equal_saved_control_targets=same,
            same_sequence_proof='Identical decoded target words, saved initial states/decays and unchanged FMA/snap imply the exact original positive-control update counts.'))
    return dict(original_target_control_checks=positive, raw_target_prefix_checks=raw_rows,
                decoded_control_targets=decoded_controls,
                all_pass=positive['all_pass'] and all(r['canonical_double_words_exact'] and
                    r['decoded_public_targets_match_saved_words'] for r in raw_rows)
                    and all(r['target_words_equal_saved_control_targets'] for r in decoded_controls))


def comparisons(p, histories, baseline, alternative):
    old = {r['history']: r for r in baseline}; new = {r['history']: r for r in alternative}
    direct = []; conditional = []
    for history in histories:
        if 'observed_C1' not in history: continue
        observation = history['observed_C1']; name = history['name']
        anchor_frame = ANCHOR_FRAMES[name]
        assert anchor_frame in history['inspect_frames']
        before = next(r for r in old[name]['records'] if r['frame'] == anchor_frame)['emitted']['projected_float_words']
        after = next(r for r in new[name]['records'] if r['frame'] == anchor_frame)['emitted']['projected_float_words']
        expected = observation['bits']
        before_error = abs(rank32(before[0])-rank32(expected[0]))
        after_error = abs(rank32(after[0])-rank32(expected[0]))
        direct.append(dict(history=name, fixed_anchor_frame=anchor_frame, observed_b0_word=expected[0], baseline_b0_word=before[0],
            candidate_b0_word=after[0], baseline_ordered_word_error=before_error,
            candidate_ordered_word_error=after_error, nonincrease=after_error <= before_error,
            strictly_improves=after_error < before_error, exact=after[0] == expected[0]))
        conditional.append(dict(history=name, fixed_anchor_frame=anchor_frame, original_status=observation['status'],
            observed_words=expected, baseline_projected_words=before, candidate_words=after,
            baseline_signed_raw_word_differences=[a-b for a, b in zip(before, expected)],
            candidate_signed_raw_word_differences=[a-b for a, b in zip(after, expected)],
            all5_words_equal=after == expected,
            exact_supported_cold_vector=name == 'C1_immediate_no_loop',
            other_loop_non_b0_coordinates_are_equation_centers=name != 'C1_immediate_no_loop'))
    assert len(direct) == 4
    byname = {r['history']: r for r in direct}; no_loop = byname['C1_immediate_no_loop']
    walks = []
    for name in ['C1_immediate_one_loop', 'C1_immediate_four_loops']:
        row = byname[name]
        before = abs(rank32(row['baseline_b0_word'])-rank32(no_loop['baseline_b0_word']))
        after = abs(rank32(row['candidate_b0_word'])-rank32(no_loop['candidate_b0_word']))
        observed = abs(rank32(row['observed_b0_word'])-rank32(no_loop['observed_b0_word']))
        assert observed == 0
        walks.append(dict(history=name, observed_walk_words=observed, baseline_walk_words=before,
                          candidate_walk_words=after, no_new_walk=after <= before))
    return direct, conditional, walks


def startup_history_capability(baseline, alternative):
    old = {r['history']: r for r in baseline}; new = {r['history']: r for r in alternative}
    pairs = []
    for rate, (cold_frame, silent_frame) in HELD_C25.items():
        cold, silent = f'C25_{rate}_cold', f'C25_{rate}_silent8'
        selected = {}
        for graph, source in [('baseline', old), ('candidate', new)]:
            a = next(r for r in source[cold]['records'] if r['frame'] == cold_frame)
            b = next(r for r in source[silent]['records'] if r['frame'] == silent_frame)
            selected[graph] = dict(cold=a, silent8=b)
        baseline_same = (selected['baseline']['cold']['emitted']['binary64_words'] ==
                         selected['baseline']['silent8']['emitted']['binary64_words'])
        candidate_differs = (selected['candidate']['cold']['emitted']['projected_float_words'] !=
                             selected['candidate']['silent8']['emitted']['projected_float_words'])
        pairs.append(dict(rate=rate, cold_frame=cold_frame, silent8_frame=silent_frame,
            held_time_after_original_raw_activation_seconds=2.5,
            baseline_emitted_Double_words_identical=baseline_same,
            candidate_emitted_Float_vectors_differ=candidate_differs,
            new_structural_history_capability=baseline_same and candidate_differs,
            states=selected, no_observed_C25_coefficient_vector_or_sonic_improvement_claim=True))
    return dict(pairs=pairs,
        any_new_structural_history_capability=any(r['new_structural_history_capability'] for r in pairs),
        definition='At the fixed original2.5second held inspections, at leastone rate has identical accepted-source Double emitted vectors but distinct candidate emitted Float vectors.',
        structural_capability_only_not_measured_reference_agreement_or_sonic_improvement=True)


def run():
    freeze, declaration, p = setup(); baseline = []; alternative = []
    try:
        checks = controls(p, declaration); create('POSITIVE-CONTROLS.json', checks)
        if not checks['all_pass']:
            create('SCALAR-RESULTS.json', dict(status='STOP_CANONICAL_PORT_OR_RAW_PREFIX_CONTROL_FAILURE',
                checks=checks, no_alternative_predictions=True)); return
        for history in declaration['histories']:
            baseline.append(simulate(p, history, 'current209_double_absolute'))
        create('BASELINE-PREDICTIONS.json', dict(results=baseline, source_fidelity_review_required=True,
            accepted_source_coefficient_projection_not_actual_audio=True))
        baseline_safe = all(not r['safety']['nonfinite_frames'] and not r['safety']['unstable_frames'] for r in baseline)
        if not baseline_safe:
            create('SCALAR-RESULTS.json', dict(status='STOP_ACCEPTED_SOURCE_SCALAR_BASELINE_SAFETY_FAILURE',
                baseline=baseline, no_alternative_predictions=True)); return
        for history in declaration['histories']:
            alternative.append(simulate(p, history, 'raw_six_double_previous_float_current'))
        direct, conditional, walks = comparisons(p, declaration['histories'], baseline, alternative)
        startup = startup_history_capability(baseline, alternative)
        candidate_safe = all(not r['safety']['nonfinite_frames'] and not r['safety']['unstable_frames'] for r in alternative)
        direct_strict = any(r['strictly_improves'] for r in direct)
        gates = dict(all4_direct_b0_errors_nonincrease_vs_current209=all(r['nonincrease'] for r in direct),
            direct_C1_strict_improvement_OR_new_C25_structural_history_capability=
                direct_strict or startup['any_new_structural_history_capability'],
            no_new_b0_loopwalk=all(r['no_new_walk'] for r in walks),
            all_trajectory_and_fixed_skipped_states_finite_and_Jury_stable=candidate_safe)
        exact = dict(all4_direct_b0_words_exact=all(r['exact'] for r in direct),
            conditional_cold_C1_all5_words_exact=next(r['all5_words_equal'] for r in conditional if r['exact_supported_cold_vector']),
            no_b0_loopwalk_relative_observed_invariance=all(r['candidate_walk_words'] == r['observed_walk_words'] for r in walks))
        verify(freeze['files'])
        ending_rounding_mode = rounding_mode()
        assert ending_rounding_mode == 0, 'Public RNE mode changed during scalar execution.'
        create('SCALAR-RESULTS.json', dict(status='ONE_RAW_SIX_SCALAR_PROGRAM_COMPLETE',
            freeze_sha256=sha(OUT / 'FROZEN-BEFORE-CONTROLS.json'), root_review_sha256=sha(OUT / 'ROOT-REVIEW.json'),
            positive_controls_sha256=sha(OUT / 'POSITIVE-CONTROLS.json'),
            baseline_predictions_sha256=sha(OUT / 'BASELINE-PREDICTIONS.json'),
            baseline=baseline, candidate=alternative, direct_C1=direct, conditional_vectors=conditional,
            loopwalks=walks, partial_eligibility_gates=gates, partial_eligibility=all(gates.values()),
            eligibility_basis=dict(direct_C1_strict_improvement=direct_strict,
                C25_startup_history_capability=startup,
                structural_history_branch_never_labeled_measured_sonic_improvement=True),
            exact_mechanism_flags=exact, failed_exact_flags_never_relabeled=True,
            FP_environment_sha256=sha(OUT / 'FP-ENVIRONMENT.json'), final_public_RNE_code=ending_rounding_mode,
            all11_histories_and_all_C25_N0_D0_retained=True,
            partial_success_not_runtime_or_actual_plugin_accuracy=True,
            full930_fresh_actual_latency_validation_still_required=True,
            no_audio_fit_build_render_production_Git_or_device_change=True))
        print('Partial eligibility:', gates, 'Exact flags:', exact, flush=True)
    except Exception as error:
        if not (OUT / 'EXECUTION-FAILURE.json').exists():
            create('EXECUTION-FAILURE.json', dict(error=repr(error), baseline=baseline, candidate=alternative,
                source_or_gate_variants_not_attempted=True, all_prior_outputs_retained=True))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('stage', choices=['run'])
    parser.parse_args(); run()
