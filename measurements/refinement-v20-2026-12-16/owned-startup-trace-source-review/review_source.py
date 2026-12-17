#!/usr/bin/env python3
"""Independent stdlib source/metadata audit; never import producer or read PCM."""
import ast
import hashlib
import json
from pathlib import Path
import re
import struct

OUT = Path(__file__).resolve().parent
PACKET = OUT.parent / 'owned-startup-trace'
EXPECTED_PREPARATION = '0e6601a9d81608cd7977c9c1c8ef5def277936a6215c6db281bb06cb67a5c4fc'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def reverse_patch(new_text, patch_text):
    """Independently apply the old/new line records of a unified diff in reverse."""
    source = new_text.splitlines(keepends=True)
    patch = patch_text.splitlines(keepends=True)
    output, consumed, i = [], 0, 0
    while i < len(patch):
        match = re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', patch[i])
        if not match:
            i += 1
            continue
        begin = int(match[3]) - 1
        output.extend(source[consumed:begin])
        old, new = [], []
        i += 1
        while i < len(patch) and not patch[i].startswith('@@ '):
            line = patch[i]
            assert line[0] in ' +-'
            if line[0] in ' -': old.append(line[1:])
            if line[0] in ' +': new.append(line[1:])
            i += 1
        assert source[begin:begin + len(new)] == new
        assert len(old) == int(match[2] or 1)
        assert len(new) == int(match[4] or 1)
        output.extend(old)
        consumed = begin + len(new)
    output.extend(source[consumed:])
    return ''.join(output)


def words(values):
    return [struct.pack('<f', v).hex() for v in values]


