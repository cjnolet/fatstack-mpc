#!/usr/bin/env python3
"""Explicit frozen native/render stages for the bounded high-Color study.

Adapted from the reviewed unseen-unity-v028 driver (f59db8e6759b8949713a5b00
a955da027ab963aed3cd0f1a0c9f86f642ea6515). Public host-cache and float-peak
metadata checks, native ABI and raw metric arithmetic retain that instrument.
There is no audio-loading side effect on import and no fitting/analyze stage.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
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
FROZEN_SHA = (hashlib.sha256((OUT / 'FROZEN-BEFORE.json').read_bytes()).hexdigest()
              if (OUT / 'FROZEN-BEFORE.json').exists() else None)
NATIVE_SHA = 'b509783af4af610e743fcaec09a0bff2bc991b5742fcf1757f3063668de4e68d'
ROLES = ['fatstack', 'reference']
NAMES = ['Output', 'Fatness', 'Color', 'Gain']
PROBES = ['full.wav', 'half.wav']
COLORS = {'C0p0': 0., 'C0p5': .5, 'C0p75': .75, 'C1p0': 1.}
TOLERANCE = 1e-6
sys.dont_write_bytecode = True


def sha(filename):
    return hashlib.sha256(Path(filename).read_bytes()).hexdigest()


def read(filename):
    return json.loads(Path(filename).read_text())


def dump_new(filename, value):
    with Path(filename).open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def bits(value):
    return int(np.float32(value).view(np.uint32))


def raw_sha(value):
    return hashlib.sha256(value.tobytes()).hexdigest()


def verify_files(files):
    for filename, digest in files.items():
        assert sha(filename) == digest, ('Frozen dependency changed', filename)


def inventory(folder):
    return {str(p): sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}


def check():
    assert FROZEN_SHA is not None, 'Prepare and review FROZEN-BEFORE.json before audio.'
    assert sha(OUT / 'FROZEN-BEFORE.json') == FROZEN_SHA
    frozen = read(OUT / 'FROZEN-BEFORE.json')
    verify_files(frozen['files'])
    for filename, target in frozen['input_symlinks'].items():
        assert os.readlink(filename) == target, ('Frozen input symlink changed', filename)
    assert frozen['files'][str(Path(__file__).resolve())] == sha(Path(__file__))
    assert frozen['files'][str((OUT / 'JOBS.json').resolve())] == sha(OUT / 'JOBS.json')
    assert sha(frozen['native_predictor']) == NATIVE_SHA
    assert frozen['expected_metadata']['fatstack'] == {'plugin_name': 'Fatstack', 'plugin_version': '0.2.8'}
    assert frozen['expected_metadata']['reference'] == {'plugin_name': 'SausageFattener', 'plugin_version': '1.4.1.0'}
    return frozen


def jobs(role=None):
    assert role in [None, 'native208', 'fatstack', 'reference']
    declaration = read(OUT / 'JOBS.json')
    assert declaration['expected_actual'] == {'fatstack': 16, 'reference': 28}
    assert declaration['expected_native'] == 28
    result = []
    for item in declaration['jobs']:
        assert item['suite'] in ['silent', 'cold'] and item['rate'] in [48000, 96000]
        assert item['block'] == 128 and item['name'] == f"{item['suite']}-{item['rate']}"
        assert set(item['actual_roles']) == ({'fatstack', 'reference'} if item['suite'] == 'silent' else {'reference'})
        assert item['native'] is True
        job = dict(item)
        for field in ['input', 'reference_plan', 'fatstack_plan']:
            job[field] = Path(job[field])
            assert job[field].is_absolute()
        if role is None or (role == 'native208' and item['native']) or role in item['actual_roles']:
            result.append(job)
    assert len({item['name'] for item in declaration['jobs']}) == 4
    assert {(item['suite'], item['rate']) for item in declaration['jobs']} == {
        (suite, rate) for suite in ['silent', 'cold'] for rate in [48000, 96000]}
    return result


def _plan(job, role):
    plan = job['reference_plan' if role == 'reference' else 'fatstack_plan']
    value = read(plan)
    expected_names = set(COLORS) if job['suite'] == 'silent' else set(COLORS) - {'C0p0'}
    assert len(value['cases']) == len(expected_names)
    assert {case['name'] for case in value['cases']} == expected_names
    for case in value['cases']:
        color = COLORS[case['name']]
        expected = ({'0': 0., '1': color, '2': .5} if role == 'reference' else
                    {'Output': .8, 'Fatness': 0., 'Color': color, 'Gain': .5})
        same_mapping(case['parameters'], expected)
        assert not case.get('events', [])
    return plan, value['cases']


def records(role):
    assert role in ['native208', 'fatstack', 'reference']
    result = []
    for job in jobs(role):
        plan, cases = _plan(job, role)
        for case in cases:
            for probe in PROBES:
                result.append({'suite': job['suite'], 'rate': job['rate'], 'name': job['name'],
                               'case': case['name'], 'color': COLORS[case['name']],
                               'level': Path(probe).stem, 'probe': probe, 'plan': plan,
                               'input': job['input'] / probe, 'parameters': case['parameters']})
    assert len(result) == (16 if role == 'fatstack' else 28)
    return result


def _key(record):
    return '/'.join([record['name'], record['case'], record['probe']])


def path(role, record):
    assert role in ['native208', 'fatstack', 'reference']
    return OUT / 'renders' / role / record['name'] / record['case'] / record['probe']


def load(filename, rate, suite):
    assert suite in ['silent', 'cold']
    actual_rate, audio = wavfile.read(filename)
    assert actual_rate == rate and audio.dtype == np.float32, filename
    assert audio.shape == ((30 if suite == 'silent' else 22) * rate, 2), filename
    assert np.isfinite(audio).all(), filename
    return audio


def same_mapping(actual, expected):
    assert set(actual) == set(expected), (actual, expected)
    assert all(bits(actual[name]) == bits(value) for name, value in expected.items()), (actual, expected)


def _public_parameters(metadata, case):
    actual = metadata['actual_parameters']
    assert len({item['index'] for item in actual}) == len(actual)
    result = {}
    for name, value in case['parameters'].items():
        matches = [item for item in actual if item['id'] == name or item['name'] == name]
        assert len(matches) == 1, (name, matches)
        item = matches[0]
        assert bits(item['normalized']) == bits(value), (name, item['normalized'], value)
        result[name] = {'index': item['index'], 'id': item['id'], 'name': item['name'],
                        'requested_and_public_normalized_bits': bits(value)}
    for item in actual:
        if item['name'] in ['Bypass', 'Program']:
            assert bits(item['normalized']) == bits(0.)
    return result


def _verify_manifest(role, job, case, frozen):
    folder = OUT / 'renders' / role / job['name'] / case['name']
    filename = folder / 'manifest.json'
    metadata = read(filename)
    plugin = frozen['reference_bundle' if role == 'reference' else 'baseline_bundle']
    assert Path(metadata['plugin']).resolve() == Path(plugin).resolve()
    for field, value in frozen['expected_metadata'][role].items():
        assert metadata[field] == value
    assert metadata['host'] == 'JUCE 8.0.12'
    assert metadata['sample_rate'] == job['rate'] and metadata['buffer_size'] == 128
    assert metadata['warmup_cycles'] == 0 and metadata['latency_compensation'] is False
    same_mapping(metadata['normalized_parameters'], case['parameters'])
    assert metadata['automation_events'] == []
    public = _public_parameters(metadata, case)
    rows = metadata['files']
    assert len(rows) == 2 and {row['file'] for row in rows} == set(PROBES)
    assert {p.name for p in folder.glob('*.wav')} == set(PROBES)
    assert not list(folder.glob('*.tmp*'))
    for row in rows:
        assert row['frames'] == (30 if job['suite'] == 'silent' else 22) * job['rate']
        assert row['latency_samples'] == 0
        assert Path(row['input']).resolve() == (job['input'] / row['file']).resolve()
        audio = load(folder / row['file'], job['rate'], job['suite'])
        peak = float(np.max(np.abs(audio)))
        rms = float(np.sqrt(np.mean(audio.astype(np.float64) ** 2)))
        assert bits(row['peak']) == bits(peak), (row['peak'], peak)
        assert np.isclose(row['rms'], rms, rtol=1e-10, atol=1e-18), (row['rms'], rms)
    return {'manifest': str(filename), 'sha256': sha(filename), 'public_parameters': public,
            'frames_rate_float32_stereo_finite_parameters_events_warmup_latency_verified': True}


def verify_native():
    frozen = check()
    receipt = read(OUT / 'NATIVE-PREDICTIONS-FROZEN.json')
    assert receipt['original_freeze_sha256'] == FROZEN_SHA
    assert receipt['native_predictor_sha256'] == NATIVE_SHA
    assert receipt['actual_outputs_absent_at_publication'] is True
    verify_files(receipt['files'])
    expected = {_key(record): record for record in records('native208')}
    assert len(receipt['records']) == 28
    assert {item['key'] for item in receipt['records']} == set(expected)
    for item in receipt['records']:
        record = expected[item['key']]
        filename = path('native208', record)
        assert filename == OUT / item['file'] and sha(filename) == item['sha256']
        audio = load(filename, record['rate'], record['suite'])
        assert raw_sha(audio) == item['raw_audio_sha256']
        assert item['rate'] == record['rate'] and item['suite'] == record['suite']
        assert item['status'] == 0 and item['frames'] == len(audio) and item['channels'] == 2 and item['dtype'] == 'float32'
    for job in jobs('native208'):
        _, cases = _plan(job, 'native208')
        for case in cases:
            folder = OUT / 'renders/native208' / job['name'] / case['name']
            metadata = read(folder / 'manifest.json')
            assert metadata['native_predictor'] == frozen['native_predictor']
            assert metadata['native_predictor_sha256'] == NATIVE_SHA
            assert metadata['sample_rate'] == job['rate'] and metadata['buffer_size'] == 128
            assert metadata['warmup_cycles'] == 0 and metadata['automation_events'] == []
            same_mapping(metadata['normalized_parameters'], case['parameters'])
            assert metadata['no_alignment_scaling_or_trim'] is True
            assert len(metadata['files']) == 2
            assert {item['key'] for item in metadata['files']} == {
                '/'.join([job['name'], case['name'], probe]) for probe in PROBES}
    assert set(inventory(OUT / 'renders/native208')) == set(receipt['files'])
    return receipt


def native():
    frozen = check()
    assert not (OUT / 'renders').exists()
    assert not (OUT / 'NATIVE-PREDICTIONS-FROZEN.json').exists()
    # The only native-library load is inside this explicitly invoked audio stage.
    library = ctypes.CDLL(frozen['native_predictor'])
    api = library.render_schedule
    floats = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    integers = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
    api.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int, integers, floats, ctypes.c_int, ctypes.c_double]
    api.restype = ctypes.c_int
    event_frames = np.empty(0, dtype=np.int32)
    event_values = np.empty((0, 4), dtype=np.float32)
    published = []
    for job in jobs('native208'):
        _, cases = _plan(job, 'native208')
        assert {p.name for p in job['input'].glob('*.wav')} == set(PROBES)
        for case in cases:
            initial = np.ascontiguousarray([case['parameters'][name] for name in NAMES], dtype=np.float32)
            folder = OUT / 'renders/native208' / job['name'] / case['name']
            folder.mkdir(parents=True)
            rows = []
            for probe in PROBES:
                audio = np.ascontiguousarray(load(job['input'] / probe, job['rate'], job['suite']))
                output = np.full(audio.shape, np.nan, dtype=np.float32)
                status = api(len(audio), audio, output, initial, 0, event_frames, event_values, 128, float(job['rate']))
                if status != 0 or not np.isfinite(output).all():
                    dump_new(OUT / 'NATIVE-VALIDATION-FAILURE.json', {
                        'original_freeze_sha256': FROZEN_SHA, 'job': job['name'],
                        'case': case['name'], 'probe': probe, 'status': status,
                        'nonfinite_output_words': int(np.count_nonzero(~np.isfinite(output))),
                        'existing_outputs_preserved': inventory(OUT / 'renders/native208')})
                assert status == 0 and np.isfinite(output).all(), (job['name'], case['name'], probe, status)
                filename = folder / probe
                assert not filename.exists()
                wavfile.write(filename, job['rate'], output)
                assert load(filename, job['rate'], job['suite']).tobytes() == output.tobytes()
                item = {'key': '/'.join([job['name'], case['name'], probe]),
                        'file': str(filename.relative_to(OUT)), 'sha256': sha(filename),
                        'raw_audio_sha256': raw_sha(output), 'rate': job['rate'],
                        'suite': job['suite'], 'frames': len(output), 'channels': 2,
                        'dtype': 'float32', 'status': status,
                        'scope': 'Cold positive native only; no actual baseline counterpart.' if job['suite'] == 'cold' else 'Silent-first native with actual baseline parity gate.'}
                rows.append(item)
                published.append(item)
            dump_new(folder / 'manifest.json', {
                'native_predictor': frozen['native_predictor'], 'native_predictor_sha256': NATIVE_SHA,
                'sample_rate': job['rate'], 'buffer_size': 128, 'warmup_cycles': 0,
                'normalized_parameters': case['parameters'], 'automation_events': [],
                'no_alignment_scaling_or_trim': True, 'files': rows})
        print('Native complete:', job['name'], flush=True)
    check()
    assert len(published) == 28
    assert not any((OUT / 'renders' / role).exists() for role in ROLES)
    dump_new(OUT / 'NATIVE-PREDICTIONS-FROZEN.json', {
        'status': 'ALL28_NATIVE_PREDICTIONS_FROZEN_BEFORE_ANY_ACTUAL',
        'original_freeze_sha256': FROZEN_SHA, 'native_predictor_sha256': NATIVE_SHA,
        'actual_outputs_absent_at_publication': True,
        'silent_actual_parity_predictions': 16, 'cold_positive_native_only_predictions': 12,
        'records': published, 'files': inventory(OUT / 'renders/native208')})
    verify_native()
    print('Native lock:', sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'), flush=True)


def _parity():
    rows = []
    for record in records('fatstack'):
        actual = load(path('fatstack', record), record['rate'], record['suite'])
        predicted = load(path('native208', record), record['rate'], record['suite'])
        rows.append({'key': _key(record), 'metric': metric(actual, predicted)})
    assert len(rows) == 16
    return {'recordings': 16, 'all16_bitwise_exact': all(item['metric']['audio_bytes_equal'] for item in rows),
            'channel_words': sum(item['metric']['samples'] for item in rows), 'records': rows}


def verify_role(role):
    assert role in ROLES
    frozen = check()
    verify_native()
    receipt = read(OUT / f'RENDER-{role}.json')
    assert receipt['role'] == role and receipt['outputs'] == (16 if role == 'fatstack' else 28)
    assert receipt['original_freeze_sha256'] == FROZEN_SHA
    assert receipt['native_predictions_lock_sha256'] == sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json')
    assert len(receipt['runs']) == len(jobs(role)) and all(item['returncode'] == 0 for item in receipt['runs'])
    assert {item['job'] for item in receipt['runs']} == {job['name'] for job in jobs(role)}
    verify_files(receipt['files'])
    metadata = []
    for job in jobs(role):
        _, cases = _plan(job, role)
        metadata += [_verify_manifest(role, job, case, frozen) for case in cases]
    assert len(metadata) == (8 if role == 'fatstack' else 14)
    assert sum(1 for p in (OUT / 'renders' / role).rglob('*.wav')) == (16 if role == 'fatstack' else 28)
    if role == 'fatstack':
        parity = _parity()
        assert parity == receipt['native_parity'] and parity['all16_bitwise_exact']
    else:
        assert receipt['baseline_receipt_sha256'] == sha(OUT / 'RENDER-fatstack.json')
    return receipt


def render(role):
    assert role in ROLES
    frozen = check()
    verify_native()
    if role == 'reference':
        verify_role('fatstack')  # Exact all16 parity is mandatory before reference.
    else:
        assert not (OUT / 'renders/reference').exists()
    destination = OUT / 'renders' / role
    assert not destination.exists() and not (OUT / f'RENDER-{role}.json').exists()
    destination.mkdir(parents=True)
    plugin = frozen['reference_bundle' if role == 'reference' else 'baseline_bundle']

    def one(job):
        plan, _ = _plan(job, role)
        assert {p.name for p in job['input'].glob('*.wav')} == set(PROBES)
        command = ['/usr/bin/arch', '-arm64', str(frozen['host']), '--plugin', str(plugin),
                   '--input', str(job['input']), '--output', str(destination / job['name']),
                   '--plan', str(plan), '--sample-rate', str(job['rate']), '--block-size', '128']
        log = OUT / f'{role}-{job["name"]}.log'
        with log.open('x') as stream:
            completed = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
        print(role, job['name'], 'returncode', completed.returncode, flush=True)
        return {'job': job['name'], 'command': command, 'returncode': completed.returncode,
                'log': str(log), 'log_sha256': sha(log)}

    with ThreadPoolExecutor(max_workers=2) as executor:
        runs = list(executor.map(one, jobs(role)))
    dump_new(OUT / f'RENDER-{role}-ATTEMPT.json', {
        'original_freeze_sha256': FROZEN_SHA,
        'native_predictions_lock_sha256': sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'), 'runs': runs})
    try:
        assert all(item['returncode'] == 0 for item in runs), runs
        metadata = []
        for job in jobs(role):
            _, cases = _plan(job, role)
            metadata += [_verify_manifest(role, job, case, frozen) for case in cases]
        assert sum(1 for p in destination.rglob('*.wav')) == (16 if role == 'fatstack' else 28)
        parity = _parity() if role == 'fatstack' else None
        if parity is not None:
            assert parity['all16_bitwise_exact'], parity
        check()
        verify_native()
    except Exception as error:
        dump_new(OUT / f'RENDER-{role}-VALIDATION-FAILURE.json', {
            'exception': repr(error), 'existing_audio_not_overwritten_or_rerendered': True,
            'original_freeze_sha256': FROZEN_SHA, 'files': inventory(destination)})
        raise
    files = inventory(destination)
    files.update({item['log']: item['log_sha256'] for item in runs})
    receipt = {'status': 'ALL_DECLARED_ACTUAL_OUTPUTS_COMPLETE_AND_METADATA_VERIFIED',
               'role': role, 'outputs': 16 if role == 'fatstack' else 28,
               'original_freeze_sha256': FROZEN_SHA,
               'native_predictions_lock_sha256': sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'),
               'runs': runs, 'metadata_checks': metadata, 'files': files}
    if role == 'fatstack':
        receipt['native_parity'] = parity
    else:
        receipt['baseline_receipt_sha256'] = sha(OUT / 'RENDER-fatstack.json')
    dump_new(OUT / f'RENDER-{role}.json', receipt)
    verify_role(role)
    print(role, 'receipt:', sha(OUT / f'RENDER-{role}.json'), flush=True)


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


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['native', 'render'])
    parser.add_argument('--role', choices=ROLES)
    arguments = parser.parse_args()
    if arguments.stage == 'native':
        assert arguments.role is None
        native()
    else:
        assert arguments.role is not None
        render(arguments.role)
