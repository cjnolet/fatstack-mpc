#!/usr/bin/env python3
"""Read-only existing-audio scalar constraints. Never renders a plugin/audio model.

This is post-observation identification of one retained failure, not fresh
validation. It writes only its new diagnostic directory. The full raw primary
scores remain those in the immutable v9 report; point bounds are conditional
diagnostics and are never corrections to an output recording.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
OLD = ROOT / 'measurements/refinement-v9-2026-12-15/gain-inverse-confirmation'
SOURCE = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK/plugins/Fatstack/src')
PRE = 353024
COUNT = 4096
B, L, C, G = map(np.float32, [1.1219635009765625, 1.011566162109375, .9885520935058594, 63.09521484375])
P = float(L) * float(C)
NORMAL = P * P
LINEAR = float(B) * P
RELEASE = 1 - float(np.float32(math.exp(-1 / (.0329 * 44100))))
ATTACKS = {
    'current_literal': .00839442,
    '2p69ms_double_decay': 1 - math.exp(-1 / (.00269 * 44100)),
    '2p69ms_float_decay': 1 - float(np.float32(math.exp(-1 / (.00269 * 44100)))),
}
ROLES = ['h2-arm64', 'reference']


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_new(name, value):
    def scalar(x):
        if isinstance(x, np.generic):
            return x.item()
        raise TypeError(type(x).__name__)
    encoded = json.dumps(value, indent=2, allow_nan=False, default=scalar) + '\n'
    with (OUT / name).open('x') as f:
        f.write(encoded)


def path(role, case, level):
    return OLD / 'renders' / role / 'r44100' / case / (level + '.wav')


def operands():
    result = [Path(__file__), SOURCE / 'Fatstack.cpp', SOURCE / 'FastApproxMath.h',
              OLD / 'RESULTS.json', OLD / 'FROZEN-BEFORE.json', OLD / 'INPUTS.json']
    for role in ROLES:
        for case in ['G2', 'G4']:
            for level in ['full', 'half']:
                result.append(path(role, case, level))
    return {str(p): sha(p) for p in result}


def freeze():
    write_new('BOUNDS-V2-FROZEN-BEFORE.json', {
        'purpose': 'Post-observation identification using retained recordings only; no candidate/reference audio generation.',
        'known_observation_before_freeze': 'v9 G4/full failure at44100; main error live151..1793, largest903/right; G2 live exact; full held exact.',
        'source': 'raw20930ac3e9; no production source/header/artifact mutation or build.',
        'files': operands(),
        'diagnostic_extent': {'prefix_frames': PRE, 'live_start': 0, 'live_count': COUNT, 'all_full_half_cases_retained': True},
        'assumptions': [
            'G2 F0/C0/0dB is below limiter knee. Each active sample obeys float32 HP2 X followed by three separate float products B,L,C.',
            'The shared upstream HP/Color signal at G2 and G4 is independent of post-filter Gain. This is source-known and reference-conditional, not an observed hidden reference state.',
            'G4 audio obeys float32 Gain-input cast, then float32 reduction product, then separate float32 B,L,C products. Below-knee quiet channels only constrain its common reduction word.',
            'Inverting every possible positive float X is monotone; endpoint preimages bound every hidden X. Intersecting channel bounds gives necessary, conservative R bounds without choosing/fitting X or R.',
            'Reference output floor in the silent prefix is retained in raw scores; this diagnostic assumes zero initial envelope after positive-zero input. The magnitude of the ignored floor is around1e-18 versus active signals, and this limitation is explicit.',
            'Each envelope starts at0 with fixed threshold1 and fixed Gain+36dB after the eight-second prefix. Timing basis44100 regardless hostrate. Release is unchanged exact32.9ms float-decay.',
            'Detector choices are current unrounded double Gain product versus one float32 boundary before level normalization. No fitted normalization/threshold/attack/release.',
            'All six source hypotheses cross three declared attack laws with both detector choices. No law will be added/selected after results under this freeze.',
            'Public gain range enumerates every float ratio word between propagated endpoint bounds and applies unchanged public fastapprox operations. These are scalar constraints, not generated waveform predictions.',
        ],
        'constants': {'B': float(B), 'L': float(L), 'C': float(C), 'Gain36': float(G), 'P': P,
                      'detector_normalization': NORMAL, 'linear': LINEAR, 'release': RELEASE, 'attacks': ATTACKS},
        'point_eligibility': 'All4096liveframes retained; each channel with abs(recorded output)in[.001,.80] gives below-knee R bounds. Every point/count/failure retained, noneligible points explicitly masked.',
        'positive_control': 'Current literal/unrounded detector envelope must satisfy own-H2 reduction constraints at every eligible point, and completeG2/H2-reference live equality is checked before interpretation.',
        'primary_unchanged': 'Complete immutable v9 raw recordings; no trim/align/normalization/fitted gains or altered primary accuracy threshold.',
        'scope': 'One reused44.1kHz startup failure plus matched half-input negative control; cannot establish all-setting exact law or promotion.',
    })


def graph(x):
    with np.errstate(over='ignore'):
        return np.float32(np.float32(np.float32(x * B) * L) * C)


def first_word(y, input_words, strict=False):
    # Find first R in[0,1] making graph(input*R)>=y (or>y).
    lo = np.zeros(y.shape, dtype=np.uint32)
    hi = np.full(y.shape, 0x3f800001, dtype=np.uint32)
    for _ in range(31):
        mid = lo + (hi - lo) // 2
        value = graph(np.float32(input_words * mid.view(np.float32)))
        high = (value > y if strict else value >= y) | (mid >= 0x3f800001)
        active = lo < hi
        hi = np.where(active & high, mid, hi).astype(np.uint32)
        lo = np.where(active & ~high, mid + 1, lo).astype(np.uint32)
    assert np.all(lo == hi)
    return lo


def inverse_x(y):
    def search(strict):
        lo = np.zeros(y.shape, dtype=np.uint32)
        hi = np.full(y.shape, 0x7f800000, dtype=np.uint32)
        for _ in range(32):
            mid = lo + (hi - lo) // 2
            value = graph(mid.view(np.float32))
            high = value > y if strict else value >= y
            hi = np.where(high, mid, hi).astype(np.uint32)
            lo = np.where(high, lo, mid + 1).astype(np.uint32)
        assert np.all(lo == hi)
        return lo
    low, high = search(False), search(True) - 1
    assert np.all(low <= high)
    assert np.all(graph(low.view(np.float32)) == y)
    assert np.all(graph(high.view(np.float32)) == y)
    assert np.all(graph((high + 1).view(np.float32)) != y)
    assert np.all((low == 0) | (graph(np.maximum(low, 1).astype(np.uint32).__sub__(1).view(np.float32)) != y))
    return low.view(np.float32).astype(float), high.view(np.float32).astype(float), high - low + 1


def fma32(a, b, c):
    # Binary64 product/addition is exact enough for these finite, bounded float
    # operands; math.fma eliminates cancellation ambiguity before float cast.
    aa, bb, cc = np.broadcast_arrays(np.float32(a), np.float32(b), np.float32(c))
    return np.array([np.float32(math.fma(float(x), float(y), float(z)))
                     for x, y, z in zip(aa.flat, bb.flat, cc.flat)], dtype=np.float32).reshape(aa.shape)


def fast_pow(x):
    x = np.asarray(x, dtype=np.float32)
    u = x.view(np.uint32)
    m = ((u & np.uint32(0x007fffff)) | np.uint32(0x3f000000)).view(np.float32)
    y = np.float32(np.float32(u) * np.float32(2 ** -23))
    logarithm = np.float32(fma32(m, np.float32(-1.498030302), np.float32(y - np.float32(124.22551499)))
                    + np.float32(np.float32(-1.72587999) / np.float32(m + np.float32(.3520887068))))
    p = np.float32(np.float32(-.9) * logarithm)
    z = np.float32(np.float32(p - np.trunc(p).astype(np.float32)) + np.where(p < 0, np.float32(1), np.float32(0)))
    base = np.float32(p + np.float32(121.2740575))
    curved = fma32(z, np.float32(-1.49012907), base)
    value = np.float32(curved + np.float32(np.float32(27.7280233) / np.float32(np.float32(4.84252568) - z)))
    return np.float32(value * np.float32(8388608)).astype(np.uint32).view(np.float32)


def envelope_bounds(xlow, xhigh, attack, detector):
    inputs = []
    for x in [xlow, xhigh]:
        gain_input = x * float(G)
        if detector == 'float32_Gain_boundary':
            gain_input = gain_input.astype(np.float32).astype(float)
        inputs.append(np.max(gain_input, axis=1) * LINEAR)
    low, high = 0., 0.
    result = []
    for n in range(COUNT):
        lo, hi = inputs[0][n], inputs[1][n]
        low = math.fma(attack if lo > low else RELEASE, lo - low, low)
        high = math.fma(attack if hi > high else RELEASE, hi - high, high)
        result.append([low / NORMAL, high / NORMAL])
    return np.array(result)


def range_words(ratios):
    result = []
    for low, high in ratios:
        values = [1.] if low <= 1 else []
        if high > 1:
            a, b = np.float32(max(low, 1.)).view(np.uint32), np.float32(high).view(np.uint32)
            assert int(b) - int(a) <= 16, (low, high, a, b)
            values.extend(map(float, fast_pow(np.arange(a, b + 1, dtype=np.uint32).view(np.float32))))
        result.append([min(values), max(values)])
    return np.array(result)


def read(role, case, level):
    rate, x = wavfile.read(path(role, case, level))
    assert rate == 44100 and x.dtype == np.float32 and x.shape == (474299, 2)
    assert np.isfinite(x).all()
    return x


def analyze():
    lock = json.loads((OUT / 'BOUNDS-V2-FROZEN-BEFORE.json').read_text())
    assert lock['files'] == operands()
    all_points, summaries, controls = [], [], []
    for level in ['full', 'half']:
        controls_audio = {role: read(role, 'G2', level) for role in ROLES}
        assert np.array_equal(controls_audio['reference'][PRE:PRE + 110250].view(np.uint32),
                              controls_audio['h2-arm64'][PRE:PRE + 110250].view(np.uint32))
        # Invert the already-recorded known no-compression control. Both channels
        # share the same monotone absolute mapping. No particular hidden X chosen.
        base = np.abs(controls_audio['h2-arm64'][PRE:PRE + COUNT])
        xlow, xhigh, counts = inverse_x(base)
        gain_low = np.float32(xlow * float(G))
        gain_high = np.float32(xhigh * float(G))
        controls.append({'level': level, 'control_live_H2_reference_bitwise_equal': True,
                         'latent_X_preimages_min': int(counts.min()), 'latent_X_preimages_max': int(counts.max()),
                         'latent_X_unique_count': int(np.count_nonzero(counts == 1)), 'channel_points': int(counts.size)})
        constraints = {}
        for role in ROLES:
            audio = read(role, 'G4', level)
            y = np.abs(audio[PRE:PRE + COUNT])
            mask = (y >= .001) & (y <= .80)
            low_words = first_word(y, gain_high)
            high_words = first_word(y, gain_low, True) - 1
            lo = np.max(np.where(mask, low_words, 0), axis=1)
            hi = np.min(np.where(mask, high_words, 0x3f800000), axis=1)
            eligible = np.any(mask, axis=1)
            assert np.all(lo[eligible] <= hi[eligible]), (role, level, 'Audio scalar graph has no common R')
            constraints[role] = (lo.view(np.float32).astype(float), hi.view(np.float32).astype(float), eligible, mask)
        for attack_name, attack in ATTACKS.items():
            for detector in ['current_double_Gain', 'float32_Gain_boundary']:
                ratios = envelope_bounds(xlow, xhigh, attack, detector)
                gains = range_words(ratios)
                key = attack_name + '/' + detector
                for role, (rlo, rhi, eligible, mask) in constraints.items():
                    compatible = (gains[:, 1] >= rlo) & (gains[:, 0] <= rhi)
                    bad = np.flatnonzero(eligible & ~compatible)
                    if role == 'h2-arm64' and key == 'current_literal/current_double_Gain':
                        assert len(bad) == 0, ('Known-source positive control fails', level, bad[:10].tolist())
                    summaries.append({'level': level, 'role': role, 'hypothesis': key, 'attack': attack,
                                      'eligible_points': int(eligible.sum()), 'compatible_points': int(np.count_nonzero(eligible & compatible)),
                                      'failed_points': int(len(bad)), 'failed_frame_bounds': [int(bad[0]), int(bad[-1])] if len(bad) else None,
                                      'all_failed_frames': list(map(int, bad))})
                    for n in np.flatnonzero(eligible):
                        all_points.append({'level': level, 'role': role, 'hypothesis': key, 'live_frame': int(n),
                                           'eligible_channels': list(map(bool, mask[n])), 'R_observation_bounds': [float(rlo[n]), float(rhi[n])],
                                           'ratio_model_bounds': list(map(float, ratios[n])), 'gain_model_bounds': list(map(float, gains[n])),
                                           'compatible': bool(compatible[n])})
    write_new('BOUNDS-V2-RESULTS.json', {'freeze_sha256': sha(OUT / 'BOUNDS-V2-FROZEN-BEFORE.json'),
        'no_audio_generated': True, 'no_source_build_or_mutation': True,
        'existing_primary_scores_sha256': sha(OLD / 'RESULTS.json'),
        'controls': controls, 'summary': summaries, 'points': all_points,
        'interpretation_limit': 'Necessary conservative scalar/envelope bounds conditional to declared shared upstream and float graph. Reused failure identification; no promotion or whole-plugin identity.'})
    for row in summaries:
        print(row['level'], row['role'], row['hypothesis'], row['compatible_points'], '/', row['eligible_points'], 'bounds', row['failed_frame_bounds'])
    assert lock['files'] == operands()


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('stage', choices=['freeze', 'analyze'])
    args = p.parse_args()
    freeze() if args.stage == 'freeze' else analyze()
