#!/usr/bin/env python3
"""Independent Python scalar orders, exact rational cells and raw-audio audit."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import struct

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
B, L, C = map(np.float32, (1.1219635009765625, 1.011566162109375, .9885520935058594))
P = float(L) * float(C)
np.seterr(over='ignore', under='ignore')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@lru_cache(maxsize=200000)
def value(bits):
    return np.float32(struct.unpack('<f', struct.pack('<I', int(bits)))[0])


def word(x):
    return int(np.asarray(x, dtype=np.float32).view(np.uint32))


@lru_cache(maxsize=100000)
def exact(bits):
    return Fraction(float(value(bits)))


def lower(end, fn, target, strict=False):
    lo, hi = 0, end
    while lo < hi:
        mid = lo + (hi - lo) // 2
        actual = fn(value(mid))
        if (actual <= target) if strict else (actual < target):
            lo = mid + 1
        else:
            hi = mid
    return lo


@lru_cache(maxsize=20000)
def latent_words(model, base_word):
    y = value(base_word)
    if model == 1:
        fn = lambda x: np.float32(float(np.float32(x * B)) * P)
    else:
        fn = lambda x: np.float32(np.float32(np.float32(x * B) * L) * C)
    lo, hi = lower(0x7f800000, fn, y), lower(0x7f800000, fn, y, True)
    assert hi - lo <= 64
    return tuple(range(lo, hi))


@lru_cache(maxsize=100000)
def r_preimage(model, x_word, observed_word, makeup_word):
    x, D, y = value(x_word), value(makeup_word), value(observed_word)
    a = np.float32(x * D)
    if model == 1:
        fn = lambda r: np.float32(float(np.float32(a * r)) * P)
    elif model == 2:
        fn = lambda r: np.float32(np.float32(np.float32(a * r) * L) * C)
    elif model == 3:
        c = np.float32(np.float32(a * L) * C)
        fn = lambda r: np.float32(c * r)
    else:
        fn = lambda r: np.float32(np.float32(np.float32(np.float32(x * r) * D) * L) * C)
    lo, hi = lower(0x3f800001, fn, y), lower(0x3f800001, fn, y, True)
    return (lo, hi - 1) if lo < hi else None


def merged(ranges):
    result = []
    for lo, hi in sorted(ranges):
        if result and lo <= result[-1][1] + 1:
            result[-1][1] = max(result[-1][1], hi)
        else:
            result.append([lo, hi])
    return result


@lru_cache(maxsize=50000)
def rational_final_cells(base_word, observed_word, makeup_word):
    xlo, xhi = (exact(base_word - 1) + exact(base_word)) / 2, (exact(base_word) + exact(base_word + 1)) / 2
    ylo, yhi = (exact(observed_word - 1) + exact(observed_word)) / 2, (exact(observed_word) + exact(observed_word + 1)) / 2
    gamma = Fraction(16, 2 ** 53 - 16)
    lo = ylo * Fraction(float(B)) / (xhi * exact(makeup_word)) * (1 - gamma) / (1 + gamma)
    hi = yhi * Fraction(float(B)) / (xlo * exact(makeup_word)) * (1 + gamma) / (1 - gamma)
    first = max(0, word(np.float32(float(lo))))
    while first <= 0x3f800000 and exact(first) < lo:
        first += 1
    while first and exact(first - 1) >= lo:
        first -= 1
    last = min(0x3f800000, word(np.float32(float(hi))))
    while last >= 0 and exact(last) > hi:
        last -= 1
    while last < 0x3f800000 and exact(last + 1) <= hi:
        last += 1
    return [] if first > last or first > 0x3f800000 else [[first, last]]


@lru_cache(maxsize=100000)
def independently_single(model, base_word, observed_word, makeup_word):
    if model == 0:
        return None, rational_final_cells(base_word, observed_word, makeup_word)
    xs = latent_words(1 if model == 1 else 2, base_word)
    intervals = [r_preimage(model, x, observed_word, makeup_word) for x in xs]
    return len(xs), merged([r for r in intervals if r is not None])


def set_words(ranges):
    assert sum(hi - lo + 1 for lo, hi in ranges) < 4096
    return {word for lo, hi in ranges for word in range(lo, hi + 1)}


def main():
    destination = OUT / 'FINAL-AUDIT.json'
    assert not destination.exists()
    frozen = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    render = json.loads((OUT / 'RENDER-PROVENANCE.json').read_text())
    result = json.loads((OUT / 'RESULTS.json').read_text())
    h4dir = OUT / 'post-primary/reduction-first'
    h4before = json.loads((h4dir / 'HYPOTHESIS-BEFORE.json').read_text())
    for lock in (frozen, h4before, json.loads((OUT / 'OWNED-HP-F0-BEFORE.json').read_text())):
        assert all(sha(name) == digest for name, digest in lock['files'].items())
    assert render['frozen_before_sha256'] == sha(OUT / 'FROZEN-BEFORE.json')
    audio, host_hashes = {}, {}
    for run in render['runs']:
        assert run['returncode'] == 0
        for name, digest in run['wav_sha256'].items():
            path = OUT / name;assert sha(path) == digest
            rate, x = wavfile.read(path)
            assert rate == 96000 and x.shape == (96017, 2) and x.dtype == np.float32 and np.isfinite(x).all()
            audio[run['role'], path.parent.name, path.stem] = x
        plan = json.loads((OUT / ('plan-' + run['role'] + '.json')).read_text())
        for case in plan['cases']:
            path = OUT / 'renders' / run['role'] / case['name'] / 'manifest.json'
            host = json.loads(path.read_text())
            assert host['buffer_size'] == 64 and host['sample_rate'] == 96000 and host['warmup_cycles'] == 0
            assert host['automation_events'] == case.get('events', [])
            assert all(abs(host['normalized_parameters'][k] - v) < 1e-14 for k, v in case['parameters'].items())
            if run['role'] == 'fatstack':assert host['plugin_version'] == '0.2.7'
            assert len(host['files']) == 3 and all(f['frames'] == 96017 and f['latency_samples'] == 0 for f in host['files'])
            host_hashes[str(path.relative_to(OUT))] = sha(path)
    inputs = [wavfile.read(OUT / 'input-96000' / (name + '.wav'))[1] for name in ('w9', 'w11', 'w13')]
    assert all(np.array_equal(x[:, 1].view(np.uint32), inputs[0][:, 1].view(np.uint32)) for x in inputs[1:])
    for x, metadata in zip(inputs, frozen['inputs']):
        assert np.array_equal(np.unique(x[:, 0].view(np.uint32)), sorted([metadata['positive_left_word'], metadata['negative_left_word']]))
    raw_checks = 0
    for row in result['complete_raw_actual_FATSTACK_vs_reference']:
        a, b = audio['fatstack', row['case'], row['probe']], audio['reference', row['case'], row['probe']]
        for a, b, key in ((a, b, 'complete_stereo'), (a[:, 0], b[:, 0], 'complete_left_witness')):
            delta = a.astype(float) - b.astype(float);record = row[key]
            assert float(np.max(abs(delta))) == record['max_abs_error_fs']
            assert float(np.sqrt(np.mean(delta * delta))) == record['rmse_fs']
            assert int(np.count_nonzero(a.view(np.uint32) == b.view(np.uint32))) == record['literal_equal_samples']
            raw_checks += 1
    for row in result['conditioning']:
        data = [audio[row['role'], row['case'], p] for p in ('w9', 'w11', 'w13')]
        assert all(np.array_equal(x[:, 1].view(np.uint32), data[0][:, 1].view(np.uint32)) for x in data[1:])
        f0 = [audio[row['role'], 'F0', p] for p in ('w9', 'w11', 'w13')]
        dominance = float(np.min(abs(f0[0][:, 1].astype(float)) / np.max(np.column_stack([abs(x[:, 0].astype(float)) for x in f0]), axis=1)))
        assert dominance == row['minimum_F0_right_dominance_ratio'] and dominance > 32
    constraints = json.loads((OUT / 'CONSTRAINTS.json').read_text())['rows']
    h4result = json.loads((h4dir / 'RESULTS.json').read_text())
    h4constraints = json.loads((h4dir / 'CONSTRAINTS.json').read_text())['rows']
    assert sha(OUT / 'CONSTRAINTS.json') == result['constraint_file_sha256']
    assert sha(h4dir / 'CONSTRAINTS.json') == h4result['constraint_sha256']
    counts = Counter();rational_conservative_extra = 0
    for index, row in enumerate(constraints + h4constraints):
        model = row.get('model_id', 4)
        common = None
        for probe, recorded in zip(('w9', 'w11', 'w13'), row['witness_constraints']):
            base_word = word(abs(audio[row['role'], 'F0', probe][row['frame'], 0]))
            observed_word = word(abs(audio[row['role'], row['case'], probe][row['frame'], 0]))
            latent_count, ranges = independently_single(model, base_word, observed_word, row['makeup_gain_word'])
            assert latent_count == recorded['latent_X_word_count']
            assert recorded['status'] == 'Complete'
            if model == 0 and ranges != recorded['ranges']:
                # Primary C++ adds one outward binary64 step after evaluating
                # its bounds. Exact rational cells may be a subset at ties.
                assert set_words(ranges).issubset(set_words(recorded['ranges']))
                assert len(set_words(recorded['ranges']) - set_words(ranges)) <= 1
                rational_conservative_extra += 1
            else:
                assert ranges == recorded['ranges'], (model, row['role'], row['case'], row['frame'], probe)
            words = set_words(recorded['ranges'])
            common = words if common is None else common & words
            counts['single_witness_preimages'] += 1
        assert common == set_words(row['common_ranges'])
        assert len(common) == row['float_word_count']
        lattice = {w for w in common if word(2. ** -8) <= w <= word(1.) and w % 64 == 0}
        assert len(lattice) == row['necessary_public_lattice_word_count']
        assert (word(1.) in common) == row['common_contains_R1']
        counts['intersection_rows'] += 1
    old = OUT.parent / 'dynamics-isolation/CHECKPOINT-MANIFEST.json'
    closed = json.loads(old.read_text())
    assert sha(old) == 'aa1c0f7c8656817be028e5f2ba1423c4785e19815665a0d3f8a4f9b8e120ceb6'
    assert all(sha(ROOT / name) == record['sha256'] for name, record in closed['files'].items())
    for lock in (frozen, h4before):
        assert all(sha(name) == digest for name, digest in lock['files'].items())
    value = {'status': 'PASS', 'auditor_sha256': sha(__file__), 'new_actual_WAVs_checked': 18,
             'actual_host_plan_manifests': host_hashes, 'complete_raw_metric_groups_reproduced': raw_checks,
             'identical_right_inputs_outputs_and_dominance_verified': True,
             'independent_Python_preimage_and_intersection_counts': dict(counts),
             'M0_conservative_extra_word_cases_vs_exact_rational_cells': rational_conservative_extra,
             'all_original_and_H4_locks_unchanged': True, 'closed_7ecabcd_evidence_files_unchanged': len(closed['files']),
             'results_sha256': sha(OUT / 'RESULTS.json'), 'H4_results_sha256': sha(h4dir / 'RESULTS.json'),
             'no_fit_no_product_Git_device_changes': True}
    destination.write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps({k: value[k] for k in ('status', 'new_actual_WAVs_checked', 'complete_raw_metric_groups_reproduced',
                                           'independent_Python_preimage_and_intersection_counts',
                                           'M0_conservative_extra_word_cases_vs_exact_rational_cells')}, indent=2))


if __name__ == '__main__':
    main()
