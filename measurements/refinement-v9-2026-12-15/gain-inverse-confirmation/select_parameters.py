#!/usr/bin/env python3
"""Deterministic parameter-only observability selection before any audio."""
import ctypes
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np

OUT = Path(__file__).resolve().parent
STAGE = OUT / 'selection'
ROOT = OUT.parents[2]
SEED = 0xC041F113
NODES = ['requested_normalized', 'direct_FMA72_plain', 'H1_inverse_normalized',
         'H1_roundtrip_plain', 'direct_fast_decibels', 'H1_fast_decibels',
         'centered_float_plain', 'unfused_float_plain']


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dump(p, data):
    with p.open('x') as stream:
        stream.write(json.dumps(data, indent=2, allow_nan=False) + '\n')


def word(value):
    return float(np.asarray(value, dtype=np.uint32).view(np.float32))


def main():
    assert not (OUT / 'PARAMETER-SELECTION.json').exists() and not (OUT / 'renders').exists()
    public = OUT.parent / 'gain-parameter-candidate/project/plugins/Fatstack/src/FastApproxMath.h'
    assert sha(public) == '045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4'
    shutil.copyfile(public, STAGE / 'FastApproxMath.h')
    rng = np.random.Generator(np.random.PCG64(SEED))
    candidates = rng.integers(0x3e800001, 0x3f800000, size=4096, dtype=np.uint32)
    command = ['/usr/bin/clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-fno-fast-math',
               '-fvisibility=hidden', '-shared', '-dynamiclib', '-arch', 'arm64',
               '-isysroot', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk',
               '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
               str(STAGE / 'select.cpp'), '-o', str(STAGE / 'parameter_nodes.dylib')]
    dump(STAGE / 'RULES-BEFORE.json', {
        'status': 'PARAMETER_ONLY_SELECTION_RULES_BEFORE_NODE_EVALUATION',
        'seed_hex': hex(SEED), 'generator': 'numpy.PCG64', 'candidate_count_bound': 4096,
        'normalized_word_interval': ['0x3e800001', '0x3f7fffff'],
        'candidate_word_sha256': hashlib.sha256(candidates.tobytes()).hexdigest(),
        'rule': 'FirstorderedcandidatewithdirectFMA72plaindifferentfromH1roundtripplainANDdifferentpublicfastdecibelsoutputword. Noaudio/sourcecandidateoptimization.',
        'below_quarter_probe_bits': '0x3de89c29',
        'source_sha256': sha(STAGE / 'select.cpp'), 'public_math_header_sha256': sha(public),
        'compile_command': command, 'no_audio_processor_or_reference_binding': True})
    completed = subprocess.run(command, capture_output=True, text=True)
    dump(STAGE / 'BUILD.json', {'command': command, 'returncode': completed.returncode,
        'stdout': completed.stdout, 'stderr': completed.stderr,
        'source_sha256': sha(STAGE / 'select.cpp'), 'header_sha256': sha(STAGE / 'FastApproxMath.h')})
    assert completed.returncode == 0
    library = ctypes.CDLL(str(STAGE / 'parameter_nodes.dylib'))
    api = library.parameter_nodes
    words_type = ctypes.c_uint32 * 8
    api.argtypes = [ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32)]
    api.restype = None

    def nodes(bits):
        output = words_type()
        api(int(bits), output)
        values = {name: {'bits': int(value), 'hex': hex(value), 'float32': word(value)}
                  for name, value in zip(NODES, output)}
        observable = output[1] != output[3] and output[4] != output[5]
        return {'nodes': values, 'observability_rule_passes': bool(observable)}

    tested, selected = [], None
    for index, candidate in enumerate(candidates):
        row = nodes(candidate) | {'ordered_candidate_index': index}
        tested.append(row)
        if row['observability_rule_passes']:
            selected = row
            break
    assert selected is not None
    lower = nodes(0x3de89c29)
    assert lower['nodes']['direct_FMA72_plain']['bits'] != lower['nodes']['centered_float_plain']['bits']
    dump(OUT / 'PARAMETER-SELECTION.json', {
        'status': 'TWO_PUBLIC_PARAMETER_WORD_DISCRIMINATORS_SELECTED_BEFORE_INPUTS_OR_AUDIO',
        'rules_sha256': sha(STAGE / 'RULES-BEFORE.json'),
        'selection_driver_sha256': sha(Path(__file__)),
        'compiled_math_nodes_sha256': sha(STAGE / 'parameter_nodes.dylib'),
        'source_sha256': sha(STAGE / 'select.cpp'),
        'public_math_header_sha256': sha(STAGE / 'FastApproxMath.h'),
        'all_ordered_candidate_words': [int(v) for v in candidates],
        'evaluated_candidates_in_order_including_failures': tested,
        'selected_observable_upper_probe': selected, 'fixed_lower_probe': lower,
        'no_audio_or_reference_plugin_invoked': True,
        'source_candidate_independent_and_preselected': True})
    print('Selected observable probe:', selected['nodes']['requested_normalized'])
    print('Public direct/H1 Gain words:', selected['nodes']['direct_fast_decibels'], selected['nodes']['H1_fast_decibels'])
    print('Selection receipt:', sha(OUT / 'PARAMETER-SELECTION.json'))


if __name__ == '__main__':
    main()
