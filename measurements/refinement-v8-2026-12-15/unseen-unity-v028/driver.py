#!/usr/bin/env python3
"""Frozen native prediction, actual VST3 rendering and full-raw validation.

Each stage is explicit. Freeze this driver before invoking native; freeze all
102 native outputs before any actual reference. Never overwrite an output.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import ctypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
FROZEN_SHA = (hashlib.sha256((OUT / 'FROZEN-BEFORE.json').read_bytes()).hexdigest()
              if (OUT / 'FROZEN-BEFORE.json').exists() else None)
INPUT_PLAN_SHA = '3ac8d387f2bec2a18f81b8034f7b76e5b3386991f41ca5b6d641b491cba0119a'
PLANREV1_SHA = '0811ff03ba8b436c6c8cfc8924b04a703e8ec6e58f94a2523b325a13a96b467f'
SELECTOR_SHA = 'de382270ed5b7331a74b62c537a396af42ca3bc67e43dd56b3ba8ae3f5e6fe24'
HOST = ROOT / 'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
RATES = [44100, 48000, 96000]
ROLES = ['reference', 'old-arm64', 'new-arm64', 'new-x86_64']
OWN_ROLES = ROLES[1:]
NAMES = ['Output', 'Fatness', 'Color', 'Gain']
PROBES = ['digital_silence.wav', 'quiet_periodic_multitone.wav',
          'stepped_full_band_white.wav', 'bus_chirp_impulses.wav']
STATIC_C0 = {'F0_C0_G0', 'F0_C0_Gn1079', 'F0_C0_Gp617',
             'F283_C0_Gn311', 'F917_C0_Gp183'}
TOLERANCE = 1e-6
sys.dont_write_bytecode = True


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump_new(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def read(path):
    return json.loads(path.read_text())


def bits(value):
    return int(np.float32(value).view(np.uint32))


def raw_sha(value):
    return hashlib.sha256(value.tobytes()).hexdigest()


def verify_files(files):
    for name, digest in files.items():
        assert sha(name) == digest, ('Frozen dependency changed', name)


def check_base():
    assert FROZEN_SHA is not None
    assert sha(OUT / 'FROZEN-BEFORE.json') == FROZEN_SHA
    frozen = read(OUT / 'FROZEN-BEFORE.json')
    assert frozen['original_input_plan_sha256'] == INPUT_PLAN_SHA
    assert frozen['planrev1_sha256'] == PLANREV1_SHA
    assert frozen['selector_sha256'] == SELECTOR_SHA
    verify_files(frozen['files'])
    for name, target in frozen['bus_input_symlinks'].items():
        assert os.readlink(name) == target
    return frozen


def check_driver():
    frozen = check_base()
    lock = read(OUT / 'DRIVER-FROZEN-BEFORE.json')
    assert lock['original_freeze_sha256'] == FROZEN_SHA
    assert sha(Path(__file__)) == lock['driver_sha256']
    verify_files(lock['files'])
    return frozen


def jobs():
    assert sha(OUT / 'PLAN-SELECTOR-REV1.json') == SELECTOR_SHA
    selector = read(OUT / 'PLAN-SELECTOR-REV1.json')
    assert selector['selected_revision'] == 1 and selector['conditions_per_role'] == 102
    result = []
    for entry in selector['jobs']:
        reference_plan = OUT / entry['reference_plan']
        fatstack_plan = OUT / entry['fatstack_and_native_plan']
        assert reference_plan.resolve().parent == (OUT / 'planrev1').resolve()
        assert fatstack_plan.resolve().parent == (OUT / 'planrev1').resolve()
        result.append({'suite': entry['suite'], 'rate': entry['rate'], 'block': entry['block'],
                       'name': f"{entry['suite']}-{entry['rate']}-b{entry['block']}",
                       'input': OUT / entry['input'], 'fatstack_plan': fatstack_plan,
                       'reference_plan': reference_plan})
    assert [(j['rate'], j['suite'], j['block']) for j in result] == [
        (rate, suite, block) for rate in RATES for suite, block in [('main',128),('odd',63),('odd',65)]]
    return result


def records():
    result = []
    for job in jobs():
        cases = read(job['fatstack_plan'])['cases']
        probes = PROBES if job['suite'] == 'main' else ['bus_chirp_impulses.wav']
        for case in cases:
            for probe in probes:
                result.append({key: job[key] for key in ['suite', 'rate', 'block', 'name']} |
                              {'case': case['name'], 'probe': probe,
                               'kind': 'silence' if probe == 'digital_silence.wav' else 'audio',
                               'static_C0': case['name'] in STATIC_C0,
                               'input': job['input'] / probe})
    assert len(result) == 102
    assert sum(r['suite'] == 'main' and r['kind'] == 'audio' for r in result) == 72
    assert sum(r['kind'] == 'silence' for r in result) == 24
    assert sum(r['suite'] == 'odd' for r in result) == 6
    for rate in RATES:
        assert sum(r['rate'] == rate and r['static_C0'] and r['kind'] == 'audio' for r in result) == 15
    return result


def record_key(record):
    return '/'.join([record['name'], record['case'], record['probe']])


def output_path(role, record):
    return OUT / 'renders' / role / record['name'] / record['case'] / record['probe']


def load_audio(path, rate):
    actual_rate, audio = wavfile.read(path)
    assert actual_rate == rate, path
    assert audio.dtype == np.float32, path
    assert audio.shape == (round(2.79 * rate) + 37, 2), path
    assert np.isfinite(audio).all(), path
    return audio


def same_mapping(actual, expected):
    assert set(actual) == set(expected), (actual, expected)
    assert all(bits(actual[name]) == bits(value) for name, value in expected.items()), (actual, expected)





def validate_public_parameters(metadata, case, role):
    actual = metadata['actual_parameters']
    assert len({item['index'] for item in actual}) == len(actual)
    matched = {}
    for name, normalized in case['parameters'].items():
        matches = [item for item in actual if item['id'] == name or item['name'] == name]
        assert len(matches) == 1, (role, name, matches)
        item = matches[0]
        expected = np.float32(normalized)
        assert bits(item['normalized']) == bits(expected), (role, name, item['normalized'], float(expected))
        matched[name] = {'index': item['index'], 'id': item['id'], 'name': item['name'],
                         'actual_normalized_bits': bits(item['normalized']),
                         'predicted_public_normalized_bits': bits(expected)}
    if role != 'reference':
        for item in actual:
            if item['name'] in ['Bypass', 'Program']:
                assert bits(item['normalized']) == bits(0.)
    return matched


def verify_manifest(role, job, case, frozen):
    folder = OUT / 'renders' / role / job['name'] / case['name']
    path = folder / 'manifest.json'
    metadata = read(path)
    expected_plugin = (frozen['reference_bundle'] if role == 'reference' else
                       frozen['old_bundle'] if role == 'old-arm64' else frozen['new_bundle'])
    assert Path(metadata['plugin']).resolve() == Path(expected_plugin).resolve()
    expected_metadata = frozen['actual_expected_metadata'][role]
    assert metadata['plugin_name'] == expected_metadata['plugin_name']
    assert metadata['plugin_version'] == expected_metadata['plugin_version']
    assert metadata['host'] == 'JUCE 8.0.12'
    assert metadata['sample_rate'] == job['rate'] and metadata['buffer_size'] == job['block']
    assert metadata['warmup_cycles'] == 0 and metadata['latency_compensation'] is False
    same_mapping(metadata['normalized_parameters'], case['parameters'])
    events = case.get('events', [])
    assert len(metadata['automation_events']) == len(events)
    for actual, expected in zip(metadata['automation_events'], events):
        assert actual['frame'] == expected['frame']
        same_mapping(actual['parameters'], expected['parameters'])
    public_parameters = validate_public_parameters(metadata, case, role)
    probes = PROBES if job['suite'] == 'main' else ['bus_chirp_impulses.wav']
    file_rows = metadata['files']
    assert len(file_rows) == len(probes) and {row['file'] for row in file_rows} == set(probes)
    assert {p.name for p in folder.glob('*.wav')} == set(probes)
    assert not list(folder.glob('*.tmp*'))
    for row in file_rows:
        assert row['frames'] == round(2.79 * job['rate']) + 37 and row['latency_samples'] == 0
        assert Path(row['input']).resolve() == (job['input'] / row['file']).resolve()
        audio = load_audio(folder / row['file'], job['rate'])
        peak = float(np.max(np.abs(audio)))
        rms = float(np.sqrt(np.mean(audio.astype(np.float64) ** 2)))
        assert bits(row['peak']) == bits(peak), (row['peak'], peak)
        # Host accumulates serially; numpy may reduce in a different order.
        assert np.isclose(row['rms'], rms, rtol=1e-10, atol=1e-18), (row['rms'], rms)
    return {'manifest': str(path.relative_to(OUT)), 'manifest_sha256': sha(path),
            'verified_public_parameters': public_parameters,
            'frames_rate_channels_finite_params_events_warmup_latency_verified': True}


def freeze():
    frozen = check_base()
    assert not (OUT / 'renders').exists()
    assert not list(OUT.glob('RENDER-*.json'))
    assert not (OUT / 'NATIVE-PREDICTIONS-FROZEN.json').exists()
    records()
    dump_new(OUT / 'DRIVER-FROZEN-BEFORE.json', {
        'status': 'FROZEN_DRIVER_BEFORE_ANY_NATIVE_OR_ACTUAL_AUDIO',
        'driver_sha256': sha(Path(__file__)), 'original_freeze_sha256': FROZEN_SHA,
        'files': {str(Path(__file__)): sha(Path(__file__)),
                  str(OUT / 'FROZEN-BEFORE.json'): FROZEN_SHA},
        'original_freeze_preserved': True,
        'native_predictor_sha256': frozen['native_predictor_sha256'],
        'mandatory_phase_order': ['native208_all102_publish_and_hash'] + ROLES + ['analyze'],
        'metadata_exactness': 'Parameter and event float32 words and keysets exact; JSON decimal serialization is not treated as a new parameter coordinate.',
        'C0_gate': 'Five static Color=0 cases only,15main audio conditions/rate; combined_events excluded.',
        'plan_selector_sha256': SELECTOR_SHA, 'plan_revision_sha256': PLANREV1_SHA,
        'metadata_corrections_upfront': 'Exact peak float32 word and requested public host-cache normalized float32 words.',
        'no_audio_yet': True})
    print(json.dumps({'driver_lock_sha256': sha(OUT / 'DRIVER-FROZEN-BEFORE.json'),
                      'driver_sha256': sha(Path(__file__)), 'audio_generated': False}), flush=True)


def normalized_array(mapping, previous=None):
    values = np.array([.8, 0., 0., .5], dtype=np.float32) if previous is None else previous.copy()
    assert set(mapping) <= set(NAMES)
    for name, value in mapping.items():
        assert np.isfinite(value) and 0 <= value <= 1
        values[NAMES.index(name)] = np.float32(value)
    return np.ascontiguousarray(values)


def verify_native():
    check_driver()
    lock = read(OUT / 'NATIVE-PREDICTIONS-FROZEN.json')
    assert lock['original_freeze_sha256'] == FROZEN_SHA
    assert lock['driver_lock_sha256'] == sha(OUT / 'DRIVER-FROZEN-BEFORE.json')
    verify_files(lock['files'])
    assert len(lock['records']) == 102
    expected = {record_key(record): record for record in records()}
    assert {record['key'] for record in lock['records']} == set(expected)
    for record in lock['records']:
        audio = load_audio(OUT / record['file'], expected[record['key']]['rate'])
        assert raw_sha(audio) == record['raw_audio_sha256']
    return lock


def native():
    frozen = check_driver()
    destination = OUT / 'renders/native208'
    assert not destination.exists() and not (OUT / 'NATIVE-PREDICTIONS-FROZEN.json').exists()
    assert not any((OUT / 'renders' / role).exists() for role in ROLES)
    # Loading the native library occurs only inside this explicit audio stage.
    library = ctypes.CDLL(frozen['native_predictor'])
    api = library.render_schedule
    floats = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    integers = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
    api.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int, integers, floats, ctypes.c_int, ctypes.c_double]
    api.restype = ctypes.c_int
    published = []
    for job in jobs():
        for case in read(job['fatstack_plan'])['cases']:
            current = initial = normalized_array(case['parameters'])
            frames, values = [], []
            for event in case.get('events', []):
                current = normalized_array(event['parameters'], current)
                frames.append(event['frame'])
                values.append(current.copy())
            frame_values = np.ascontiguousarray(frames, dtype=np.int32)
            parameter_values = np.ascontiguousarray(np.asarray(values, np.float32).reshape((-1, 4)))
            probes = PROBES if job['suite'] == 'main' else ['bus_chirp_impulses.wav']
            folder = destination / job['name'] / case['name']
            folder.mkdir(parents=True)
            outputs = []
            for probe in probes:
                audio = np.ascontiguousarray(load_audio(job['input'] / probe, job['rate']))
                output = np.full(audio.shape, np.nan, dtype=np.float32)
                status = api(len(audio), audio, output, initial, len(frames), frame_values,
                             parameter_values, job['block'], float(job['rate']))
                assert status == 0 and np.isfinite(output).all(), (job['name'], case['name'], probe, status)
                path = folder / probe
                assert not path.exists()
                wavfile.write(path, job['rate'], output)
                assert load_audio(path, job['rate']).tobytes() == output.tobytes()
                record = {'key': '/'.join([job['name'], case['name'], probe]),
                          'file': str(path.relative_to(OUT)), 'sha256': sha(path),
                          'raw_audio_sha256': raw_sha(output), 'rate': job['rate'],
                          'frames': len(output), 'channels': 2, 'dtype': 'float32', 'status': status}
                published.append(record)
                outputs.append(record)
            dump_new(folder / 'manifest.json', {
                'native_predictor': frozen['native_predictor'], 'native_predictor_sha256': frozen['native_predictor_sha256'],
                'sample_rate': job['rate'], 'buffer_size': job['block'], 'warmup_cycles': 0,
                'normalized_parameters': case['parameters'], 'automation_events': case.get('events', []),
                'no_alignment_scaling_or_trim': True, 'files': outputs})
        print('Native complete:', job['name'], flush=True)
    check_driver()
    assert len(published) == 102
    files = {str(path): sha(path) for path in sorted(destination.rglob('*')) if path.is_file()}
    dump_new(OUT / 'NATIVE-PREDICTIONS-FROZEN.json', {
        'status': 'ALL102_NATIVE208_PREDICTIONS_PUBLISHED_BEFORE_ANY_ACTUAL_REFERENCE',
        'original_freeze_sha256': FROZEN_SHA,
        'driver_lock_sha256': sha(OUT / 'DRIVER-FROZEN-BEFORE.json'),
        'native_predictor_sha256': frozen['native_predictor_sha256'],
        'actual_role_outputs_absent_at_publication': all(not (OUT / 'renders' / role).exists() for role in ROLES),
        'records': published, 'files': files})
    verify_native()
    print(json.dumps({'native_outputs': 102, 'native_lock_sha256': sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json')}), flush=True)


def verify_role(role):
    frozen = check_driver()
    receipt = read(OUT / f'RENDER-{role}.json')
    assert receipt['original_freeze_sha256'] == FROZEN_SHA
    assert receipt['driver_lock_sha256'] == sha(OUT / 'DRIVER-FROZEN-BEFORE.json')
    assert receipt['native_predictions_lock_sha256'] == sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json')
    assert receipt['outputs'] == 102 and all(job['returncode'] == 0 for job in receipt['runs'])
    verify_files(receipt['files'])
    metadata = []
    for job in jobs():
        path = job['reference_plan'] if role == 'reference' else job['fatstack_plan']
        for case in read(path)['cases']:
            metadata.append(verify_manifest(role, job, case, frozen))
    assert len(metadata) == 30
    return receipt


def render(role):
    frozen = check_driver()
    native_lock = verify_native()
    assert native_lock['actual_role_outputs_absent_at_publication'] is True
    for previous in ROLES[:ROLES.index(role)]:
        verify_role(previous)
    destination = OUT / 'renders' / role
    assert not destination.exists() and not (OUT / f'RENDER-{role}.json').exists()
    destination.mkdir(parents=True)
    plugin = (frozen['reference_bundle'] if role == 'reference' else
              frozen['old_bundle'] if role == 'old-arm64' else frozen['new_bundle'])
    arch = '-x86_64' if role.endswith('x86_64') else '-arm64'

    def one(job):
        path = job['reference_plan'] if role == 'reference' else job['fatstack_plan']
        command = ['/usr/bin/arch', arch, str(HOST), '--plugin', plugin,
                   '--input', str(job['input']), '--output', str(destination / job['name']),
                   '--plan', str(path), '--sample-rate', str(job['rate']), '--block-size', str(job['block'])]
        log = OUT / f'{role}-{job["name"]}.log'
        with log.open('x') as stream:
            completed = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
        print(role, job['name'], 'returncode', completed.returncode, flush=True)
        return {'job': job['name'], 'command': command, 'returncode': completed.returncode,
                'log': str(log), 'log_sha256': sha(log)}

    with ThreadPoolExecutor(max_workers=3) as executor:
        runs = list(executor.map(one, jobs()))
    dump_new(OUT / f'RENDER-{role}-ATTEMPT.json', {'runs': runs})
    assert all(run['returncode'] == 0 for run in runs), runs
    metadata = []
    for job in jobs():
        path = job['reference_plan'] if role == 'reference' else job['fatstack_plan']
        for case in read(path)['cases']:
            metadata.append(verify_manifest(role, job, case, frozen))
    assert sum(len(list((destination / job['name']).glob('*/*.wav'))) for job in jobs()) == 102
    check_driver()
    verify_native()
    files = {str(path): sha(path) for path in sorted(destination.rglob('*')) if path.is_file()}
    files.update({run['log']: run['log_sha256'] for run in runs})
    dump_new(OUT / f'RENDER-{role}.json', {
        'status': 'ALL102_ACTUAL_OUTPUTS_COMPLETE_AND_METADATA_VERIFIED', 'role': role, 'outputs': 102,
        'original_freeze_sha256': FROZEN_SHA,
        'driver_lock_sha256': sha(OUT / 'DRIVER-FROZEN-BEFORE.json'),
        'native_predictions_lock_sha256': sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'),
        'runs': runs, 'metadata_checks': metadata, 'files': files})
    verify_role(role)
    print(json.dumps({'role': role, 'outputs': 102, 'receipt_sha256': sha(OUT / f'RENDER-{role}.json')}), flush=True)


def metric(actual, expected):
    difference = actual.astype(np.float64) - expected.astype(np.float64)
    absolute = np.abs(difference)
    rms = float(np.sqrt(np.mean(difference * difference)))
    expected_rms = float(np.sqrt(np.mean(expected.astype(np.float64) ** 2)))
    max_index = np.unravel_index(int(np.argmax(absolute)), absolute.shape)
    equal = int(np.count_nonzero(actual.view(np.uint32) == expected.view(np.uint32)))
    maximum = float(np.max(absolute))
    return {'max_abs_error': maximum, 'rmse': rms,
            'relative_rms_db': float(20 * np.log10(max(rms, 1e-30) / max(expected_rms, 1e-30))),
            'mean_signed_error': float(np.mean(difference)), 'expected_rms': expected_rms,
            'audio_bytes_equal': actual.tobytes() == expected.tobytes(),
            'equal_samples': equal, 'different_samples': int(actual.size) - equal,
            'numerically_equal_samples': int(np.count_nonzero(actual == expected)),
            'samples': int(actual.size), 'passes_1e_minus6': maximum <= TOLERANCE,
            'samples_over_1e_minus6': int(np.count_nonzero(absolute > TOLERANCE)),
            'maximum_at_frame_channel': [int(i) for i in max_index]}


def summarize(rows, comparison):
    metrics = [comparison(row) for row in rows]
    assert metrics
    return {'recordings': len(metrics), 'mean_recording_rmse': float(np.mean([m['rmse'] for m in metrics])),
            'worst_raw_maximum': max(m['max_abs_error'] for m in metrics),
            'passes_1e_minus6': sum(m['passes_1e_minus6'] for m in metrics),
            'bitwise_equal_recordings': sum(m['audio_bytes_equal'] for m in metrics),
            'equal_samples': sum(m['equal_samples'] for m in metrics),
            'different_samples': sum(m['different_samples'] for m in metrics),
            'samples_over_1e_minus6': sum(m['samples_over_1e_minus6'] for m in metrics),
            'samples': sum(m['samples'] for m in metrics)}


def analyze():
    check_driver()
    verify_native()
    for role in ROLES:
        verify_role(role)
    assert not (OUT / 'RESULTS.json').exists()
    rows, silence_rows = [], []
    for record in records():
        arrays = {role: load_audio(output_path(role, record), record['rate']) for role in ROLES + ['native208']}
        reference = arrays['reference']
        accuracy = {role: metric(arrays[role], reference) for role in OWN_ROLES + ['native208']}
        architecture = {'new_ARM_vs_native208': metric(arrays['new-arm64'], arrays['native208']),
                        'new_x64_vs_new_ARM': metric(arrays['new-x86_64'], arrays['new-arm64']),
                        'new_ARM_vs_old_ARM': metric(arrays['new-arm64'], arrays['old-arm64'])}
        old, new = accuracy['old-arm64'], accuracy['new-arm64']
        regression = {'rmse_delta': new['rmse'] - old['rmse'],
                      'max_abs_error_delta': new['max_abs_error'] - old['max_abs_error'],
                      'equal_samples_delta': new['equal_samples'] - old['equal_samples'],
                      'samples_over_tolerance_delta': new['samples_over_1e_minus6'] - old['samples_over_1e_minus6'],
                      'worse_rmse': new['rmse'] > old['rmse'],
                      'worse_maximum': new['max_abs_error'] > old['max_abs_error'],
                      'fewer_equal_samples': new['equal_samples'] < old['equal_samples'],
                      'lost_tolerance_pass': old['passes_1e_minus6'] and not new['passes_1e_minus6']}
        serial = {key: value for key, value in record.items() if key != 'input'}
        row = serial | {'key': record_key(record),
                        'raw_audio_sha256': {role: raw_sha(audio) for role, audio in arrays.items()},
                        'architecture': architecture, 'reference_accuracy': accuracy,
                        'new_ARM_vs_old_ARM_reference_regression': regression}
        rows.append(row)
        if record['kind'] == 'silence':
            silence_rows.append(serial | {'products': {role: {
                'numerically_exact_zero': bool(np.all(arrays[role] == 0)),
                'positive_zero_bits_only': bool(np.all(arrays[role].view(np.uint32) == 0)),
                'nonzero_samples': int(np.count_nonzero(arrays[role])),
                'negative_zero_samples': int(np.count_nonzero(arrays[role].view(np.uint32) == 0x80000000)),
                'peak': float(np.max(np.abs(arrays[role])))} for role in OWN_ROLES + ['native208']},
                'reference_peak': float(np.max(np.abs(reference)))})
    summaries = []
    for suite in ['main', 'odd-reused', 'main+odd-reused']:
        for rate in RATES:
            for kind in ['audio', 'silence']:
                selected = [row for row in rows if row['rate'] == rate and row['kind'] == kind and
                            (suite == 'main+odd-reused' or row['suite'] == ('odd' if suite == 'odd-reused' else 'main'))]
                if not selected:
                    continue
                for role in OWN_ROLES + ['native208']:
                    summaries.append({'suite': suite, 'rate': rate, 'kind': kind, 'model': role} |
                                     summarize(selected, lambda row: row['reference_accuracy'][role]))
    per_rate = []
    for rate in RATES:
        selected = [row for row in rows if row['suite'] == 'main' and row['rate'] == rate and row['kind'] == 'audio']
        old = summarize(selected, lambda row: row['reference_accuracy']['old-arm64'])
        new = summarize(selected, lambda row: row['reference_accuracy']['new-arm64'])
        c0 = [row for row in selected if row['static_C0']]
        assert len(selected) == 24 and len(c0) == 15
        old_pass = sum(row['reference_accuracy']['old-arm64']['passes_1e_minus6'] for row in c0)
        new_pass = sum(row['reference_accuracy']['new-arm64']['passes_1e_minus6'] for row in c0)
        per_rate.append({'rate': rate, 'primary_main_audio': {'old': old, 'new': new},
                         'static_C0_audio_conditions': len(c0), 'old_C0_tolerance_passes': old_pass,
                         'new_C0_tolerance_passes': new_pass,
                         'mean_recording_rmse_strictly_improves': new['mean_recording_rmse'] < old['mean_recording_rmse'],
                         'worst_raw_maximum_within_old_plus_1e_minus6': new['worst_raw_maximum'] <= old['worst_raw_maximum'] + TOLERANCE,
                         'static_C0_tolerance_pass_count_not_decreased': new_pass >= old_pass})
    quiet = [row for row in rows if row['suite'] == 'main' and row['case'] == 'F0_C0_G0' and row['probe'] == 'quiet_periodic_multitone.wav']
    assert len(quiet) == 3
    gates = {
        'all_outputs_finite_and_metadata_exact': True,
        'own_product_24_silence_controls_numerically_exact_zero': all(
            item['products'][role]['numerically_exact_zero'] for item in silence_rows for role in OWN_ROLES),
        'native208_24_silence_controls_numerically_exact_zero': all(
            item['products']['native208']['numerically_exact_zero'] for item in silence_rows),
        'three_F0_C0_G0_quiet_reference_recordings_bitwise_exact': all(
            row['reference_accuracy']['new-arm64']['audio_bytes_equal'] for row in quiet),
        'all102_new_ARM_bitwise_exact_native208': all(row['architecture']['new_ARM_vs_native208']['audio_bytes_equal'] for row in rows),
        'all102_new_x64_within_1e_minus6_new_ARM': all(row['architecture']['new_x64_vs_new_ARM']['passes_1e_minus6'] for row in rows),
        'every_rate_main_audio_mean_recording_rmse_strictly_improves': all(item['mean_recording_rmse_strictly_improves'] for item in per_rate),
        'every_rate_main_audio_worst_raw_maximum_within_old_plus_1e_minus6': all(item['worst_raw_maximum_within_old_plus_1e_minus6'] for item in per_rate),
        'every_rate_static_C0_tolerance_pass_count_not_decreased': all(item['static_C0_tolerance_pass_count_not_decreased'] for item in per_rate),
    }
    regressions = [row for row in rows if any(row['new_ARM_vs_old_ARM_reference_regression'][name]
                   for name in ['worse_rmse', 'worse_maximum', 'fewer_equal_samples', 'lost_tolerance_pass'])]
    architecture = {name: summarize(rows, lambda row: row['architecture'][name]) for name in rows[0]['architecture']}
    result = {'original_freeze_sha256': FROZEN_SHA,
              'driver_lock_sha256': sha(OUT / 'DRIVER-FROZEN-BEFORE.json'),
              'native_predictions_lock_sha256': sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'),
              'role_receipt_sha256': {role: sha(OUT / f'RENDER-{role}.json') for role in ROLES},
              'outputs_per_role': 102, 'actual_roles': ROLES,
              'comparison': 'All complete raw float32 stereo samples; no alignment, scaling, gain fit, warmup, trim or omitted regressions.',
              'gates': gates, 'all_declared_gates_pass': all(gates.values()),
              'primary_per_rate_gates': per_rate, 'architecture_summary': architecture,
              'reference_accuracy_summary': summaries, 'silence_controls': silence_rows,
              'quiet_F0_reference_controls': [{'rate': row['rate'], 'key': row['key'],
                   'metric': row['reference_accuracy']['new-arm64']} for row in quiet],
              'regression_count_any_metric': len(regressions), 'regressions': regressions, 'records': rows,
              'limitation': 'Finite fresh cohort measures engineering accuracy; passing gates does not establish whole-plugin sample identity. Odd repeats reuse main inputs and are excluded from primary main improvement gates.'}
    dump_new(OUT / 'RESULTS.json', result)
    with (OUT / 'REFERENCE-SUMMARY.csv').open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(summaries[0]))
        writer.writeheader()
        writer.writerows(summaries)
    flat = [{key: row[key] for key in ['key', 'suite', 'rate', 'block', 'case', 'probe', 'kind']} |
            row['new_ARM_vs_old_ARM_reference_regression'] for row in rows]
    with (OUT / 'PER-CASE-REGRESSIONS.csv').open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(flat[0]))
        writer.writeheader()
        writer.writerows(flat)
    lines = ['# Fresh unity v0.2.8 validation', '',
             'All samples scored raw, with startup, automation, quiet intervals and reentry retained.', '',
             f'Declared gates: {sum(gates.values())}/{len(gates)} pass.',
             f'Conditions per role: 96 main (72 audio +24 silence) and6 reused odd audio.',
             f'Per-case regressions in any retained metric: {len(regressions)}.', '',
             '| Gate | Pass |', '|---|---|']
    lines += [f'| {name} | {value} |' for name, value in gates.items()]
    lines += ['', '| Rate | Old mean recording RMS | New mean recording RMS | Old worst max | New worst max | C0 pass old/new |', '|---|---:|---:|---:|---:|---:|']
    for item in per_rate:
        old, new = item['primary_main_audio']['old'], item['primary_main_audio']['new']
        lines.append(f'| {item["rate"]} | {old["mean_recording_rmse"]:.12g} | {new["mean_recording_rmse"]:.12g} | {old["worst_raw_maximum"]:.12g} | {new["worst_raw_maximum"]:.12g} | {item["old_C0_tolerance_passes"]}/{item["new_C0_tolerance_passes"]} |')
    lines += ['', 'Full metrics and every regression are retained in RESULTS.json and PER-CASE-REGRESSIONS.csv. Odd repeats have separate summary rows.', '',
              result['limitation'], '']
    with (OUT / 'REPORT.md').open('x') as stream:
        stream.write('\n'.join(lines))
    check_driver()
    verify_native()
    for role in ROLES:
        verify_role(role)
    evidence_paths = [OUT / 'RESULTS.json', OUT / 'REFERENCE-SUMMARY.csv', OUT / 'PER-CASE-REGRESSIONS.csv', OUT / 'REPORT.md',
                      OUT / 'DRIVER-FROZEN-BEFORE.json', OUT / 'NATIVE-PREDICTIONS-FROZEN.json']
    evidence_paths += [OUT / f'RENDER-{role}.json' for role in ROLES]
    dump_new(OUT / 'FROZEN-AFTER.json', {'all_original_and_driver_dependencies_unchanged': True,
             'all_native_and_actual_output_hashes_verified': True,
             'original_freeze_sha256': FROZEN_SHA,
             'files': {str(path): sha(path) for path in evidence_paths},
             'all_declared_gates_pass': all(gates.values())})
    print(json.dumps({'gates': gates, 'per_rate': per_rate, 'architecture': architecture,
                      'regressions': len(regressions), 'results_sha256': sha(OUT / 'RESULTS.json')}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['freeze', 'native', 'render', 'analyze'])
    parser.add_argument('--role', choices=ROLES)
    arguments = parser.parse_args()
    if arguments.stage == 'render':
        assert arguments.role is not None
        render(arguments.role)
    else:
        assert arguments.role is None
        globals()[arguments.stage]()
