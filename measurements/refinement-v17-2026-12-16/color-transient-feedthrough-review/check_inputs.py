#!/usr/bin/env python3
"""Independent V17 source/input-byte checks. Never open a rendered output."""
import ast
import hashlib
import json
from pathlib import Path
import struct
import sys
sys.dont_write_bytecode = True

OUT = Path(__file__).resolve().parent
EXPERIMENT = OUT.parent / 'color-transient-feedthrough'
AGES = (-1,) + tuple(range(128)) + (
    128, 129, 255, 256, 257, 511, 512, 1023, 1024, 2047, 2048,
    4095, 4096, 8191, 8192, 16383, 16384, 32767)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(name):
    return json.loads((EXPERIMENT / name).read_text())


def input_words(path):
    path = Path(path)
    assert path.parent.name == 'inputs' or path.name == 'zero.wav'
    payload = path.read_bytes()
    assert payload[:4] == b'RIFF' and payload[8:12] == b'WAVE'
    assert struct.unpack_from('<I', payload, 4)[0] + 8 == len(payload)
    position, data, fmt = 12, None, None
    while position < len(payload):
        kind, size = struct.unpack_from('<4sI', payload, position)
        begin, end = position + 8, position + 8 + size
        assert end <= len(payload)
        if kind == b'fmt ':
            assert fmt is None
            fmt = struct.unpack_from('<HHIIHH', payload, begin)
        elif kind == b'data':
            assert data is None
            data = payload[begin:end]
        position = end + (size & 1)
    assert position == len(payload) and fmt == (3, 2, 96000, 768000, 8, 32)
    assert data is not None and len(data) % 8 == 0
    assert sys.byteorder == 'little'
    return payload, data, memoryview(data).cast('I')


def main():
    destination = OUT / 'INPUT-SOURCE-CHECKS.json'
    assert not destination.exists()
    assert not (EXPERIMENT / 'renders').exists(), 'Input review must precede rendering'
    ast.parse((EXPERIMENT / 'prepare.py').read_text())
    manifest = read('INPUT-MANIFEST.json')
    inputs = manifest['inputs']
    assert len(inputs) == 148 and len(AGES) == 147
    zero_payload, zero_data, zero = input_words(inputs[0]['path'])
    assert Path(inputs[0]['path']).name == 'zero.wav'
    assert len(zero) == 276900 * 2 and zero[::2].tobytes() == bytes(276900 * 4)
    common_right = zero[1::2].tobytes()
    assert sha(common_right) == manifest['common_right_raw_sha256']
    old_payload, old_data, old = input_words(manifest['old_zero_input'])
    assert sha(old_payload) == manifest['old_zero_input_sha256']
    assert len(old) == 256421 * 2
    assert zero[:len(old)].tobytes() == old.tobytes()
    verified = {}
    for index, item in enumerate(inputs):
        path = Path(item['path'])
        assert path.parent.resolve() == (EXPERIMENT / 'inputs').resolve()
        payload, data, words = input_words(path)
        assert sha(payload) == item['sha256'] and sha(data) == item['raw_audio_sha256']
        assert len(words) == 276900 * 2
        assert item['frames'] == 276900 and item['rate'] == 96000
        assert item['channels'] == 2 and item['dtype'] == 'float32'
        assert words[1::2].tobytes() == common_right
        expected = bytearray(276900 * 4)
        if index == 0:
            assert item['age'] is item['pulse_frame'] is None
            assert path.name == 'zero.wav'
        else:
            age = AGES[index - 1]
            frame = 240000 + age
            struct.pack_into('<I', expected, frame * 4, 0x37000000)
            assert item['age'] == age and item['pulse_frame'] == frame
            assert item['response_end_exclusive'] == frame + 4096
            assert item['fixed_extra_tail_end_exclusive'] == frame + 4096 + 37
            assert path.name == ('age-minus1.wav' if age == -1 else f'age-{age:05d}.wav')
        assert words[::2].tobytes() == expected
        verified[str(path)] = item['sha256']

    jobs = read('JOBS.json')['jobs']
    records = read('RECORDS.json')['records']
    assert len(jobs) == 6 and len(records) == 1776
    assert {(j['block'], j['repeat']) for j in jobs} == {
        (block, repeat) for block in (64, 127, 128) for repeat in ('repeat-a', 'repeat-b')}
    assert len({r['key'] for r in records}) == 1776
    probes = [Path(item['path']).name for item in inputs]
    rows = {(r['job'], r['scalar'], r['probe']): r for r in records}
    for job in jobs:
        assert job['rate'] == 96000 and job['frames'] == 276900
        assert job['probes'] == probes
        assert Path(job['input']).resolve() == (EXPERIMENT / 'inputs').resolve()
        for scalar, shift in (('quarter', 19), ('eighth', 20)):
            for item, probe in zip(inputs, probes):
                row = rows[job['name'], scalar, probe]
                assert row['input'] == item['path']
                assert row['pulse_frame'] == item['pulse_frame'] and row['age'] == item['age']
                assert row['block'] == job['block'] and row['repeat'] == job['repeat']
                assert row['frames'] == 276900 and row['rate'] == 96000
                assert row['proxy_power2_shift'] == shift
                for role, path in row['outputs'].items():
                    assert Path(path) == EXPERIMENT / 'renders' / role / row['key']

    artifact = read('ARTIFACT-LOCK.json')
    for path, expected in artifact['pins'].items():
        assert sha(Path(path).read_bytes()) == expected, path
    result = {
        'status': 'PASS_V17_SOURCE_INPUT_BYTES_ONLY_BEFORE_OUTPUTS',
        'review_script_sha256': sha(Path(__file__).read_bytes()),
        'source_and_plan_hashes': {name: sha((EXPERIMENT / name).read_bytes()) for name in (
            'prepare.py', 'INPUT-MANIFEST.json', 'JOBS.json', 'RECORDS.json',
            'own-plan.json', 'reference-plan.json', 'CALL-TIMELINE.json', 'ARTIFACT-LOCK.json')},
        'input_files_verified': verified,
        'all148_exact_input_word_design_and_common_RIGHT': True,
        'all147_interventions_exact_single_positive_2_power_minus17': True,
        'zero_full_stereo_first256421_words_equal_inherited_V12_zero': True,
        'all1776_record_mappings_verified': True,
        'artifact_pin_count_verified': len(artifact['pins']),
        'only_input_bytes_decoded_no_DSP_math_model_plugin_native_or_output_execution': True,
        'no_production_Git_UI_device_or_storage_helper_action': True,
        'not_final_executor_method_pass_and_not_execution_authorization': True,
    }
    with destination.open('x') as stream:
        stream.write(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'receipt': str(destination), 'sha256': sha(destination.read_bytes()),
                      'input_files': 148, 'records': 1776}))


if __name__ == '__main__':
    main()
