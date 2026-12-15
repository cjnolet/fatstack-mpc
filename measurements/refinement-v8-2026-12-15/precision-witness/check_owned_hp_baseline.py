#!/usr/bin/env python3
"""Fixed owned-HP prediction through the already declared F0 scalar orders."""
import ctypes
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
OLD = OUT.parent / 'dynamics-isolation/natural-carrier-check'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    before = OUT / 'OWNED-HP-F0-BEFORE.json'
    assert not before.exists()
    prior = json.loads((OLD / 'RESULTS.json').read_text())
    assert sha(OLD / 'natural.dylib') == prior['binary_sha256']
    files = [Path(__file__), OUT / 'FROZEN-BEFORE.json', OUT / 'scalar_constraints.cpp',
             OLD / 'natural.cpp', OLD / 'natural.dylib', OLD / 'RESULTS.json',
             OLD.parent / 'inverse-hp-instrument/generate.cpp']
    files += [OUT / 'renders' / role / 'F0' / (name + '.wav') for role in ('reference', 'fatstack') for name in ('w9', 'w11', 'w13')]
    dump(before, {'scope': 'Additional fixed-input check of existing declared F0 orders after primary output analysis; no new scalar order, parameter, audio or fit.',
                  'latent_coordinate': 'Use independently reconstructed owned96k float HP-pair output as a predicted X, not an observed proprietary internal sample.',
                  'files': {str(p): sha(p) for p in files}})
    lib = ctypes.CDLL(str(OLD / 'natural.dylib'))
    arr = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    lib.natural.argtypes = [ctypes.c_size_t, ctypes.c_int, ctypes.c_float, arr, arr]
    B, L, C = map(np.float32, (1.1219635009765625, 1.011566162109375, .9885520935058594))
    rows = []
    for numerator, name in zip((9, 11, 13), ('w9', 'w11', 'w13')):
        a, x = np.empty(96017, np.float32), np.empty(96017, np.float32)
        lib.natural(len(x), 2, numerator * 2. ** -18, a, x)
        predictions = {
            'wide_scalar_final_round_central_prediction': np.asarray(x.astype(float) * float(B) * (float(L) * float(C)), dtype=np.float32),
            'rounded_comp_combined_normalization': np.asarray(np.asarray(x * B, dtype=np.float32).astype(float) * (float(L) * float(C)), dtype=np.float32),
            'rounded_comp_split_pre_post': np.asarray(np.asarray(np.asarray(x * B, dtype=np.float32) * L, dtype=np.float32) * C, dtype=np.float32),
        }
        for role in ('reference', 'fatstack'):
            rate, actual = wavfile.read(OUT / 'renders' / role / 'F0' / (name + '.wav'))
            assert rate == 96000
            for model, prediction in predictions.items():
                delta = prediction.astype(float) - actual[:, 0].astype(float)
                rows.append({'role': role, 'probe': name, 'model': model,
                             'complete_max_error_fs': float(np.max(abs(delta))),
                             'complete_rmse_fs': float(np.sqrt(np.mean(delta * delta))),
                             'literal_equal_samples': int(np.count_nonzero(prediction.view(np.uint32) == actual[:, 0].view(np.uint32))),
                             'channel_samples': len(x)})
    lock = json.loads(before.read_text())
    assert all(sha(name) == expected for name, expected in lock['files'].items())
    dump(OUT / 'OWNED-HP-F0-RESULTS.json', {'before_sha256': sha(before), 'rows': rows,
                                         'no_fit_no_new_audio': True, 'latent_X_remains_a_fixed_model_hypothesis': True})
    print(json.dumps(rows, indent=2))


if __name__ == '__main__':
    main()
