#!/usr/bin/env python3
"""One-sample scalar arithmetic projection; no audio correction or render."""
from pathlib import Path
import hashlib
import json
import numpy as np

OUT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def word(value):
    return f'0x{int(np.float32(value).view(np.uint32)):08x}'


def main():
    assert not (OUT / 'PROJECTION-BEFORE.json').exists()
    dump(OUT / 'PROJECTION-BEFORE.json', {
        'scope': 'One already observed frame/channel; no prediction array, state evolution, corrected output, reference render, source change or fit.',
        'frame': 155194, 'channel': 0,
        'formula': 'Same measured scalar round32(round32(round32(round32(X*R)*D)*L)*C), with trace reduction/makeup held fixed and linear limiter law verified.',
        'operands': 'Evaluate once from traced actual compressor input and once from traced HP2 float as a conditional arithmetic diagnostic. No detector state is recomputed.',
        'files': {str(p): sha(p) for p in [Path(__file__), OUT / 'RESULTS.json', OUT / 'DECLARATION.json', OUT / 'FROZEN-BEFORE.json']}})
    trace = json.loads((OUT / 'RESULTS.json').read_text())
    assert trace['whole_output_bytes_equal']
    row = next(r for r in trace['rows'] if r['frame'] == 155194 and r['channel'] == 0)
    v = row['values']
    assert v['reduction'] == v['Input_gain'] == v['Output_gain'] == 1.
    assert abs(v['limiter_argument_double']) < v['knee'] * .9885520935058594
    results = []
    for name in ['compressor_input_float', 'HP2_output']:
        x = np.float32(v[name])
        reduced = np.float32(x * np.float32(v['reduction']))
        made = np.float32(reduced * np.float32(v['raw_makeup']))
        driven = np.float32(made * np.float32(1.011566162109375))
        final = np.float32(float(driven) * .9885520935058594)
        results.append({'input': name, 'words': dict(zip(['X', 'reduced', 'made', 'driven', 'final'], map(word, [x, reduced, made, driven, final]))),
            'final_value': float(final), 'equals_actual': word(final) == row['actual_word'], 'equals_reference': word(final) == row['reference_word']})
    assert results[0]['equals_actual']
    lock = json.loads((OUT / 'PROJECTION-BEFORE.json').read_text())
    assert all(sha(path) == digest for path, digest in lock['files'].items())
    dump(OUT / 'PROJECTION.json', {'rows': results, 'reference_word': row['reference_word'], 'actual_word': row['actual_word'],
        'no_model_or_audio_correction': True, 'limit': 'Conditional scalar arithmetic at one observed sample; does not identify the reference state topology or validate a C0 bypass/cancellation law.'})
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
