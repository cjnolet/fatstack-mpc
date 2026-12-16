#!/usr/bin/env python3
"""Reused actual H2 automation regression; no new reference/input/condition."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess

import numpy as np

OUT = Path(__file__).resolve().parent
KNOWN = OUT.parent / 'gain-inverse-known64'
SPEC = importlib.util.spec_from_file_location('immutable_known64_gain', KNOWN / 'driver.py')
known = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(known)
old = known.old
ROLES = ['h2-arm64', 'h2-x86_64']


def sha(filename):
    return hashlib.sha256(Path(filename).read_bytes()).hexdigest()


def dump(filename, value):
    def scalar(v):
        if isinstance(v, np.generic):
            return v.item()
        raise TypeError(type(v).__name__)
    encoded = json.dumps(value, indent=2, allow_nan=False, default=scalar) + '\n'
    with Path(filename).open('x') as stream:
        stream.write(encoded)


def inventory(folder):
    return {str(p): sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}


def jobs():
    result = [j for j in old.jobs() if j['family'] in ['quiet-events', 'hot-events']]
    assert len(result) == 4
    return result


def records():
    result = [r for r in old.records() if r['family'] in ['quiet-events', 'hot-events']]
    assert len(result) == 6 and sum(r['family'] == 'quiet-events' for r in result) == 2
    return result


def check():
    lock = old.read(OUT / 'FROZEN-BEFORE.json')
    old.verify_files(lock['files'])
    known.check()
    known.verify_outputs()
    assert lock['candidate_executable_sha256'] == '60dca9648164b7601dc1b03803ab8b590214eafc6c70cbbbcbbd2c8afd071eaa'
    assert len(records()) == 6
    return lock


def manifest(role, job, case, lock):
    folder = OUT / 'renders' / role / job['name'] / case['name']
    filename = folder / 'manifest.json'
    metadata = old.read(filename)
    assert Path(metadata['plugin']).resolve() == Path(lock['candidate_bundle']).resolve()
    assert metadata['plugin_name'] == 'Fatstack' and metadata['plugin_version'] == '0.2.9'
    assert metadata['host'] == 'JUCE 8.0.12'
    assert metadata['sample_rate'] == job['rate'] and metadata['buffer_size'] == 128
    assert metadata['warmup_cycles'] == 0 and metadata['latency_compensation'] is False
    old.same_mapping(metadata['normalized_parameters'], case['parameters'])
    requested = case['events']
    assert len(metadata['automation_events']) == len(requested)
    for actual, expected in zip(metadata['automation_events'], requested):
        assert actual['frame'] == expected['frame']
        old.same_mapping(actual['parameters'], expected['parameters'])
    public = metadata['actual_parameters']
    assert len({p['index'] for p in public}) == len(public)
    for name, value in case['parameters'].items():
        matches = [p for p in public if p['id'] == name or p['name'] == name]
        assert len(matches) == 1 and old.bits(matches[0]['normalized']) == old.bits(value), (name, matches, value)
    assert all(old.bits(p['normalized']) == old.bits(0.) for p in public if p['name'] in ['Bypass', 'Program'])
    assert len(metadata['files']) == 1 and metadata['files'][0]['file'] == 'probe.wav'
    assert {p.name for p in folder.glob('*.wav')} == {'probe.wav'} and not list(folder.glob('*.tmp*'))
    row = metadata['files'][0]
    assert row['frames'] == job['frames'] and row['latency_samples'] == 0
    assert Path(row['input']).resolve() == (job['input'] / 'probe.wav').resolve()
    audio = old.load(folder / 'probe.wav', job)
    assert old.bits(row['peak']) == old.bits(np.max(np.abs(audio)))
    assert np.isclose(row['rms'], np.sqrt(np.mean(audio.astype(np.float64) ** 2)), rtol=1e-10, atol=1e-18)
    return {'manifest': str(filename), 'sha256': sha(filename),
        'initial_public_host_cache_normalized_words_exact': True,
        'automation_metadata_is_requested_float32_words_not_exact_event_readback': True,
        'frozen_host_event_readback_tolerance': 1e-5}


def comparisons(role):
    rows = []
    for record in records():
        actual = old.load(OUT / 'renders' / role / record['key'], record)
        native = old.load(KNOWN / 'renders/native-h2' / record['key'], record)
        reference = old.load(old.path('reference', record), record)
        h1 = old.load(old.path('candidate-arm64', record), record)
        rows.append(record | {'actual_vs_known_H2_native': old.metric(actual, native),
            'actual_vs_old_reference': old.metric(actual, reference),
            'actual_vs_H1_actual': old.metric(actual, h1), 'raw_audio_sha256': old.raw_sha(actual)})
    quiet = [r for r in rows if r['family'] == 'quiet-events']
    hot = [r for r in rows if r['family'] == 'hot-events']
    gates = {'all6_actual_byte_equal_known_H2_native': all(r['actual_vs_known_H2_native']['audio_bytes_equal'] for r in rows),
        'quiet2_byte_equal_old_reference': all(r['actual_vs_old_reference']['audio_bytes_equal'] for r in quiet),
        'hot4_byte_equal_H1_actual': all(r['actual_vs_H1_actual']['audio_bytes_equal'] for r in hot)}
    return {'gates': gates, 'all_gates_pass': all(gates.values()),
        'channel_words': sum(r['actual_vs_known_H2_native']['samples'] for r in rows),
        'records': rows}


def verify_role(role):
    lock = check()
    receipt = old.read(OUT / f'RENDER-{role}.json')
    assert receipt['role'] == role and receipt['outputs'] == 6
    assert receipt['freeze_sha256'] == sha(OUT / 'FROZEN-BEFORE.json')
    assert len(receipt['runs']) == 4 and all(r['returncode'] == 0 for r in receipt['runs'])
    assert {r['job'] for r in receipt['runs']} == {j['name'] for j in jobs()}
    old.verify_files(receipt['files'])
    for job in jobs():
        for case in old.read(job['fatstack_plan'])['cases']:
            manifest(role, job, case, lock)
    assert len(list((OUT / 'renders' / role).rglob('*.wav'))) == 6
    actual = comparisons(role)
    assert actual == receipt['comparisons'] and actual['all_gates_pass']
    return receipt


def render(role):
    lock = check()
    if role == 'h2-x86_64':
        verify_role('h2-arm64')
    destination = OUT / 'renders' / role
    assert not destination.exists() and not (OUT / f'RENDER-{role}.json').exists()
    destination.mkdir(parents=True)

    def one(job):
        command = ['/usr/bin/arch', '-x86_64' if role == 'h2-x86_64' else '-arm64', lock['host'],
            '--plugin', lock['candidate_bundle'], '--input', str(job['input']),
            '--output', str(destination / job['name']), '--plan', str(job['fatstack_plan']),
            '--sample-rate', str(job['rate']), '--block-size', '128']
        log = OUT / f'{role}-{job["name"]}.log'
        with log.open('x') as stream:
            completed = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
        print(role, job['name'], 'returncode', completed.returncode, flush=True)
        return {'job': job['name'], 'command': command, 'returncode': completed.returncode,
            'log': str(log), 'log_sha256': sha(log)}

    with ThreadPoolExecutor(max_workers=2) as executor:
        runs = list(executor.map(one, jobs()))
    dump(OUT / f'RENDER-{role}-ATTEMPT.json', {'freeze_sha256': sha(OUT / 'FROZEN-BEFORE.json'), 'runs': runs})
    try:
        assert all(r['returncode'] == 0 for r in runs)
        metadata = []
        for job in jobs():
            metadata.extend(manifest(role, job, case, lock) for case in old.read(job['fatstack_plan'])['cases'])
        assert len(list(destination.rglob('*.wav'))) == 6
        compared = comparisons(role)
        assert compared['all_gates_pass'], compared
        check()
    except Exception as error:
        dump(OUT / f'RENDER-{role}-FAILURE.json', {'exception': repr(error),
            'existing_outputs_preserved_no_rerender': True, 'files': inventory(destination)})
        raise
    dump(OUT / f'RENDER-{role}.json', {'role': role, 'outputs': 6, 'freeze_sha256': sha(OUT / 'FROZEN-BEFORE.json'),
        'runs': runs, 'metadata': metadata, 'comparisons': compared,
        'files': inventory(destination) | {r['log']: r['log_sha256'] for r in runs}})
    verify_role(role)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['check', 'render'])
    parser.add_argument('--role', choices=ROLES)
    args = parser.parse_args()
    if args.stage == 'render':
        assert args.role is not None
        render(args.role)
    else:
        assert args.role is None
        check()
        print('Reusedautomation pins verified; no audio rendered.')
