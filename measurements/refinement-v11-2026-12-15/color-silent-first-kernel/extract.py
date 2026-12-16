#!/usr/bin/env python3
"""Predeclared bounded coefficient identification; never a production endpoint table."""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
STUDY = OUT.parent / 'color-silent-first'
ROOT = OUT.parents[1]
OLD = ROOT / 'refinement-v6-2026-12-15/color-isolation/float-kernel'
ONSET, N = 1008000, 16384
PROBES = {'zero': 0., 'positive_full': 2.**-17,
          'negative_full': -2.**-17, 'positive_half': 2.**-18,
          'negative_half': -2.**-18}
FIXED = [1.2481098175048828, -1.5126705169677734,
         .42367255687713623, -1.5126705169677734, .6717815399169922]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write(p, d):
    Path(p).write_text(json.dumps(d, indent=2, allow_nan=False) + '\n')


def bits(x):
    return int(np.float32(x).view(np.uint32))


def value(i):
    return np.array(i, np.uint32).view(np.float32).item()


def offset(x, n):
    return value(bits(x) + n)


def read(scalar, probe):
    sr, x = wavfile.read(STUDY / 'renders/reference' / scalar / (probe + '.wav'))
    assert sr == 96000 and x.dtype == np.float32 and x.shape == (1024421, 2)
    assert np.isfinite(x).all()
    return x[ONSET:ONSET + N, 0]


def odd(scale):
    return (read('quarter', 'positive_' + scale).astype(float) * 4 -
            read('quarter', 'negative_' + scale).astype(float) * 4) / 2


def library():
    lib = ctypes.CDLL(str(OLD / 'kernel.dylib'))
    fs = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    ds = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
    lib.score.argtypes = [ctypes.c_int, ctypes.c_int, fs, ds, fs, ds]
    lib.score.restype = None
    lib.render.argtypes = [ctypes.c_int, fs, fs, fs]
    lib.render.restype = None
    return lib


def render(lib, c, a):
    x = np.zeros(N, np.float32)
    x[0] = a
    y = np.empty_like(x)
    lib.render(N, x, y, np.ascontiguousarray(c, np.float32))
    return y


def metrics(p, y):
    e = p.astype(float) - y.astype(float)
    eq = p.view(np.uint32) == y.view(np.uint32)
    return {'max': float(np.max(abs(e))), 'rms': float(np.sqrt(np.mean(e * e))),
            'exact_words': int(eq.sum()), 'words': len(y), 'exact': bool(eq.all())}


def raw(lib, c):
    rows = []
    for scalar, g in [('quarter', .25), ('eighth', .125)]:
        for probe, a in PROBES.items():
            # Literal zero state. No fitted or recorded forcing/zero trace.
            p = (render(lib, c, a).astype(float) * g).astype(np.float32)
            rows.append({'scalar': scalar, 'probe': probe, **metrics(p, read(scalar, probe))})
    return rows


def freeze():
    assert not (OUT / 'FROZEN-BEFORE-OUTPUT.json').exists()
    assert not (STUDY / 'renders/reference').exists(), 'Must freeze before fresh reference output'
    assert sha(OLD / 'kernel.cpp') == '9b75b003805a3083dfe3072e95300413371079c7cbf8904d1dec976d6148f7d7'
    assert sha(OLD / 'kernel.dylib') == '06ace9e89590e7bdad15a49c464c82a870b4116f6e9849edcf4d59f0786a2a35'
    d = {'purpose': 'Conditional C1 silent-first identification only; no candidate DSP, target-law claim or endpoint table.',
         'prerequisite': 'Fresh independent scope-limited guard receipt must set eligible_for_extraction true.',
         'first_comparator': FIXED,
         'family': 'Existing chained Float DFI/FMA, Float state/input/coefficient, literal zero state, b1=a1.',
         'bounds': 'b0 paired-odd full/half feedthrough words must agree; a1 +/-4 ULP around median y1/(amplitude-y0). For each a1, a2 +/-8 ULP around median (float(-a1*y2)-y3)/y1. For each pair b2 +/-2 ULP around median (y2+a2*y0+a1*y1)/amplitude. Strictly stable only. No widening.',
         'scoring': 'All16384 paired-odd samples at full/half; rank max, RMS, candidate index. Retain every score and all ties/edges. Complete raw probe windows separately include zero/sign/full/half/both scalars. Primary whole-file scores are separate independent audit.',
         'failure': 'Any failed gate, inconsistent b0 or no exact fit remains failure. No alternate family or injected zero bias.',
         'validation': 'Selected/tied family must freeze before later independent seeded waveforms; this same impulse cannot validate its own selection.',
         'files': {str(p): sha(p) for p in [Path(__file__), OLD / 'kernel.cpp', OLD / 'kernel.dylib']}}
    write(OUT / 'FROZEN-BEFORE-OUTPUT.json', d)


