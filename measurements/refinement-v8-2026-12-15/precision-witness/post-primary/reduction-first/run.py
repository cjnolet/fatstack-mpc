#!/usr/bin/env python3
"""One separately frozen, post-primary reduction-before-makeup hypothesis."""
import ctypes
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
PRIMARY = OUT.parents[1]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    assert not (OUT / 'HYPOTHESIS-BEFORE.json').exists()
    render = json.loads((PRIMARY / 'RENDER-PROVENANCE.json').read_text())
    files = [Path(__file__), OUT / 'reduction_first.cpp', PRIMARY / 'run.py', PRIMARY / 'scalar_constraints.cpp',
             PRIMARY / 'FastApproxMath.h', PRIMARY / 'FROZEN-BEFORE.json', PRIMARY / 'RESULTS.json',
             PRIMARY / 'RENDER-PROVENANCE.json', PRIMARY / 'PUBLIC-MAKEUP-PREDICTIONS.json']
    file_hashes = {str(p): sha(p) for p in files}
    file_hashes.update({str(PRIMARY / name): digest for run in render['runs'] for name, digest in run['wav_sha256'].items()})
    dump(OUT / 'HYPOTHESIS-BEFORE.json', {
        'scope': 'ONE existing-data/post-primary hypothesis prompted by physically standard compressor-before-makeup order. Not independent validation.',
        'hypothesis': 'round32(round32(round32(round32(X*R)*D)*L)*C)',
        'baseline': 'round32(round32(round32(X*B)*L)*C), latent positivefloatX inferred fromF0.',
        'unchanged': ['Complete floatX baseline preimage, no local fit.', 'All admissible floatR words in[0,1].',
                      'Same common intersections and necessary publicgain lattice.', 'Same public makeup trajectory and all888primary points.',
                      'No constant/attack/threshold/scalar fitting; all failures retained.'],
        'files': file_hashes,
        'promotion': 'Prohibited from this selection alone; genuinely new validation required.'})
    command = ['clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-fno-fast-math', '-shared', '-dynamiclib',
               '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
               str(OUT / 'reduction_first.cpp'), '-o', str(OUT / 'reduction_first.dylib')]
    result = subprocess.run(command, text=True, capture_output=True)
    (OUT / 'compile.log').write_text(result.stdout + result.stderr)
    dump(OUT / 'BUILD.json', {'command': command, 'returncode': result.returncode})
    result.check_returncode()
    spec = importlib.util.spec_from_file_location('frozen_primary_precision', PRIMARY / 'run.py')
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    lib = ctypes.CDLL(str(OUT / 'reduction_first.dylib'))
    u32 = np.ctypeslib.ndpointer(dtype=np.uint32, flags='C_CONTIGUOUS')
    lib.single_reduction_first.argtypes = [ctypes.c_float, ctypes.c_float, ctypes.c_float, u32]
    def single(base, observed, D):
        output = np.zeros(131, np.uint32)
        lib.single_reduction_first(float(base), float(observed), float(D), output)
        return {'status': 'Complete' if output[0] == 0 else 'Unsupported capacity',
                'latent_X_word_count': int(output[1]),
                'ranges': [(int(output[3 + 2 * k]), int(output[4 + 2 * k])) for k in range(int(output[2]))]}
    B, L, C = map(np.float32, (1.1219635009765625, 1.011566162109375, .9885520935058594))
    tested = 0
    for numerator in (9, 11, 13):
        for offset in (-1, 0, 1):
            x = np.asarray(original.word(numerator * 2. ** -18) + offset, dtype=np.uint32).view(np.float32)
            for D in (B, np.float32(2), np.float32(10), np.float32(100)):
                for R in map(np.float32, (1, .5, .1735973358154297, .01)):
                    base = np.float32(np.float32(np.float32(x * B) * L) * C)
                    observed = np.float32(np.float32(np.float32(np.float32(x * R) * D) * L) * C)
                    constraints = single(base, observed, D)
                    assert constraints['status'] == 'Complete' and any(lo <= original.word(R) <= hi for lo, hi in constraints['ranges'])
                    tested += 1
    dump(OUT / 'SELF-CHECK.json', {'status': 'PASS', 'independent_python_order_cases': tested})
    primary_result = json.loads((PRIMARY / 'RESULTS.json').read_text())
    assert primary_result['common_reduction_interpretation_allowed_by_public_checks']
    audio = {}
    for run in render['runs']:
        for name, expected in run['wav_sha256'].items():
            path = PRIMARY / name
            assert sha(path) == expected
            audio[run['role'], path.parent.name, path.stem] = wavfile.read(path)[1]
    traces = json.loads((PRIMARY / 'PUBLIC-MAKEUP-PREDICTIONS.json').read_text())
    rows = []
    for role in ('reference', 'fatstack'):
        for case in original.CASES:
            for point in traces[case['name']]:
                frame, D = point['frame'], np.float32(point['makeup_gain'])
                witness = [single(abs(audio[role, 'F0', probe][frame, 0]), abs(audio[role, case['name'], probe][frame, 0]), D)
                           for probe in original.PROBES]
                common = [(0, original.word(1.))]
                for item in witness:
                    common = original.intersect(common, item['ranges'])
                cohort = 'F0_calibration' if case['name'] == 'F0' else ('predicted_makeup_settled' if point['db_state'] == 40. else 'makeup_transient')
                rows.append({'role': role, 'case': case['name'], 'frame': frame, 'cohort': cohort,
                             'makeup_gain_word': point['makeup_gain_word'], 'witness_constraints': witness,
                             'common_ranges': common, **original.range_summary(common)})
    summaries = []
    for role in ('reference', 'fatstack'):
        for cohort in ('F0_calibration', 'makeup_transient', 'predicted_makeup_settled'):
            selected = [r for r in rows if r['role'] == role and r['cohort'] == cohort]
            summaries.append({'role': role, 'cohort': cohort, 'points': len(selected),
                              'no_common_float': sum(r['float_word_count'] == 0 for r in selected),
                              'one_common_float': sum(r['float_word_count'] == 1 for r in selected),
                              'multiple_common_floats': sum(r['float_word_count'] > 1 for r in selected),
                              'no_public_lattice_word': sum(r['necessary_public_lattice_word_count'] == 0 for r in selected),
                              'one_public_lattice_word': sum(r['necessary_public_lattice_word_count'] == 1 for r in selected),
                              'multiple_public_lattice_words': sum(r['necessary_public_lattice_word_count'] > 1 for r in selected),
                              'F0_R1_failures': sum(not r['common_contains_R1'] for r in selected) if cohort == 'F0_calibration' else None,
                              'latent_baseline_incompatibilities': sum(any(w['latent_X_word_count'] == 0 for w in r['witness_constraints']) for r in selected),
                              'unsupported_points': sum(any(w['status'] != 'Complete' for w in r['witness_constraints']) for r in selected)})
    lock = json.loads((OUT / 'HYPOTHESIS-BEFORE.json').read_text())
    assert all(sha(name) == expected for name, expected in lock['files'].items())
    dump(OUT / 'CONSTRAINTS.json', {'rows': rows, 'no_gain_selected_or_rendered': True})
    dump(OUT / 'RESULTS.json', {'hypothesis_before_sha256': sha(OUT / 'HYPOTHESIS-BEFORE.json'),
                               'summaries': summaries, 'constraint_sha256': sha(OUT / 'CONSTRAINTS.json'),
                               'binary_sha256': sha(OUT / 'reduction_first.dylib'), 'all_frozen_files_unchanged': True,
                               'scope': lock['scope'], 'promotion': lock['promotion'], 'no_fit_no_new_audio': True})
    print(json.dumps(summaries, indent=2))


if __name__ == '__main__':
    main()
