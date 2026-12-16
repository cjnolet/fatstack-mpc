#!/usr/bin/env python3
"""Separately frozen scalar-only reciprocal-power discriminator, existing data."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

sys.dont_write_bytecode = True
import bounded_identification_v2 as b

OUT = Path(__file__).resolve().parent
PRIOR = OUT / 'BOUNDS-V2-RESULTS.json'
LAWS = ['current_negative_power', 'double_reciprocal_positive_power', 'float_reciprocal_positive_power']
SEARCH_ROOT = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')


def files():
    result = b.operands() | {str(PRIOR): b.sha(PRIOR),
        str(OUT / 'BOUNDS-V2-FROZEN-BEFORE.json'): b.sha(OUT / 'BOUNDS-V2-FROZEN-BEFORE.json'),
        str(Path(__file__)): b.sha(__file__),
        str(OUT / 'RECIPROCAL-PROPOSAL.json'): b.sha(OUT / 'RECIPROCAL-PROPOSAL.json')}
    for name in ['research_dynamics_v4.py', 'research_dynamics_v5.py', 'research_sample_dynamics_v3.py',
                 'research_sample_threshold.py', 'research_sample_gain.py']:
        path = SEARCH_ROOT / 'tools' / name
        result[str(path)] = b.sha(path)
    return result


def freeze():
    b.write_new('RECIPROCAL-FROZEN-BEFORE.json', {
        'purpose': 'Post-observation existing-data scalar constraints only; no plugin/candidate/reference waveform generated.',
        'files': files(),
        'prior_search': {
            'scope': 'Current tools/docs/plugins source plus targeted v8 dynamics-isolation, precision-witness, scalar-audio-graph and v9 gain-audit/v6 startup retained source/text.',
            'command_patterns': ['recipro', 'threshold\\s*/\\s*envelope', 'pow(...,.9)'],
            'result': 'No tested compressor reciprocal-positive-power law found. Existing dynamics v3/v4/v5, sample threshold/gain and v8 source use negative .9 power of envelope/threshold. Unrelated Color coefficient reciprocal tests exist. Not an exhaustive Git-history novelty claim.',
        },
        'unchanged': 'All operands, full/half4096-frame diagnostic extent, inverse all-float preimages/graph, both roles and six attack/detector laws from BOUNDS-V2 remain fixed.',
        'all_ratios_and_observation_bounds_frozen_in': str(PRIOR),
        'law_order': LAWS,
        'laws': {
            'current_negative_power': 'ratio>1 ? public_pow(float(ratio),-.9f) :1',
            'double_reciprocal_positive_power': 'ratio>1 ? public_pow(float(1.0/ratio),+.9f) :1',
            'float_reciprocal_positive_power': 'ratio>1 ? public_pow(1.f/float(ratio),+.9f) :1',
        },
        'math': 'Same frozen public helper operation order, float32 conversions and complete enumeration of input float words between each conservative ratio bound. No new fitted gain, threshold, time constant or normalization.',
        'required_positive_controls': 'All current-negative-power compatibility flags must equal prior computed flags at every point; current-literal/double-Gain own-H2 full/half must pass all eligible points.',
        'primary_unchanged': 'Immutable v9 complete raw scores; diagnostic bounds do not change any primary sample or acceptance threshold.',
        'root_authorization': 'Parent/root approved separately frozen scalar-only reciprocal law check after six envelope/float-boundary failures, with no generated audio.',
        'interpretation': 'Conditional existing-data discriminator only. Retain all six prior failures and every reciprocal failure. No production promotion or unseen-validation claim.',
    })


def public_pow(x, exponent):
    x = np.asarray(x, dtype=np.float32)
    u = x.view(np.uint32)
    m = ((u & np.uint32(0x007fffff)) | np.uint32(0x3f000000)).view(np.float32)
    y = np.float32(np.float32(u) * np.float32(2 ** -23))
    logarithm = np.float32(b.fma32(m, np.float32(-1.498030302), np.float32(y - np.float32(124.22551499)))
                    + np.float32(np.float32(-1.72587999) / np.float32(m + np.float32(.3520887068))))
    p = np.float32(np.float32(exponent) * logarithm)
    z = np.float32(np.float32(p - np.trunc(p).astype(np.float32)) + np.where(p < 0, np.float32(1), np.float32(0)))
    base = np.float32(p + np.float32(121.2740575))
    curved = b.fma32(z, np.float32(-1.49012907), base)
    value = np.float32(curved + np.float32(np.float32(27.7280233) / np.float32(np.float32(4.84252568) - z)))
    return np.float32(value * np.float32(8388608)).astype(np.uint32).view(np.float32)


def scalar_range(ratios, law):
    result = []
    for low, high in ratios:
        values = [1.] if low <= 1 else []
        if high > 1:
            if law == 'double_reciprocal_positive_power':
                a, z = np.float32(1. / high).view(np.uint32), np.float32(1. / max(low, 1.)).view(np.uint32)
                assert int(z) - int(a) <= 16
                args = np.arange(a, z + 1, dtype=np.uint32).view(np.float32)
                values.extend(map(float, public_pow(args, +.9)))
            else:
                a, z = np.float32(max(low, 1.)).view(np.uint32), np.float32(high).view(np.uint32)
                assert int(z) - int(a) <= 16
                args = np.arange(a, z + 1, dtype=np.uint32).view(np.float32)
                if law == 'current_negative_power':
                    values.extend(map(float, public_pow(args, -.9)))
                else:
                    assert law == 'float_reciprocal_positive_power'
                    values.extend(map(float, public_pow(np.float32(np.float32(1.) / args), +.9)))
        result.append([min(values), max(values)])
    return np.array(result)


def analyze():
    lock = json.loads((OUT / 'RECIPROCAL-FROZEN-BEFORE.json').read_text())
    assert lock['files'] == files()
    prior = json.loads(PRIOR.read_text())
    groups = {}
    for point in prior['points']:
        key = (point['level'], point['hypothesis'])
        groups.setdefault(key, {}).setdefault(point['role'], []).append(point)
    summaries, details = [], []
    for (level, hypothesis), roles in groups.items():
        prototype = roles['h2-arm64']
        # Roles can have different masks because compressed outputs differ. Build
        # and cache the union of every frozen eligible frame, never choose points.
        ratio_by_frame = {}
        for points in roles.values():
            for point in points:
                n = point['live_frame']
                if n in ratio_by_frame:
                    assert ratio_by_frame[n] == point['ratio_model_bounds']
                ratio_by_frame[n] = point['ratio_model_bounds']
        frame_order = sorted(ratio_by_frame)
        ratio_ranges = [ratio_by_frame[n] for n in frame_order]
        index = {n: i for i, n in enumerate(frame_order)}
        for law in LAWS:
            gains = scalar_range(ratio_ranges, law)
            for role, points in roles.items():
                failed = []
                compatible_count = 0
                for point in points:
                    n = point['live_frame']
                    gain = gains[index[n]]
                    lo, hi = point['R_observation_bounds']
                    compatible = bool(gain[1] >= lo and gain[0] <= hi)
                    if law == 'current_negative_power':
                        assert list(map(float, gain)) == point['gain_model_bounds']
                        assert compatible == point['compatible']
                    compatible_count += int(compatible)
                    if not compatible:
                        failed.append(n)
                    details.append({'level': level, 'role': role, 'hypothesis': hypothesis, 'law': law,
                                    'live_frame': n, 'R_observation_bounds': [lo, hi],
                                    'gain_model_bounds': list(map(float, gain)), 'compatible': compatible})
                if role == 'h2-arm64' and hypothesis == 'current_literal/current_double_Gain' and law == 'current_negative_power':
                    assert not failed
                row = {'level': level, 'role': role, 'hypothesis': hypothesis, 'law': law,
                       'eligible_points': len(points), 'compatible_points': compatible_count,
                       'failed_points': len(failed), 'all_failed_frames': failed,
                       'failed_frame_bounds': [failed[0], failed[-1]] if failed else None}
                summaries.append(row)
                print(level, role, hypothesis, law, compatible_count, '/', len(points), flush=True)
    b.write_new('RECIPROCAL-RESULTS.json', {
        'freeze_sha256': b.sha(OUT / 'RECIPROCAL-FROZEN-BEFORE.json'),
        'no_generated_audio_or_source_mutation': True, 'current_negative_power_exactly_reproduces_prior_all_points': True,
        'summary': summaries, 'points': details,
        'scope': 'Conditional reused-data bounds only; all prior and new failures preserved. No whole-plugin identity or promotion.'})
    assert lock['files'] == files()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['freeze', 'analyze'])
    args = parser.parse_args()
    freeze() if args.stage == 'freeze' else analyze()