def main():
    assert sha(PACKET / 'SOURCE-PREPARATION.json') == EXPECTED_PREPARATION
    preparation = read(PACKET / 'SOURCE-PREPARATION.json')
    pins = preparation['files']
    for name, digest in pins.items():
        path = Path(name)
        assert path.is_relative_to(PACKET) and (path.suffix in ('.cpp', '.h', '.py', '.md', '.json', '.patch', '.txt') or path.name == 'LICENSE')
        assert sha(path) == digest
    baseline = (PACKET / 'canonical209/model.cpp').read_text()
    model = (PACKET / 'instrumented/model.cpp').read_text()
    base_bridge = (PACKET / 'canonical209/bridge.cpp').read_text()
    bridge = (PACKET / 'instrumented/bridge.cpp').read_text()
    assert sha(PACKET / 'canonical209/model.cpp') == '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
    assert sha(PACKET / 'canonical209/bridge.cpp') == 'cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9'
    assert reverse_patch(model, (PACKET / 'INSTRUMENTATION-DIFF.patch').read_text()) == baseline
    assert reverse_patch(bridge, (PACKET / 'BRIDGE-DIFF.patch').read_text()) == base_bridge
    assert bridge.startswith(base_bridge)
    extra = bridge[len(base_bridge):].lstrip('\n')
    extra = extra.replace('render_schedule_trace(', 'render_schedule(', 1)
    extra = extra.replace('int block, double rate, double* trace, int traceRows, int traceColumns)', 'int block, double rate)', 1)
    extra = '\n'.join(line for line in extra.splitlines()
                      if not line.startswith('    if (!trace ') and line != '    dsp.setOwnedTrace(trace);') + '\n'
    original_function = base_bridge[base_bridge.index('extern "C"'):]
    assert extra == original_function
    for name in ['common.py', 'worker.py', 'run.py', 'export_trace.py', 'build_once.py']:
        ast.parse((PACKET / name).read_text(), filename=str(PACKET / name))

    references = read(PACKET / 'REFERENCES.json')
    for name, digest in references['source_plan_files'].items():
        assert Path(name).suffix == '.json' and sha(name) == digest
    plan = read(PACKET / 'TRACE-PLAN.json')
    assert (plan['rate'], plan['frames'], plan['prefix'], plan['block'], plan['warmup_cycles'], plan['trace_window']) == (44100, 639674, 353024, 128, 0, [353024, 357434])
    assert plan['modes'] == ['off', 'on'] and plan['repeats'] == ['A', 'B']
    expected_masks = {'original': (), 'color_held_0': (2,), 'gain_held_0dB': (3,), 'fatness_held_0': (1,),
                      'fatness_color_held': (1, 2), 'fatness_gain_held': (1, 3),
                      'color_gain_held': (2, 3), 'all_controls_held': (1, 2, 3)}
    assert [case['name'] for case in plan['cases']] == list(expected_masks)
    original = plan['cases'][0]
    cuts = [353025, 353055, 353087, 353088, 353089, 369341, 393155, 429317, 477827, 545741, 582785]
    cases = []
    for case in plan['cases']:
        assert case['event_frames'] == cuts
        old = next(row for row in read(case['source_plan'])['cases'] if row['name'] == case['name'])
        assert case['initial'] == old['initial'] and case['event_values'] == old['event_values'] and case['event_frames'] == old['event_frames']
        assert sha(case['source_plan']) == case['source_plan_sha256']
        for actual, origin in zip([case['initial']] + case['event_values'], [original['initial']] + original['event_values']):
            expected = list(origin)
            for index in expected_masks[case['name']]: expected[index] = .5 if index == 3 else 0.
            assert words(actual) == words(expected)
        receipt = read(case['native_receipt'])
        assert sha(case['native_receipt']) == case['native_receipt_sha256'] and receipt['all_pass'] is True
        for repeat in ['A', 'B']:
            cache = case['cache_by_repeat'][repeat]
            assert receipt['output_inventory'][cache['path']] == cache['sha256']
            assert Path(cache['path']).parts[-3:] == (repeat, case['name'], 'probe.wav')
        cases.append({'name': case['name'], 'held_indices': list(expected_masks[case['name']]), 'all11_cuts_exact': True,
                      'original_float32_request_words_and_A_B_cache_metadata_exact': True})
    columns = read(PACKET / 'TRACE-COLUMNS.json')
    assert (columns['rows'], columns['columns'], columns['begin_frame_inclusive'], columns['end_frame_exclusive']) == (4410, 76, 353024, 357434)
    assert [row['index'] for row in columns['columns_fixed_order']] == list(range(76))
    assert len({row['name'] for row in columns['columns_fixed_order']}) == 76
    header = (PACKET / 'source209/OwnedStartupTrace.h').read_text()
    assert 'beginFrame=353024, endFrame=357434' in header and 'columns=76' in header
    commands = read(PACKET / 'BUILD-COMMANDS.json')['commands']
    for key, command in commands.items():
        assert key in ('canonical209', 'instrumented')
        assert command[0] == '/Library/Developer/CommandLineTools/usr/bin/clang++'
        assert all(flag in command for flag in ['-std=c++17', '-O3', '-fno-fast-math', '-ffp-contract=off', '-fno-associative-math', '-nostdinc++', '-isysroot'])
        assert not any(flag in command for flag in ['-ffast-math', '-Ofast'])
        assert command[-3:] == [str(PACKET / key / 'bridge.cpp'), '-o', str(PACKET / key / 'render.dylib')]
    result = {
        'status': 'INDEPENDENT_SOURCE_METADATA_CHECKS_PASS_RUNTIME_GATES_UNEXECUTED',
        'reviewed_source_preparation_sha256': EXPECTED_PREPARATION,
        'independent_patch_inverse_recovers_entire_canonical209_and_bridge': True,
        'accepted_bridge_exact_prefix_and_new_schedule_body_inverse_exact': True,
        'all_source_preparation_file_hashes_verified': True,
        'python_AST_parse_without_producer_imports': True,
        'cases': cases, 'fixed_76_column_bijection_and_4410_row_header_metadata': True,
        'strict_build_command_source_review_only': True,
        'input_cache_PCM_or_reference_binary_opened_hashed_decoded': False,
        'producer_import_compiler_DSP_prediction_audio_or_Git_run': False,
        'source_freeze_build_render_export_authorized_or_run': False,
        'runtime_parity_sentinels_buffer_gates': 'required by reviewed code; no runtime pass claimed',
        'source_files': pins,
    }
    with (OUT / 'SOURCE-REVIEW.json').open('x') as stream:
        stream.write(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print('Independent source/metadata checks pass; no producer/model/audio execution.')


if __name__ == '__main__':
    main()
