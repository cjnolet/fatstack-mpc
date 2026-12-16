#!/usr/bin/env python3
"""Explicit frozen static native/actual stages, with fresh instance per probe.

Instrument lineage: gain-audit/driver.py, SHA3e7a2a6e96ca587fdf9ea476210e66dd
6b6c0e1159e8acb63bf182a17b7aa91c. No model load occurs on import/preflight.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import ctypes
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROLES = ['h1-arm64', 'h2-arm64', 'h2-x86_64', 'reference']
NATIVE_ROLES = ['native-h1', 'native-h2']
NAMES = ['Output', 'Fatness', 'Color', 'Gain']
PROBES = ['full.wav', 'half.wav']
sys.dont_write_bytecode = True


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def scalar(value):
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(f'Unsupported type {type(value).__name__}')


def dump_new(path, value):
    # Scalar-only JSON adaptation from the approved prior recovery. Encode before
    # exclusive creation and keep allow_nan=False. No metric value is changed.
    encoded = json.dumps(value, indent=2, allow_nan=False, default=scalar) + '\n'
    with Path(path).open('x') as stream:
        stream.write(encoded)


def bits(value):
    return int(np.float32(value).view(np.uint32))


def raw_sha(audio):
    return hashlib.sha256(audio.tobytes()).hexdigest()


def inventory(folder):
    return {str(p): sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}


def verify_files(files):
    for filename, digest in files.items():
        assert sha(filename) == digest, ('Frozen dependency changed', filename)


def same_mapping(actual, expected):
    assert set(actual) == set(expected)
    assert all(bits(actual[k]) == bits(expected[k]) for k in expected), (actual, expected)


def check():
    filename = OUT / 'FROZEN-BEFORE.json'
    assert filename.exists(), 'Hold freeze/audio until H2 artifacts, criteria and root review.'
    frozen = read(filename)
    verify_files(frozen['files'])
    assert frozen['raw_h1_h2_source_sha256'] == '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
    assert frozen['h2_helper_sha256'] == '04ab6e7f012c8677919fbc17dac1b23def030954ed98313dda9c5cd18d37a54c'
    assert frozen['h2_adapter_sha256'] == '6cf6cec2f32e39aac59e4e125699416a0bbf02c18512730a2cf57688b92ad5c0'
    assert frozen['actual_outputs'] == 168 and frozen['native_outputs'] == 84
    return frozen


def jobs():
    declaration = read(OUT / 'JOBS.json')
    assert declaration['expected_actual'] == {role: 42 for role in ROLES}
    assert declaration['expected_native'] == {role: 42 for role in NATIVE_ROLES}
    result = []
    for item in declaration['jobs']:
        job = dict(item)
        rate = job['rate']
        assert rate in [44100, 48000, 96000] and job['name'] == f'r{rate}' and job['block'] == 128
        assert job['prefix_frames'] == ((8 * rate + 255) // 256) * 256
        assert job['live_frames'] == round(2.5 * rate) and job['tail_frames'] == round(.25 * rate)
        assert job['frames'] == sum(job[k] for k in ['prefix_frames', 'live_frames', 'tail_frames'])
        for key in ['input', 'own_plan', 'reference_plan']:
            job[key] = Path(job[key])
            assert job[key].is_absolute() and job[key].is_relative_to(OUT)
        assert {p.name for p in job['input'].iterdir()} == set(PROBES)
        result.append(job)
    assert len(result) == 3 and {j['rate'] for j in result} == {44100, 48000, 96000}
    return result


def plan(job, role):
    assert role in ROLES + NATIVE_ROLES
    filename = job['reference_plan' if role == 'reference' else 'own_plan']
    cases = read(filename)['cases']
    positions = read(OUT / 'INPUTS.json')['positions']
    assert len(cases) == 7 and [c['name'] for c in cases] == [f'G{i}' for i in range(7)]
    for case, position in zip(cases, positions):
        assert not case.get('events', [])
        gain = position['normalized']
        expected = ({'0': 0., '1': 0., '2': gain} if role == 'reference' else
                    {'Output': .8, 'Fatness': 0., 'Color': 0., 'Gain': gain})
        same_mapping(case['parameters'], expected)
    return filename, cases


def records():
    result = []
    positions = read(OUT / 'INPUTS.json')['positions']
    for job in jobs():
        _, own = plan(job, 'h1-arm64')
        _, reference = plan(job, 'reference')
        for case, ref, position in zip(own, reference, positions):
            assert case['name'] == ref['name'] == position['case']
            assert bits(case['parameters']['Gain']) == bits(ref['parameters']['2'])
            for probe in PROBES:
                result.append({k: job[k] for k in ['name', 'rate', 'block', 'frames',
                    'prefix_frames', 'live_frames', 'tail_frames']} |
                    {'case': case['name'], 'probe': probe, 'normalized': position['normalized'],
                     'normalized_bits': position['bits'], 'kind': position['kind'],
                     'key': f"{job['name']}/{case['name']}/{probe}"})
    assert len(result) == 42
    return result


def path(role, record):
    return OUT / 'renders' / role / record['key']


def load(filename, record):
    rate, audio = wavfile.read(filename)
    assert rate == record['rate'] and audio.shape == (record['frames'], 2)
    assert audio.dtype == np.float32 and np.isfinite(audio).all(), filename
    return audio


def metric(actual, expected):
    difference = actual.astype(np.float64) - expected.astype(np.float64)
    absolute = np.abs(difference)
    rms = float(np.sqrt(np.mean(difference * difference)))
    expected_rms = float(np.sqrt(np.mean(expected.astype(np.float64) ** 2)))
    maximum = float(np.max(absolute))
    equal = int(np.count_nonzero(actual.view(np.uint32) == expected.view(np.uint32)))
    return {'max_abs_error': maximum, 'rmse': rms,
        'relative_rms_db': float(20 * np.log10(max(rms, 1e-30) / max(expected_rms, 1e-30))),
        'mean_signed_error': float(np.mean(difference)), 'expected_rms': expected_rms,
        'audio_bytes_equal': actual.tobytes() == expected.tobytes(),
        'equal_samples': equal, 'different_samples': int(actual.size) - equal,
        'numerically_equal_samples': int(np.count_nonzero(actual == expected)),
        'samples': int(actual.size), 'passes_1e_minus6': maximum <= 1e-6,
        'samples_over_1e_minus6': int(np.count_nonzero(absolute > 1e-6)),
        'maximum_at_frame_channel': list(map(int, np.unravel_index(int(np.argmax(absolute)), absolute.shape)))}


def verify_manifest(role, job, case, frozen):
    folder = OUT / 'renders' / role / job['name'] / case['name']
    filename = folder / 'manifest.json'
    metadata = read(filename)
    binding = frozen['bindings']
    plugin = binding['reference_bundle' if role == 'reference' else 'h1_bundle' if role == 'h1-arm64' else 'h2_bundle']
    assert Path(metadata['plugin']).resolve() == Path(plugin).resolve()
    assert metadata['plugin_name'] == ('SausageFattener' if role == 'reference' else 'Fatstack')
    assert metadata['plugin_version'] == ('1.4.1.0' if role == 'reference' else '0.2.9')
    assert metadata['host'] == 'JUCE 8.0.12'
    assert metadata['sample_rate'] == job['rate'] and metadata['buffer_size'] == 128
    assert metadata['warmup_cycles'] == 0 and metadata['latency_compensation'] is False
    same_mapping(metadata['normalized_parameters'], case['parameters'])
    assert metadata['automation_events'] == []
    public = metadata['actual_parameters']
    assert len({item['index'] for item in public}) == len(public)
    for name, value in case['parameters'].items():
        matches = [item for item in public if item['id'] == name or item['name'] == name]
        assert len(matches) == 1 and bits(matches[0]['normalized']) == bits(value), (name, matches, value)
    if role != 'reference':
        assert all(bits(item['normalized']) == bits(0.) for item in public if item['name'] in ['Bypass', 'Program'])
    assert len(metadata['files']) == 2 and {r['file'] for r in metadata['files']} == set(PROBES)
    assert {p.name for p in folder.glob('*.wav')} == set(PROBES) and not list(folder.glob('*.tmp*'))
    for row in metadata['files']:
        assert row['frames'] == job['frames'] and row['latency_samples'] == 0
        assert Path(row['input']).resolve() == (job['input'] / row['file']).resolve()
        audio = load(folder / row['file'], job)
        assert bits(row['peak']) == bits(np.max(np.abs(audio)))
        assert np.isclose(row['rms'], np.sqrt(np.mean(audio.astype(np.float64) ** 2)), rtol=1e-10, atol=1e-18)
    return {'manifest': str(filename), 'sha256': sha(filename),
        'initial_public_host_cache_normalized_words_exact': True,
        'frames_rate_stereo_float32_finite_no_events_no_warmup_no_latency_verified': True}


def verify_native():
    frozen = check()
    lock = read(OUT / 'NATIVE-PREDICTIONS-FROZEN.json')
    assert lock['original_freeze_sha256'] == sha(OUT / 'FROZEN-BEFORE.json')
    assert lock['actual_outputs_absent_at_publication'] is True
    verify_files(lock['files'])
    expected = {(role, r['key']): r for role in NATIVE_ROLES for r in records()}
    assert len(lock['records']) == 84 and {(r['role'], r['key']) for r in lock['records']} == set(expected)
    for row in lock['records']:
        record = expected[(row['role'], row['key'])]
        filename = path(row['role'], record)
        assert filename == OUT / row['file'] and sha(filename) == row['sha256']
        assert raw_sha(load(filename, record)) == row['raw_audio_sha256'] and row['status'] == 0
    assert set(inventory(OUT / 'renders/native-h1')) | set(inventory(OUT / 'renders/native-h2')) == set(lock['files'])
    return lock


def native():
    frozen = check()
    assert not (OUT / 'renders').exists() and not (OUT / 'NATIVE-PREDICTIONS-FROZEN.json').exists()
    published = []
    for role in NATIVE_ROLES:
        predictor = frozen['bindings']['native_h1' if role == 'native-h1' else 'native_h2']
        library = ctypes.CDLL(predictor)  # Explicit authorized audio stage only.
        api = library.render_schedule
        floats = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
        integers = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
        api.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int, integers, floats, ctypes.c_int, ctypes.c_double]
        api.restype = ctypes.c_int
        event_frames, event_values = np.empty(0, np.int32), np.empty((0, 4), np.float32)
        for job in jobs():
            _, cases = plan(job, role)
            for case in cases:
                initial = np.ascontiguousarray([case['parameters'][n] for n in NAMES], dtype=np.float32)
                folder = OUT / 'renders' / role / job['name'] / case['name']
                folder.mkdir(parents=True)
                output_rows = []
                for probe in PROBES:
                    audio = np.ascontiguousarray(load(job['input'] / probe, job))
                    output = np.full(audio.shape, np.nan, np.float32)
                    status = api(len(audio), audio, output, initial, 0, event_frames, event_values, 128, float(job['rate']))
                    if status != 0 or not np.isfinite(output).all():
                        dump_new(OUT / f'NATIVE-{role}-FAILURE.json', {'role': role, 'job': job['name'],
                            'case': case['name'], 'probe': probe, 'status': status,
                            'nonfinite_words': int(np.count_nonzero(~np.isfinite(output))),
                            'existing_outputs_preserved': inventory(OUT / 'renders')})
                    assert status == 0 and np.isfinite(output).all()
                    filename = folder / probe
                    assert not filename.exists()
                    wavfile.write(filename, job['rate'], output)
                    assert load(filename, job).tobytes() == output.tobytes()
                    row = {'role': role, 'key': f"{job['name']}/{case['name']}/{probe}",
                        'file': str(filename.relative_to(OUT)), 'sha256': sha(filename),
                        'raw_audio_sha256': raw_sha(output), 'status': status}
                    published.append(row)
                    output_rows.append(row)
                dump_new(folder / 'manifest.json', {'native_predictor': predictor,
                    'native_predictor_sha256': sha(predictor), 'sample_rate': job['rate'],
                    'buffer_size': 128, 'warmup_cycles': 0, 'fresh_instance_per_probe': True,
                    'normalized_parameters': case['parameters'], 'automation_events': [], 'files': output_rows})
            print(role, 'complete:', job['name'], flush=True)
    check()
    assert len(published) == 84 and not any((OUT / 'renders' / role).exists() for role in ROLES)
    dump_new(OUT / 'NATIVE-PREDICTIONS-FROZEN.json', {
        'status': 'ALL84_H1_H2_NATIVE_PREDICTIONS_PUBLISHED_BEFORE_ANY_ACTUAL',
        'original_freeze_sha256': sha(OUT / 'FROZEN-BEFORE.json'),
        'actual_outputs_absent_at_publication': True, 'records': published,
        'files': inventory(OUT / 'renders/native-h1') | inventory(OUT / 'renders/native-h2')})
    verify_native()
    print('Native lock:', sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'), flush=True)


def parity(role):
    model = 'native-h1' if role == 'h1-arm64' else 'native-h2'
    rows = [{'key': r['key'], 'metric': metric(load(path(role, r), r), load(path(model, r), r))} for r in records()]
    return {'actual_role': role, 'native_role': model, 'recordings': 42,
        'all42_bitwise_exact': all(r['metric']['audio_bytes_equal'] for r in rows),
        'all42_within_1e_minus6': all(r['metric']['passes_1e_minus6'] for r in rows),
        'channel_words': sum(r['metric']['samples'] for r in rows), 'records': rows}


def verify_role(role):
    frozen = check()
    verify_native()
    receipt = read(OUT / f'RENDER-{role}.json')
    assert receipt['role'] == role and receipt['outputs'] == 42
    assert receipt['original_freeze_sha256'] == sha(OUT / 'FROZEN-BEFORE.json')
    assert receipt['native_lock_sha256'] == sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json')
    assert len(receipt['runs']) == 3 and all(r['returncode'] == 0 for r in receipt['runs'])
    assert {r['job'] for r in receipt['runs']} == {j['name'] for j in jobs()}
    verify_files(receipt['files'])
    for job in jobs():
        _, cases = plan(job, role)
        for case in cases:
            verify_manifest(role, job, case, frozen)
    assert len(list((OUT / 'renders' / role).rglob('*.wav'))) == 42
    if role != 'reference':
        actual = parity(role)
        assert actual == receipt['native_parity']
        passed = actual['all42_within_1e_minus6'] if role == 'h2-x86_64' else actual['all42_bitwise_exact']
        assert passed
    assert receipt['previous_role_receipts_sha256'] == {
        r: sha(OUT / f'RENDER-{r}.json') for r in ROLES[:ROLES.index(role)]}
    return receipt


def render(role):
    frozen = check()
    verify_native()
    for previous in ROLES[:ROLES.index(role)]:
        verify_role(previous)
    destination = OUT / 'renders' / role
    assert not destination.exists() and not (OUT / f'RENDER-{role}.json').exists()
    if role != 'reference':
        assert not (OUT / 'renders/reference').exists()
    destination.mkdir(parents=True)
    binding = frozen['bindings']
    plugin = binding['reference_bundle' if role == 'reference' else 'h1_bundle' if role == 'h1-arm64' else 'h2_bundle']

    def one(job):
        filename, _ = plan(job, role)
        command = ['/usr/bin/arch', '-x86_64' if role == 'h2-x86_64' else '-arm64', binding['host'],
            '--plugin', plugin, '--input', str(job['input']), '--output', str(destination / job['name']),
            '--plan', str(filename), '--sample-rate', str(job['rate']), '--block-size', '128']
        log = OUT / f'{role}-{job["name"]}.log'
        with log.open('x') as stream:
            completed = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
        print(role, job['name'], 'returncode', completed.returncode, flush=True)
        return {'job': job['name'], 'command': command, 'returncode': completed.returncode,
            'log': str(log), 'log_sha256': sha(log)}

    with ThreadPoolExecutor(max_workers=2) as executor:
        runs = list(executor.map(one, jobs()))
    dump_new(OUT / f'RENDER-{role}-ATTEMPT.json', {'runs': runs,
        'original_freeze_sha256': sha(OUT / 'FROZEN-BEFORE.json')})
    try:
        assert all(run['returncode'] == 0 for run in runs)
        metadata = []
        for job in jobs():
            _, cases = plan(job, role)
            metadata.extend(verify_manifest(role, job, case, frozen) for case in cases)
        assert len(list(destination.rglob('*.wav'))) == 42
        actual = parity(role) if role != 'reference' else None
        if actual is not None:
            assert actual['all42_within_1e_minus6'] if role == 'h2-x86_64' else actual['all42_bitwise_exact']
        check()
        verify_native()
    except Exception as error:
        dump_new(OUT / f'RENDER-{role}-FAILURE.json', {'exception': repr(error),
            'existing_audio_preserved_without_rerender': True, 'files': inventory(destination)})
        raise
    files = inventory(destination) | {run['log']: run['log_sha256'] for run in runs}
    receipt = {'role': role, 'outputs': 42, 'original_freeze_sha256': sha(OUT / 'FROZEN-BEFORE.json'),
        'native_lock_sha256': sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'), 'runs': runs,
        'metadata_checks': metadata, 'files': files,
        'previous_role_receipts_sha256': {r: sha(OUT / f'RENDER-{r}.json') for r in ROLES[:ROLES.index(role)]}}
    if actual is not None:
        receipt['native_parity'] = actual
    dump_new(OUT / f'RENDER-{role}.json', receipt)
    verify_role(role)
    print(role, 'receipt:', sha(OUT / f'RENDER-{role}.json'), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['preflight', 'check', 'native', 'render'])
    parser.add_argument('--role', choices=ROLES)
    args = parser.parse_args()
    if args.stage == 'preflight':
        assert args.role is None and not (OUT / 'renders').exists()
        records()
        print('42conditions/role verified; no DSP/native/plugin output or freeze.')
    elif args.stage == 'check':
        assert args.role is None
        check()
        records()
        print('Frozen dependencies/plans verified; no audio generated.')
    elif args.stage == 'native':
        assert args.role is None
        native()
    else:
        assert args.role is not None
        render(args.role)
