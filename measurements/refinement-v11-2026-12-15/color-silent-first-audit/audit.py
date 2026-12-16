#!/usr/bin/env python3
"""Independent read-only C1 experiment audit. No render, extraction or DSP load."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
STUDY = OUT.parent / 'color-silent-first'
MEASUREMENTS = OUT.parents[1]
OLD = MEASUREMENTS / 'refinement-v6-2026-12-15/color-isolation/impulse-study'
RATE, FRAMES, PREFIX, OLD_FRAMES = 96000, 1024421, 768000, 256421
ONSET, LENGTH, PRIME_END, NOOP = 1008000, 16384, 792000, 936000
THRESHOLD = float.fromhex('0x1.4f8bp-17')
SCALARS = {'quarter': .25, 'eighth': .125}
GAIN_BITS = {'quarter': 1051352957, 'eighth': 1048518316}
PROBES = {'zero': 0., 'positive_full': 2.**-17, 'negative_full': -2.**-17,
          'positive_half': 2.**-18, 'negative_half': -2.**-18}
ROLES = ('native-h2', 'h2-arm64', 'reference')
PLAN_FILES = {'reference': 'plan-reference.json', 'h2-arm64': 'plan-own.json'}
OWN_IDS = ['1141971201', '1071112432', '94842723', '3165055', '1652125811', '1886548852']
REFERENCE_IDS = ['0', '1', '2']
SCALAR_LIMIT = 2e-17


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def create(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def word(x):
    return int(np.float32(x).view(np.uint32))


def same_words(a, b):
    return np.array_equal(np.asarray(a, np.float32).view(np.uint32),
                          np.asarray(b, np.float32).view(np.uint32))


def same_map(a, b):
    return set(a) == set(b) and all(word(a[k]) == word(b[k]) for k in a)


def need(ok, message, errors):
    if not ok:
        errors.append(message)
    return bool(ok)


def ordered_words(a):
    u = np.asarray(a, np.float32).view(np.uint32)
    # All finite floats, including subnormals, participate. -0 and +0 are
    # adjacent ranks and also retain separate literal-bit equality counts.
    return np.where((u & np.uint32(0x80000000)) != 0,
                    np.bitwise_not(u), u ^ np.uint32(0x80000000)).astype(np.int64)


def numeric_metric(a, b):
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    assert a.shape == b.shape and a.size and np.isfinite(a).all() and np.isfinite(b).all()
    error = a - b
    absolute = np.abs(error)
    rms = float(np.sqrt(np.mean(error * error)))
    target_rms = float(np.sqrt(np.mean(b * b)))
    where = tuple(map(int, np.unravel_index(int(np.argmax(absolute)), a.shape)))
    return {'max_abs_error': float(np.max(absolute)), 'rms_error': rms,
            'relative_rms_error_db': 20 * math.log10(rms / target_rms) if rms > 0 and target_rms > 0 else None,
            'relative_db_null_reason': 'exact_zero_error_or_zero_target' if rms == 0 or target_rms == 0 else None,
            'samples': int(a.size), 'max_location': list(where),
            'samples_abs_error_gt_1e_minus6': int(np.count_nonzero(absolute > 1e-6)),
            'complete_1e_minus6_pass': bool(np.max(absolute) <= 1e-6)}


def raw_metric(a, b):
    assert a.dtype == b.dtype == np.float32
    result = numeric_metric(a, b)
    bits_equal = a.view(np.uint32) == b.view(np.uint32)
    distance = np.abs(ordered_words(a) - ordered_words(b))
    result.update({'bitwise_equal': bool(bits_equal.all()),
                   'equal_words': int(np.count_nonzero(bits_equal)),
                   'different_words': int(np.count_nonzero(~bits_equal)),
                   'maximum_ordered_float_word_distance': int(np.max(distance)),
                   'ordered_word_distance_includes_near_zero_and_subnormals': True,
                   'negative_positive_zero_word_distance': 1,
                   'distance_counts': {'0': int(np.count_nonzero(distance == 0)),
                                       '1': int(np.count_nonzero(distance == 1)),
                                       '2_to_4': int(np.count_nonzero((distance >= 2) & (distance <= 4))),
                                       '5_to_16': int(np.count_nonzero((distance >= 5) & (distance <= 16))),
                                       '17_to_256': int(np.count_nonzero((distance >= 17) & (distance <= 256))),
                                       'over_256': int(np.count_nonzero(distance > 256))},
                   'one_zero_other_nonzero': int(np.count_nonzero((a == 0) != (b == 0))),
                   'sign_bit_differences': int(np.count_nonzero(np.signbit(a) != np.signbit(b))),
                   'first_output_peak': float(np.max(np.abs(a.astype(np.float64)))),
                   'second_output_peak': float(np.max(np.abs(b.astype(np.float64))))})
    if a.ndim == 2:
        result['per_channel'] = [numeric_metric(a[:, c], b[:, c]) | {
            'channel': c, 'equal_words': int(np.count_nonzero(bits_equal[:, c])),
            'maximum_ordered_float_word_distance': int(np.max(distance[:, c]))} for c in range(a.shape[1])]
    return result


def verify_pins(pins, errors, label):
    for name, expected in pins.items():
        p = Path(name)
        need(p.is_file(), f'{label}: missing {p}', errors)
        if p.is_file():
            need(sha(p) == expected, f'{label}: hash changed {p}', errors)


def load_wav(path, frames, errors):
    try:
        rate, audio = wavfile.read(path)
    except Exception as exception:
        errors.append(f'Cannot read {path}: {exception}')
        return None
    valid = need(rate == RATE, f'Wrong rate: {path}', errors)
    valid &= need(audio.dtype == np.float32, f'Wrong dtype: {path}', errors)
    valid &= need(audio.shape == (frames, 2), f'Wrong shape: {path}: {audio.shape}', errors)
    valid &= need(bool(np.isfinite(audio).all()), f'Nonfinite: {path}', errors)
    return audio if valid else None


def expected_plan(role, scalar):
    gain = np.array(GAIN_BITS[scalar], np.uint32).view(np.float32).item()
    params = {'0': 0., '1': 1., '2': gain} if role == 'reference' else {
        'Output': .8, 'Fatness': 0., 'Color': 1., 'Gain': gain}
    key = '2' if role == 'reference' else 'Gain'
    return {'name': scalar, 'parameters': params,
            'events': [{'frame': NOOP, 'parameters': {key: gain}}]}


def preparation_review():
    errors, checks, pins = [], {}, {}
    lock_path = STUDY / 'FROZEN-BEFORE.json'
    need(lock_path.is_file(), 'Experiment FROZEN-BEFORE.json missing', errors)
    if not lock_path.is_file():
        return errors, checks, pins
    lock = read(lock_path)
    self_receipt = OUT / 'SELF-CHECK.json'
    need(self_receipt.is_file(), 'Auditor selfcheck receipt missing', errors)
    if self_receipt.is_file():
        need(read(self_receipt)['script_sha256'] == sha(Path(__file__)), 'Selfcheck does not cover current auditor source', errors)
    pins[str(lock_path)] = sha(lock_path)
    verify_pins(lock['files'], errors, 'experiment freeze')
    pins.update(lock['files'])
    for role, filename in PLAN_FILES.items():
        path = STUDY / filename
        plan = read(path)
        need(set(plan) == {'cases'}, f'Unexpected plan keys: {path}', errors)
        need([c['name'] for c in plan['cases']] == list(SCALARS), f'Wrong case order: {path}', errors)
        for actual, scalar in zip(plan['cases'], SCALARS):
            expected = expected_plan(role, scalar)
            need(set(actual) == set(expected), f'Case keys: {role}/{scalar}', errors)
            need(same_map(actual['parameters'], expected['parameters']), f'Parameter words: {role}/{scalar}', errors)
            need(len(actual['events']) == 1, f'Event count: {role}/{scalar}', errors)
            if len(actual['events']) == 1:
                event = actual['events'][0]
                need(set(event) == {'frame', 'parameters'} and event['frame'] == NOOP,
                     f'Event frame/keys: {role}/{scalar}', errors)
                need(same_map(event['parameters'], expected['events'][0]['parameters']), f'Event words: {role}/{scalar}', errors)
        pins[str(path)] = sha(path)
    right_zero = None
    for probe, amplitude in PROBES.items():
        new_path, old_path = STUDY / 'input' / (probe + '.wav'), OLD / 'input' / (probe + '.wav')
        new = load_wav(new_path, FRAMES, errors)
        old = load_wav(old_path, 424421, errors)
        if new is None or old is None:
            continue
        if right_zero is None:
            right_zero = new[:, 1].copy()
        checks[probe] = {
            'prefix_literal_positive_zero_words': bool(np.all(new[:PREFIX].view(np.uint32) == 0)),
            'suffix_matches_old_prefix_words': same_words(new[PREFIX:], old[:OLD_FRAMES]),
            'left_has_only_declared_impulse': int(np.count_nonzero(new[:, 0])) == (0 if amplitude == 0 else 1),
            'right_identical_across_all_new_probes': same_words(new[:, 1], right_zero),
            'postprime_raw_right_below_boundary': float(np.max(np.abs(new[PRIME_END:, 1].astype(float)))) < THRESHOLD,
            'left_probe_word': word(new[ONSET, 0]), 'expected_left_probe_word': word(amplitude),
        }
        need(all(value for key, value in checks[probe].items() if isinstance(value, bool)), f'Input word check: {probe}', errors)
        need(word(new[ONSET, 0]) == word(amplitude), f'Left input amplitude: {probe}', errors)
        for path in (new_path, old_path):
            pins[str(path)] = sha(path)
    for scalar in SCALARS:
        old_manifest = OLD / 'reference' / scalar / 'manifest.json'
        pins[str(old_manifest)] = sha(old_manifest)
        for probe in PROBES:
            path = OLD / 'reference' / scalar / (probe + '.wav')
            need(path.is_file(), f'Old reference operand missing: {path}', errors)
            if path.is_file():
                pins[str(path)] = sha(path)
    kernel_freeze = OUT.parent / 'color-silent-first-kernel/FROZEN-BEFORE-OUTPUT.json'
    need(kernel_freeze.is_file(), 'Root extraction family freeze missing', errors)
    if kernel_freeze.is_file():
        pins[str(kernel_freeze)] = sha(kernel_freeze)
        verify_pins(read(kernel_freeze)['files'], errors, 'kernel freeze')
        pins.update(read(kernel_freeze)['files'])
    artifact = read(STUDY / 'ARTIFACT-LOCK.json')
    old_freeze = OLD / 'frozen-before.json'
    old_pins = read(old_freeze)['files']
    pins[str(old_freeze)] = sha(old_freeze)
    old_host = {p: h for p, h in old_pins.items() if Path(p).name == 'FatstackRender'}
    current_host = artifact['bindings']['host']
    current_reference = str(Path(artifact['bindings']['reference_bundle']) / 'Contents/MacOS/SausageFattener')
    checks['old_cold_host_binary_equals_new_host'] = len(old_host) == 1 and list(old_host.values())[0] == sha(current_host)
    checks['old_cold_reference_binary_equals_new_reference'] = old_pins.get(current_reference) == sha(current_reference)
    need(checks['old_cold_host_binary_equals_new_host'], 'Old/new host mismatch invalidates pure prefix interpretation', errors)
    need(checks['old_cold_reference_binary_equals_new_reference'], 'Old/new reference binary mismatch invalidates pure prefix interpretation', errors)
    expected_ids = {'h2-arm64': OWN_IDS, 'reference': REFERENCE_IDS}
    need(artifact['public_parameter_ids'] == expected_ids, 'Pinned public ID list/order differs', errors)
    need(artifact['raw_source_sha256'] == '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b', 'Raw209 source hash differs', errors)
    need(PREFIX % 128 == 0 and PREFIX // 128 == 6000 and NOOP % 64 == 0, 'Timing constants invalid', errors)
    checks['all_expected_output_paths_absent'] = all(not output_path(role, scalar, probe).exists()
        for role in ROLES for scalar in SCALARS for probe in PROBES)
    need(checks['all_expected_output_paths_absent'], 'Fresh output already exists before audit freeze', errors)
    checks['no_renders_directory'] = not (STUDY / 'renders').exists()
    need(checks['no_renders_directory'], 'renders directory already exists before audit freeze', errors)
    checks['phase'] = {'prefix_frames': PREFIX, 'host_blocks': PREFIX // 128, 'probe': ONSET,
                       'noop': NOOP, 'frames': FRAMES, 'old_prefix_frames': OLD_FRAMES}
    return errors, checks, pins


def output_path(role, scalar, probe):
    return STUDY / 'renders' / role / scalar / (probe + '.wav')


def predicates():
    return {
        'provenance_inputs_manifests_formats_finite': 'Frozen source/input/artifact/old operands unchanged; all30 outputs valid float32 stereo; complete actual manifests and parameter/event/ID words pass.',
        'baseline_native_exact': 'All10 complete actual raw209/native outputs are bitwise identical.',
        'reference_probe_right_power2': 'For each of5 probes, quarter right == float32(2*eighth right) literal bits throughout16384 probe frames.',
        'reference_right_unaffected': 'Every excited left probe leaves complete right recording bitwise identical to zero-left recording at each scalar.',
        'reference_quarter_probe_below_boundary': 'All5 quarter complete stereo probe windows have maximum abs strictly below0x1.4f8bp-17.',
        'reference_scalar_responses': 'All4 signed/fullhalf left pulse-minus-matchedzero diagnostic4/8 comparisons have max residual<=2e-17 FS over all16384 probe frames.',
        'reference_sign_and_half': 'At both scalars, knowninverse-scaled pulse-minus-zero positive/negative sign and full/2*half residual maxima<=2e-17 FS. Odd/even traces retained.',
        'reference_guard_conditional_activity': 'Both scalar-inferred right preGain traces fromprimeEnd792000 toprobeEnd1024384 have longest <=threshold quietrun strictly<96000 frames, using global64chunks.',
        'reference_quarter_observed_timeout': 'Quarter zero-left stereo output is strictly belowboundary for>=96000 contiguous frames immediately beforeprobe, using64frame chunks.',
    }


def freeze():
    assert not (OUT / 'FROZEN-BEFORE-OUTPUT.json').exists(), 'No overwrite of auditor freeze'
    errors, checks, pins = preparation_review()
    create(OUT / 'PREPARATION-REVIEW.json', {'errors': errors, 'checks': checks,
        'independent_preparation_pass': not errors, 'no_output_or_DSP_execution': True})
    if errors:
        raise SystemExit('Preparation review failed; retain receipt and stop')
    for path in [Path(__file__), OUT / 'README.md', OUT / 'SELF-CHECK.json', OUT / 'PREPARATION-REVIEW.json',
                 *sorted(OUT.glob('SELF-CHECK-ATTEMPT*.json'))]:
        pins[str(path)] = sha(path)
    create(OUT / 'FROZEN-BEFORE-OUTPUT.json', {
        'scope': 'Independent auditor frozen before all new native and actual outputs. No inherited new-data gate passes.',
        'files': pins, 'eligibility_exact_conjunction': predicates(),
        'accuracy_gate_independent_of_extraction': 'Full raw baseline/reference failures always retained; 1e-6 accuracy is not an extraction gate or exactness proof.',
        'inference_limit': 'Publicscalar/stageorder/oneSecondIdle model inherited as a conditional interpretation, not new proof of internalstage state. C0/LF/midpoint/lateGainnegativecontrols are not rerun.',
        'expected_output_paths': [str(output_path(role, scalar, probe)) for role in ROLES for scalar in SCALARS for probe in PROBES],
        'environment': {'python': sys.version, 'numpy': np.__version__},
        'no_new_audio_build_extraction_source_Git_UI_device_operations': True})
    print(json.dumps({'auditor_frozen_sha256': sha(OUT / 'FROZEN-BEFORE-OUTPUT.json'), 'dependencies': len(pins)}))


def manifest_check(role, scalar, arrays, errors):
    path = STUDY / 'renders' / role / scalar / 'manifest.json'
    if not need(path.is_file(), f'Missing manifest: {path}', errors):
        return None
    meta, expected = read(path), expected_plan(role, scalar)
    need(meta.get('plugin_name') == ('SausageFattener' if role == 'reference' else 'Fatstack'), f'Plugin name: {path}', errors)
    need(meta.get('plugin_version') == ('1.4.1.0' if role == 'reference' else '0.2.9'), f'Plugin version: {path}', errors)
    need(meta.get('host') == 'JUCE 8.0.12', f'Host metadata: {path}', errors)
    need(meta.get('sample_rate') == RATE and meta.get('buffer_size') == 128 and meta.get('warmup_cycles') == 0,
         f'Manifest timing: {path}', errors)
    need(meta.get('latency_compensation') is False, f'Latency compensation: {path}', errors)
    need(same_map(meta.get('normalized_parameters', {}), expected['parameters']), f'Manifest parameter words: {path}', errors)
    events = meta.get('automation_events', [])
    need(len(events) == 1, f'Manifest event count: {path}', errors)
    if len(events) == 1:
        need(set(events[0]) == {'frame', 'parameters'} and events[0]['frame'] == NOOP,
             f'Manifest event frame/keys: {path}', errors)
        need(same_map(events[0]['parameters'], expected['events'][0]['parameters']), f'Manifest event words: {path}', errors)
    actual = meta.get('actual_parameters', [])
    ids = [str(row['id']) for row in actual]
    need(ids == (REFERENCE_IDS if role == 'reference' else OWN_IDS), f'Actual parameter ID/order: {path}', errors)
    for key, val in expected['parameters'].items():
        matches = [row for row in actual if str(row['id']) == key] if role == 'reference' else [row for row in actual if row['name'] == key]
        need(len(matches) == 1 and word(matches[0]['normalized']) == word(val), f'Actual parameter word {key}: {path}', errors)
    if role == 'h2-arm64':
        for name in ('Bypass', 'Program'):
            rows = [row for row in actual if row['name'] == name]
            need(len(rows) == 1 and word(rows[0]['normalized']) == 0, f'Non-init actual {name}: {path}', errors)
    files = meta.get('files', [])
    need(sorted(item['file'] for item in files) == sorted(p + '.wav' for p in PROBES), f'Manifest exact file set: {path}', errors)
    bindings = read(STUDY / 'ARTIFACT-LOCK.json')['bindings']
    need(meta.get('plugin') == bindings['reference_bundle' if role == 'reference' else 'h2_bundle'], f'Plugin path: {path}', errors)
    for item in files:
        probe = Path(item['file']).stem
        need(item.get('frames') == FRAMES and item.get('latency_samples') == 0, f'File manifest frames/latency: {path}/{probe}', errors)
        need(Path(item['input']).resolve() == (STUDY / 'input' / item['file']).resolve(), f'File input path: {path}/{probe}', errors)
        audio = arrays.get((role, scalar, probe))
        if audio is not None:
            peak = float(np.max(np.abs(audio.astype(np.float64))))
            rms = float(np.sqrt(np.mean(audio.astype(np.float64) ** 2)))
            need(word(item['peak']) == word(peak), f'Manifest peak float word: {path}/{probe}', errors)
            need(math.isclose(item['rms'], rms, rel_tol=2e-12, abs_tol=2e-15), f'Manifest RMS: {path}/{probe}', errors)
    return {'path': str(path), 'sha256': sha(path), 'plugin': meta.get('plugin'),
            'plugin_name': meta.get('plugin_name'), 'plugin_version': meta.get('plugin_version'), 'host': meta.get('host')}


def activity(audio, begin, end, scale=1.):
    assert begin % 64 == 0
    peaks, hot, quiet_lengths, maximum_quiet, quiet = [], [], [], 0, 0
    for start in range(begin, end, 64):
        stop = min(start + 64, end)
        peak = float(np.max(np.abs(audio[start:stop].astype(np.float64) * scale)))
        active = peak > THRESHOLD
        quiet = 0 if active else quiet + stop - start
        maximum_quiet = max(maximum_quiet, quiet)
        peaks.append(peak); hot.append(active); quiet_lengths.append(quiet)
    return {'begin': begin, 'end': end, 'chunk_frames': 64, 'scale': scale,
            'peaks': peaks, 'above_threshold': hot, 'quiet_run_frames': quiet_lengths,
            'longest_quiet_frames': maximum_quiet, 'last_quiet_frames': quiet,
            'threshold': THRESHOLD, 'activity_uses_strict_greater_than': True}


def trailing_strict_quiet(audio, begin, end):
    quiet = 0
    for stop in range(end, begin, -64):
        start = max(begin, stop - 64)
        if not np.max(np.abs(audio[start:stop].astype(np.float64))) < THRESHOLD:
            break
        quiet += stop - start
    return quiet


def diagnostic_groups(role, arrays):
    w = slice(ONSET, ONSET + LENGTH)
    records, responses, activity_traces = [], {}, {}
    gates = {'probe_right_power2': True, 'right_unaffected': True,
             'quarter_probe_below_boundary': True, 'scalar_responses': True,
             'sign_and_half': True, 'guard_conditional_activity': True,
             'quarter_observed_timeout': True}
    for scalar, gain in SCALARS.items():
        zero = arrays[role, scalar, 'zero']
        trace = activity(zero[:, 1], PRIME_END, ONSET + LENGTH, 1 / gain)
        activity_traces[scalar + '_conditional_preGain_right'] = trace
        activity_traces[scalar + '_observed_stereo_complete_prime_through_tail'] = activity(zero, PREFIX, FRAMES)
        gates['guard_conditional_activity'] &= trace['longest_quiet_frames'] < RATE
        activity_traces[scalar + '_observed_stereo_quiet_frames_before_probe'] = trailing_strict_quiet(zero, PRIME_END, ONSET)
        if scalar == 'quarter':
            gates['quarter_observed_timeout'] &= activity_traces[scalar + '_observed_stereo_quiet_frames_before_probe'] >= RATE
        for probe in PROBES:
            x = arrays[role, scalar, probe]
            right = raw_metric(x[:, 1], zero[:, 1])
            gates['right_unaffected'] &= right['bitwise_equal']
            peak = float(np.max(np.abs(x[w].astype(np.float64))))
            if scalar == 'quarter':
                gates['quarter_probe_below_boundary'] &= peak < THRESHOLD
            responses[scalar, probe] = (x[w, 0].astype(np.float64) - zero[w, 0].astype(np.float64)) / gain
            records.append({'scalar': scalar, 'probe': probe, 'right_vs_zero_complete': right,
                'stereo_probe_peak': peak, 'probe_peak_strict_below_boundary': peak < THRESHOLD,
                'left_probe': raw_metric(x[w, 0], zero[w, 0]),
                'literal_zero_prefix': {'peak': float(np.max(np.abs(x[:PREFIX].astype(np.float64)))),
                    'nonzero_words': int(np.count_nonzero(x[:PREFIX].view(np.uint32) & np.uint32(0x7fffffff)))},
                'zero_left_probe_trace_peak': float(np.max(np.abs(zero[w, 0].astype(np.float64))))})
        for size in ('full', 'half'):
            pos, neg = responses[scalar, 'positive_' + size], responses[scalar, 'negative_' + size]
            sign = numeric_metric(pos, -neg)
            gates['sign_and_half'] &= sign['max_abs_error'] <= SCALAR_LIMIT
            records.append({'scalar': scalar, 'diagnostic': 'sign_' + size, 'metric': sign,
                'raw_even_component': numeric_metric(.5 * (arrays[role, scalar, 'positive_' + size][w, 0].astype(float) + arrays[role, scalar, 'negative_' + size][w, 0].astype(float)), np.zeros(LENGTH)),
                'even_minus_matched_zero_after_inverse_scalar': numeric_metric(.5 * (pos + neg), np.zeros(LENGTH)),
                'odd_after_inverse_scalar_peak': float(np.max(np.abs(.5 * (pos - neg))))})
        for sign in ('positive', 'negative'):
            m = numeric_metric(responses[scalar, sign + '_full'], 2 * responses[scalar, sign + '_half'])
            gates['sign_and_half'] &= m['max_abs_error'] <= SCALAR_LIMIT
            records.append({'scalar': scalar, 'diagnostic': sign + '_full_vs_2half', 'metric': m})
    for probe in PROBES:
        q, e = arrays[role, 'quarter', probe], arrays[role, 'eighth', probe]
        right = raw_metric(q[w, 1], (2 * e[w, 1]).astype(np.float32))
        gates['probe_right_power2'] &= right['bitwise_equal']
        scalar = numeric_metric(responses['quarter', probe], responses['eighth', probe])
        gates['scalar_responses'] &= scalar['max_abs_error'] <= SCALAR_LIMIT
        records.append({'probe': probe, 'diagnostic': 'quarter_vs_eighth',
            'right_probe_power2': right, 'right_complete_power2': raw_metric(q[:, 1], (2 * e[:, 1]).astype(np.float32)),
            'left_inverse_scalar_difference': scalar})
    return {'gates': {k: bool(v) for k, v in gates.items()}, 'records': records}, activity_traces


def score():
    lock = read(OUT / 'FROZEN-BEFORE-OUTPUT.json')
    errors, arrays, file_pins, metas = [], {}, {}, []
    verify_pins(lock['files'], errors, 'frozen audit dependency')
    for role in ROLES:
        found = {str(p.resolve()) for p in (STUDY / 'renders' / role).rglob('*.wav')}
        expected = {str(output_path(role, s, p).resolve()) for s in SCALARS for p in PROBES}
        need(found == expected, f'Complete exact WAV path set differs for {role}', errors)
        for scalar in SCALARS:
            for probe in PROBES:
                path = output_path(role, scalar, probe)
                audio = load_wav(path, FRAMES, errors)
                if audio is not None:
                    arrays[role, scalar, probe] = audio
                    file_pins[str(path)] = sha(path)
            if role != 'native-h2':
                try:
                    meta = manifest_check(role, scalar, arrays, errors)
                except Exception as exception:
                    errors.append(f'Malformed manifest {role}/{scalar}: {exception!r}')
                    meta = None
                if meta is not None:
                    metas.append(meta); file_pins[meta['path']] = meta['sha256']
    if len(arrays) != 30:
        create(OUT / 'RESULTS.json', {'eligible_for_extraction': False, 'errors': errors,
            'complete_outputs_available': len(arrays), 'output_files_sha256': file_pins,
            'no_partial_data_extraction': True})
        return
    raw, parity, groups, traces, intervention, old_arrays = [], [], {}, {}, [], {}
    windows = {'positive_zero_prefix': (0, PREFIX), 'guard_prime': (PREFIX, PRIME_END),
               'postprime_beforeprobe': (PRIME_END, ONSET), 'probe': (ONSET, ONSET + LENGTH),
               'last37': (ONSET + LENGTH, FRAMES)}
    for scalar in SCALARS:
        for probe in PROBES:
            own, native, reference = [arrays[r, scalar, probe] for r in ('h2-arm64', 'native-h2', 'reference')]
            raw.append({'scalar': scalar, 'probe': probe, 'complete_raw_stereo': raw_metric(own, reference),
                'diagnostic_windows': {name: raw_metric(own[a:b], reference[a:b]) for name, (a, b) in windows.items()}})
            parity.append({'scalar': scalar, 'probe': probe, 'complete_raw_stereo': raw_metric(own, native)})
            old = load_wav(OLD / 'reference' / scalar / (probe + '.wav'), 424421, errors)
            if old is not None:
                old_arrays[scalar, probe] = old
                intervention.append({'scalar': scalar, 'probe': probe,
                    'scope': 'Declared first-activity intervention, not aligned primary accuracy.',
                    'complete_common_suffix': raw_metric(reference[PREFIX:], old[:OLD_FRAMES]),
                    'probe': raw_metric(reference[ONSET:ONSET + LENGTH], old[240000:240000 + LENGTH])})
    if len(old_arrays) == 10:
        for scalar in SCALARS:
            for size in ('full', 'half'):
                new_pos, new_neg = [arrays['reference', scalar, sign + '_' + size][PREFIX:].astype(float) for sign in ('positive', 'negative')]
                old_pos, old_neg = [old_arrays[scalar, sign + '_' + size][:OLD_FRAMES].astype(float) for sign in ('positive', 'negative')]
                new_zero = arrays['reference', scalar, 'zero'][PREFIX:].astype(float)
                old_zero = old_arrays[scalar, 'zero'][:OLD_FRAMES].astype(float)
                intervention.append({'scalar': scalar, 'size': size, 'diagnostic': 'full_common_suffix_odd_even',
                    'raw_even': numeric_metric(.5 * (new_pos + new_neg), .5 * (old_pos + old_neg)),
                    'even_minus_own_matched_zero': numeric_metric(.5 * (new_pos + new_neg) - new_zero, .5 * (old_pos + old_neg) - old_zero),
                    'raw_odd': numeric_metric(.5 * (new_pos - new_neg), .5 * (old_pos - old_neg))})
    for role in ROLES:
        groups[role], traces[role] = diagnostic_groups(role, arrays)
    all_parity = all(r['complete_raw_stereo']['bitwise_equal'] for r in parity)
    gates = {'provenance_inputs_manifests_formats_finite': not errors, 'baseline_native_exact': all_parity}
    gates.update({'reference_' + key: val for key, val in groups['reference']['gates'].items()})
    assert set(gates) == set(predicates())
    verify_pins(lock['files'], errors, 'frozen audit dependency after score')
    verify_pins(file_pins, errors, 'output after score')
    gates['provenance_inputs_manifests_formats_finite'] = not errors
    create(OUT / 'ACTIVITY-TRACES.json', {'scope': 'Conditional inferred preGain right = observed output / declared scalar; observed output traces separately labelled. No direct hidden-state observation.',
        'assumptions': lock['inference_limit'], 'traces': traces})
    create(OUT / 'RESULTS.json', {'eligible_for_extraction': all(gates.values()),
        'eligibility_gates': gates, 'eligibility_exact_conjunction': predicates(),
        'errors': errors, 'auditor_freeze_sha256': sha(OUT / 'FROZEN-BEFORE-OUTPUT.json'),
        'experiment_freeze_sha256': sha(STUDY / 'FROZEN-BEFORE.json'),
        'output_files_sha256': file_pins, 'complete_manifest_summaries': metas,
        'full_raw_accuracy_independent_from_eligibility': raw, 'baseline_native_parity': parity,
        'newly_evaluated_diagnostics_and_gates': groups, 'old_reference_suffix_intervention': intervention,
        'activity_trace_sha256': sha(OUT / 'ACTIVITY-TRACES.json'),
        'interpretation_limits': ['No intended target or coefficient words extracted by this auditor.', lock['inference_limit'],
            'Quiet1e-6 raw passes do not imply exactness. All near-zero samples and signedzero differences retained.',
            'Only complete recording comparisons are primary; declared4/8 and2x scaling is confined to named diagnostics.']})
    print(json.dumps({'eligible_for_extraction': all(gates.values()), 'gates': gates, 'errors': errors,
        'results_sha256': sha(OUT / 'RESULTS.json')}))


def selfcheck():
    # Deliberate in-memory metric inputs only: no waveform/file/model generation.
    z = np.array([0., -0., np.nextafter(np.float32(0), np.float32(1)),
                  np.nextafter(np.float32(0), np.float32(-1)), 1.], np.float32)
    m = raw_metric(z, z.copy())
    assert m['bitwise_equal'] and m['maximum_ordered_float_word_distance'] == 0
    positive_zero, negative_zero = np.array([0.], np.float32), np.array([-0.], np.float32)
    m = raw_metric(positive_zero, negative_zero)
    assert not m['bitwise_equal'] and m['max_abs_error'] == 0 and m['maximum_ordered_float_word_distance'] == 1
    m = raw_metric(np.nextafter(positive_zero, np.float32(1)), positive_zero)
    assert m['maximum_ordered_float_word_distance'] == 1 and m['one_zero_other_nonzero'] == 1
    a = np.zeros(192, np.float32); a[0] = np.float32(THRESHOLD * 2); a[128] = np.float32(THRESHOLD * 2)
    t = activity(a, 0, len(a))
    assert t['above_threshold'] == [True, False, True] and t['longest_quiet_frames'] == 64
    assert trailing_strict_quiet(a, 0, 128) == 64
    create(OUT / 'SELF-CHECK.json', {'passed': True,
        'checks': ['identical bits', 'signedzeros adjacent ranks retained', 'minimumsubnormal vszero retained',
                   'strictactivity and64framequietrun', 'trailingstrictquiet'],
        'only_in_memory_metric_test_values': True, 'no_audio_model_or_reference_output': True,
        'script_sha256': sha(Path(__file__))})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('selfcheck', 'freeze', 'score'))
    {'selfcheck': selfcheck, 'freeze': freeze, 'score': score}[parser.parse_args().command]()
