#!/usr/bin/env python3
"""Frozen, explicit native/actual stages. Importing performs no audio work.

Adapted from reviewed v8 high-color-silent-first/driver.py and unseen-unity-v028/
driver.py. Preserve every attempted output; never rerender or overwrite failures.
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
FROZEN_SHA = (hashlib.sha256((OUT / 'FROZEN-BEFORE.json').read_bytes()).hexdigest()
              if (OUT / 'FROZEN-BEFORE.json').exists() else None)
ROLES = ['fatstack', 'candidate-arm64', 'candidate-x86_64', 'reference']
NATIVE_ROLES = ['native208', 'native209']
NAMES = ['Output', 'Fatness', 'Color', 'Gain']
sys.dont_write_bytecode = True


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def dump_new(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def bits(value):
    return int(np.float32(value).view(np.uint32))


def raw_sha(audio):
    return hashlib.sha256(audio.tobytes()).hexdigest()


def inventory(folder):
    return {str(p): sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}


def verify_files(files):
    for path, digest in files.items():
        assert sha(path) == digest, ('Frozen dependency changed', path)


def check():
    assert FROZEN_SHA is not None, 'Prepare/freeze/review before any model or plugin outputs.'
    assert sha(OUT / 'FROZEN-BEFORE.json') == FROZEN_SHA
    frozen = read(OUT / 'FROZEN-BEFORE.json')
    verify_files(frozen['files'])
    assert frozen['native_predictor_sha256'] == 'b509783af4af610e743fcaec09a0bff2bc991b5742fcf1757f3063668de4e68d'
    assert frozen['baseline_binary_sha256'] == 'df6f508434886dcbaa11a92db2eac346a37654fafc90c882f152806a084d8c56'
    assert frozen['candidate_binary_sha256'] == 'c26ab51002dd778a214003dc5a8d845ebe8e715b4fab93e15d2c877992fa953c'
    assert frozen['native209_predictor_sha256'] == '965f0f399e36c6ad15b4e6feb9eb5eb7fc14920bee74bca0af7774bed2f9d1b7'
    for name in ['driver.py', 'analysis.py', 'prepare.py', 'freeze.py', 'JOBS.json', 'DECLARATION.json', 'CONTROL-WORDS.json']:
        assert str(OUT / name) in frozen['files']
    return frozen


def same_mapping(actual, expected):
    assert set(actual) == set(expected), (actual, expected)
    assert all(bits(actual[k]) == bits(expected[k]) for k in expected), (actual, expected)


def jobs():
    declaration = read(OUT / 'JOBS.json')
    assert declaration['expected_actual'] == {role: 16 for role in ROLES}
    assert declaration['expected_native'] == {'native208': 16, 'native209': 16}
    result = []
    for item in declaration['jobs']:
        job = dict(item)
        assert job['rate'] in [48000, 96000] and job['block'] == 128
        assert job['family'] in ['static', 'quiet-events', 'hot-events']
        assert job['name'] == f"{job['family']}-{job['rate']}"
        assert job['frames'] == job['rate'] * (10 if job['family'] == 'quiet-events' else 6)
        for field in ['input', 'fatstack_plan', 'reference_plan']:
            job[field] = Path(job[field])
            assert job[field].is_absolute() and job[field].is_relative_to(OUT)
        assert {p.name for p in job['input'].iterdir()} == {'probe.wav'}
        result.append(job)
    assert len(result) == 6
    assert {(j['rate'], j['family']) for j in result} == {
        (r, f) for r in [48000, 96000] for f in ['static', 'quiet-events', 'hot-events']}
    return result


def plan(job, role):
    assert role in ROLES + NATIVE_ROLES
    filename = job['reference_plan' if role == 'reference' else 'fatstack_plan']
    cases = read(filename)['cases']
    names = {'G0', 'G1', 'G2', 'G3', 'G4'} if job['family'] == 'static' else (
        {'offgrid'} if job['family'] == 'quiet-events' else {'F0', 'F71'})
    assert {case['name'] for case in cases} == names and len(cases) == len(names)
    for case in cases:
        if role == 'reference':
            assert set(case['parameters']) == {'0', '1', '2'}
            assert bits(case['parameters']['1']) == bits(0.)
        else:
            assert set(case['parameters']) == set(NAMES)
            assert bits(case['parameters']['Output']) == bits(.8)
            assert bits(case['parameters']['Color']) == bits(0.)
        expected_events = 0 if job['family'] == 'static' else (13 if job['family'] == 'quiet-events' else 5)
        events = case.get('events', [])
        assert len(events) == expected_events
        frames = [event['frame'] for event in events]
        assert frames == sorted(set(frames)) and all(0 < f < job['frames'] for f in frames)
        for event in events:
            assert set(event['parameters']) == {'2' if role == 'reference' else 'Gain'}
    return filename, cases


def records():
    result = []
    for job in jobs():
        _, own = plan(job, 'fatstack')
        _, reference = plan(job, 'reference')
        assert len(own) == len(reference)
        for case, ref in zip(own, reference):
            assert case['name'] == ref['name']
            for left, right in [('Fatness', '0'), ('Color', '1'), ('Gain', '2')]:
                assert bits(case['parameters'][left]) == bits(ref['parameters'][right])
            for event, ref_event in zip(case.get('events', []), ref.get('events', [])):
                assert event['frame'] == ref_event['frame']
                assert bits(event['parameters']['Gain']) == bits(ref_event['parameters']['2'])
            result.append({key: job[key] for key in ['name', 'family', 'rate', 'frames', 'block']} |
                          {'case': case['name'], 'key': f"{job['name']}/{case['name']}/probe.wav"})
    assert len(result) == 16
    return result


def path(role, record):
    return OUT / 'renders' / role / record['key']


def load(filename, record):
    rate, audio = wavfile.read(filename)
    assert rate == record['rate'] and audio.shape == (record['frames'], 2)
    assert audio.dtype == np.float32 and np.isfinite(audio).all(), filename
    return audio


def normalized_array(mapping, previous=None):
    values = np.array([.8, 0., 0., .5], np.float32) if previous is None else previous.copy()
    assert set(mapping) <= set(NAMES)
    for name, value in mapping.items():
        assert np.isfinite(value) and 0 <= value <= 1
        values[NAMES.index(name)] = np.float32(value)
    return np.ascontiguousarray(values)


def verify_manifest(role, job, case, frozen):
    folder = OUT / 'renders' / role / job['name'] / case['name']
    filename = folder / 'manifest.json'
    metadata = read(filename)
    expected_plugin = frozen['reference_bundle' if role == 'reference' else
                             'candidate_bundle' if role.startswith('candidate-') else 'baseline_bundle']
    assert Path(metadata['plugin']).resolve() == Path(expected_plugin).resolve()
    for field, value in frozen['expected_metadata'][role].items():
        assert metadata[field] == value
    assert metadata['host'] == 'JUCE 8.0.12'
    assert metadata['sample_rate'] == job['rate'] and metadata['buffer_size'] == 128
    assert metadata['warmup_cycles'] == 0 and metadata['latency_compensation'] is False
    same_mapping(metadata['normalized_parameters'], case['parameters'])
    events = case.get('events', [])
    assert len(metadata['automation_events']) == len(events)
    for actual, expected in zip(metadata['automation_events'], events):
        assert actual['frame'] == expected['frame']
        same_mapping(actual['parameters'], expected['parameters'])
    public = metadata['actual_parameters']
    assert len({item['index'] for item in public}) == len(public)
    matched = []
    for name, value in case['parameters'].items():
        matches = [item for item in public if item['id'] == name or item['name'] == name]
        assert len(matches) == 1, (name, matches)
        assert bits(matches[0]['normalized']) == bits(value), (name, matches[0], value)
        matched.append({'parameter': name, 'requested_and_public_normalized_bits': bits(value)})
    if role != 'reference':
        for item in public:
            if item['name'] in ['Bypass', 'Program']:
                assert bits(item['normalized']) == bits(0.)
    assert len(metadata['files']) == 1 and metadata['files'][0]['file'] == 'probe.wav'
    assert {p.name for p in folder.glob('*.wav')} == {'probe.wav'}
    assert not list(folder.glob('*.tmp*'))
    row = metadata['files'][0]
    assert row['frames'] == job['frames'] and row['latency_samples'] == 0
    assert Path(row['input']).resolve() == (job['input'] / 'probe.wav').resolve()
    audio = load(folder / 'probe.wav', job)
    assert bits(row['peak']) == bits(np.max(np.abs(audio)))
    rms = float(np.sqrt(np.mean(audio.astype(np.float64) ** 2)))
    assert np.isclose(row['rms'], rms, rtol=1e-10, atol=1e-18)
    return {'manifest': str(filename), 'sha256': sha(filename), 'public_parameters': matched,
            'initial_public_readback_words_exact': True,
            'automation_event_words_are_requested_not_exact_public_readback': True,
            'frames_rate_float32_stereo_finite_initial_parameters_requested_events_warmup_latency_verified': True}


def verify_native():
    frozen = check()
    receipt = read(OUT / 'NATIVE-PREDICTIONS-FROZEN.json')
    assert receipt['original_freeze_sha256'] == FROZEN_SHA
    assert receipt['native_predictor_sha256'] == frozen['native_predictor_sha256']
    assert receipt['native209_predictor_sha256'] == frozen['native209_predictor_sha256']
    assert receipt['actual_outputs_absent_at_publication'] is True
    verify_files(receipt['files'])
    expected = {(role, item['key']): item for role in NATIVE_ROLES for item in records()}
    assert len(receipt['records']) == 32 and {(r['role'], r['key']) for r in receipt['records']} == set(expected)
    for item in receipt['records']:
        record = expected[(item['role'], item['key'])]
        filename = path(item['role'], record)
        assert filename == OUT / item['file'] and sha(filename) == item['sha256']
        audio = load(filename, record)
        assert raw_sha(audio) == item['raw_audio_sha256'] and item['status'] == 0
    assert set(inventory(OUT / 'renders/native208')) | set(inventory(OUT / 'renders/native209')) == set(receipt['files'])
    return receipt


def native():
    frozen = check()
    assert not (OUT / 'renders').exists() and not (OUT / 'NATIVE-PREDICTIONS-FROZEN.json').exists()
    published = []
    for native_role in NATIVE_ROLES:
        native_model(native_role, frozen, published)
    check()
    assert len(published) == 32 and not any((OUT / 'renders' / r).exists() for r in ROLES)
    dump_new(OUT / 'NATIVE-PREDICTIONS-FROZEN.json', {
        'status': 'ALL32_NATIVE208_AND209_PREDICTIONS_FROZEN_BEFORE_ANY_ACTUAL',
        'original_freeze_sha256': FROZEN_SHA, 'native_predictor_sha256': frozen['native_predictor_sha256'],
        'native209_predictor_sha256': frozen['native209_predictor_sha256'],
        'actual_outputs_absent_at_publication': True, 'records': published,
        'files': inventory(OUT / 'renders/native208') | inventory(OUT / 'renders/native209')})
    verify_native()
    print('Native lock:', sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'), flush=True)


def native_model(native_role, frozen, published):
    # Model libraries load only within the explicit authorized audio stage.
    predictor = frozen['native_predictor' if native_role == 'native208' else 'native209_predictor']
    predictor_sha = frozen['native_predictor_sha256' if native_role == 'native208' else 'native209_predictor_sha256']
    library = ctypes.CDLL(predictor)
    api = library.render_schedule
    floats = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    integers = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
    api.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int, integers, floats, ctypes.c_int, ctypes.c_double]
    api.restype = ctypes.c_int
    for job in jobs():
        _, cases = plan(job, native_role)
        for case in cases:
            current = initial = normalized_array(case['parameters'])
            frames, values = [], []
            for event in case.get('events', []):
                current = normalized_array(event['parameters'], current)
                frames.append(event['frame'])
                values.append(current.copy())
            frame_values = np.ascontiguousarray(frames, dtype=np.int32)
            parameter_values = np.ascontiguousarray(np.asarray(values, np.float32).reshape((-1, 4)))
            audio = np.ascontiguousarray(load(job['input'] / 'probe.wav', job))
            output = np.full(audio.shape, np.nan, dtype=np.float32)
            status = api(len(audio), audio, output, initial, len(frames), frame_values,
                         parameter_values, 128, float(job['rate']))
            if status != 0 or not np.isfinite(output).all():
                dump_new(OUT / f'NATIVE-{native_role}-VALIDATION-FAILURE.json', {
                    'status': status, 'role': native_role, 'job': job['name'], 'case': case['name'],
                    'nonfinite_words': int(np.count_nonzero(~np.isfinite(output))),
                    'existing_outputs_preserved': inventory(OUT / 'renders')})
            assert status == 0 and np.isfinite(output).all()
            folder = OUT / 'renders' / native_role / job['name'] / case['name']
            folder.mkdir(parents=True)
            filename = folder / 'probe.wav'
            assert not filename.exists()
            wavfile.write(filename, job['rate'], output)
            assert load(filename, job).tobytes() == output.tobytes()
            item = {'role': native_role, 'key': f"{job['name']}/{case['name']}/probe.wav", 'file': str(filename.relative_to(OUT)),
                    'sha256': sha(filename), 'raw_audio_sha256': raw_sha(output), 'status': status}
            published.append(item)
            dump_new(folder / 'manifest.json', {'native_predictor': predictor,
                'native_predictor_sha256': predictor_sha,
                'sample_rate': job['rate'], 'buffer_size': 128, 'warmup_cycles': 0,
                'normalized_parameters': case['parameters'], 'automation_events': case.get('events', []),
                'no_alignment_scaling_or_trim': True, 'files': [item]})
        print(native_role, 'complete:', job['name'], flush=True)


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


def parity(role):
    model = 'native208' if role == 'fatstack' else 'native209'
    rows = [{'key': record['key'], 'metric': metric(load(path(role, record), record),
             load(path(model, record), record))} for record in records()]
    return {'recordings': 16, 'all16_bitwise_exact': all(r['metric']['audio_bytes_equal'] for r in rows),
            'all16_within_1e_minus6': all(r['metric']['passes_1e_minus6'] for r in rows),
            'actual_role': role, 'native_role': model,
            'channel_words': sum(r['metric']['samples'] for r in rows), 'records': rows}


def verify_role(role):
    assert role in ROLES
    frozen = check()
    verify_native()
    receipt = read(OUT / f'RENDER-{role}.json')
    assert receipt['role'] == role and receipt['outputs'] == 16
    assert receipt['original_freeze_sha256'] == FROZEN_SHA
    assert receipt['native_predictions_lock_sha256'] == sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json')
    assert len(receipt['runs']) == 6 and all(r['returncode'] == 0 for r in receipt['runs'])
    assert {r['job'] for r in receipt['runs']} == {j['name'] for j in jobs()}
    verify_files(receipt['files'])
    metadata = []
    for job in jobs():
        _, cases = plan(job, role)
        metadata.extend(verify_manifest(role, job, case, frozen) for case in cases)
    assert len(metadata) == 16 and sum(1 for p in (OUT / 'renders' / role).rglob('*.wav')) == 16
    if role != 'reference':
        actual = parity(role)
        assert actual == receipt['native_parity']
        assert actual['all16_within_1e_minus6'] if role == 'candidate-x86_64' else actual['all16_bitwise_exact']
    assert receipt['previous_role_receipts_sha256'] == {
        r: sha(OUT / f'RENDER-{r}.json') for r in ROLES[:ROLES.index(role)]}
    return receipt


def render(role):
    assert role in ROLES
    frozen = check()
    verify_native()
    for previous in ROLES[:ROLES.index(role)]:
        verify_role(previous)  # Native/actual parity and Intel tolerance before reference.
    if role != 'reference':
        assert not (OUT / 'renders/reference').exists()
    destination = OUT / 'renders' / role
    assert not destination.exists() and not (OUT / f'RENDER-{role}.json').exists()
    destination.mkdir(parents=True)
    plugin = frozen['reference_bundle' if role == 'reference' else
                    'candidate_bundle' if role.startswith('candidate-') else 'baseline_bundle']

    def one(job):
        filename, _ = plan(job, role)
        command = ['/usr/bin/arch', '-x86_64' if role == 'candidate-x86_64' else '-arm64', frozen['host'], '--plugin', plugin,
                   '--input', str(job['input']), '--output', str(destination / job['name']),
                   '--plan', str(filename), '--sample-rate', str(job['rate']), '--block-size', '128']
        log = OUT / f'{role}-{job["name"]}.log'
        with log.open('x') as stream:
            completed = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
        print(role, job['name'], 'returncode', completed.returncode, flush=True)
        return {'job': job['name'], 'command': command, 'returncode': completed.returncode,
                'log': str(log), 'log_sha256': sha(log)}

    with ThreadPoolExecutor(max_workers=2) as executor:
        runs = list(executor.map(one, jobs()))
    dump_new(OUT / f'RENDER-{role}-ATTEMPT.json', {'original_freeze_sha256': FROZEN_SHA,
        'native_predictions_lock_sha256': sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'), 'runs': runs})
    try:
        assert all(r['returncode'] == 0 for r in runs)
        metadata = []
        for job in jobs():
            _, cases = plan(job, role)
            metadata.extend(verify_manifest(role, job, case, frozen) for case in cases)
        assert sum(1 for p in destination.rglob('*.wav')) == 16
        actual_parity = parity(role) if role != 'reference' else None
        if actual_parity is not None:
            passed = actual_parity['all16_within_1e_minus6'] if role == 'candidate-x86_64' else actual_parity['all16_bitwise_exact']
            assert passed, actual_parity
        check()
        verify_native()
    except Exception as error:
        dump_new(OUT / f'RENDER-{role}-VALIDATION-FAILURE.json', {'exception': repr(error),
            'existing_audio_not_overwritten_or_rerendered': True,
            'original_freeze_sha256': FROZEN_SHA, 'files': inventory(destination)})
        raise
    files = inventory(destination)
    files.update({r['log']: r['log_sha256'] for r in runs})
    receipt = {'status': 'ALL16_ACTUAL_OUTPUTS_COMPLETE_AND_METADATA_VERIFIED',
        'role': role, 'outputs': 16, 'original_freeze_sha256': FROZEN_SHA,
        'native_predictions_lock_sha256': sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json'),
        'runs': runs, 'metadata_checks': metadata, 'files': files,
        'previous_role_receipts_sha256': {r: sha(OUT / f'RENDER-{r}.json') for r in ROLES[:ROLES.index(role)]}}
    if role != 'reference':
        receipt['native_parity'] = actual_parity
    dump_new(OUT / f'RENDER-{role}.json', receipt)
    verify_role(role)
    print(role, 'receipt:', sha(OUT / f'RENDER-{role}.json'), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['check', 'native', 'render'])
    parser.add_argument('--role', choices=ROLES)
    args = parser.parse_args()
    if args.stage == 'check':
        assert args.role is None
        check()
        records()
        print('Frozen hashes/plans verified; no model/plugin audio generated.')
    elif args.stage == 'native':
        assert args.role is None
        native()
    else:
        assert args.role is not None
        render(args.role)