def extract(gate):
    lock = json.loads((OUT / 'FROZEN-BEFORE-OUTPUT.json').read_text())
    for p, h in lock['files'].items():
        assert sha(p) == h, p
    assert not (OUT / 'MODEL-LOCK.json').exists(), 'No refitting'
    receipt = json.loads(Path(gate).read_text())
    assert receipt['eligible_for_extraction'] is True
    lib = library()
    fixed = raw(lib, FIXED)
    write(OUT / 'FIXED-OLD-ENDPOINT.json', {'coefficients': FIXED, 'raw_probe_windows': fixed})
    ys = [odd(s) for s in ['full', 'half']]
    amps = [2.**-17, 2.**-18]
    b0words = [bits(y[0] / a) for y, a in zip(ys, amps)]
    if len(set(b0words)) != 1:
        write(OUT / 'FAILED-B0.json', {'words': b0words, 'reason': 'Declared feedthrough not consistent; no extraction.'})
        return
    b0 = value(b0words[0])
    a1raw = [float(y[1] / (a-y[0])) for y, a in zip(ys, amps)]
    a1center = np.float32(np.median(a1raw))
    candidates = []
    for d1 in range(-4, 5):
        a1 = offset(a1center, d1)
        a2center = np.float32(np.median([
            (float(np.float32(-np.float32(a1) * np.float32(y[2]))) - y[3]) / y[1] for y in ys]))
        for d2 in range(-8, 9):
            a2 = offset(a2center, d2)
            b2center = np.float32(np.median([(y[2]+a2*y[0]+a1*y[1])/a for y, a in zip(ys, amps)]))
            for db in range(-2, 3):
                b2 = offset(b2center, db)
                if min(1+a1+a2, 1-a1+a2, 1-abs(a2)) > 0:
                    c = [b0, a1, b2, a1, a2]
                    candidates.append({'id': len(candidates), 'coefficients': c, 'bits': list(map(bits, c)),
                                       'd1': d1, 'd2': d2, 'db': db})
    assert candidates
    scores = np.empty((len(candidates), 2), np.float64)
    lib.score(len(candidates), N, np.ascontiguousarray([c['coefficients'] for c in candidates], np.float32),
              np.ascontiguousarray(ys, np.float64), np.array(amps, np.float32), scores)
    best = min(range(len(candidates)), key=lambda i: (scores[i, 0], scores[i, 1], i))
    ties = np.flatnonzero(np.all(scores == scores[best], axis=1)).tolist()
    report = {'gate_receipt': str(Path(gate).resolve()), 'gate_sha': sha(gate), 'b0_words': b0words,
              'a1_raw_centers': a1raw, 'a1_center_bits': bits(a1center),
              'candidates': [{**c, 'odd_max': float(scores[i, 0]), 'odd_rms': float(scores[i, 1])}
                             for i, c in enumerate(candidates)],
              'best_id': best, 'max_rms_ties': ties,
              'best_on_edge': abs(candidates[best]['d1']) == 4 or abs(candidates[best]['d2']) == 8 or abs(candidates[best]['db']) == 2,
              'raw_probe_windows': {str(i): raw(lib, candidates[i]['coefficients']) for i in ties}}
    write(OUT / 'SEARCH-RESULTS.json', report)
    audio = list((STUDY / 'renders/reference').glob('*/*.wav'))
    write(OUT / 'MODEL-LOCK.json', {'conditional_hypothesis_only': True,
          'selected': [candidates[i] for i in ties], 'result_sha': sha(OUT / 'SEARCH-RESULTS.json'),
          'frozen_source_sha': sha(OUT / 'FROZEN-BEFORE-OUTPUT.json'),
          'reference_files': {str(p): sha(p) for p in audio},
          'fresh_validation_required': True})
    print(json.dumps({k: report[k] for k in ['b0_words', 'best_id', 'max_rms_ties', 'best_on_edge']}))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('command', choices=['freeze', 'extract'])
    p.add_argument('--gate')
    a = p.parse_args()
    freeze() if a.command == 'freeze' else extract(a.gate)
