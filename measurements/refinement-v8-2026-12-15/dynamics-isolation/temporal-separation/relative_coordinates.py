#!/usr/bin/env python3
"""Cancel common detector/threshold factors using the frozen static-F100 control."""
import ctypes
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    before_path = OUT / 'RELATIVE-COORDINATES-BEFORE.json'
    assert not before_path.exists()
    frozen = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    provenance = json.loads((OUT / 'RENDER-PROVENANCE.json').read_text())
    dump(before_path, {
        'scope': 'Derived-coordinate analysis of existing frozen18recordings only; no extra audio/parameter fit.',
        'threshold_identity': 'T_step/T_static = ratio_static/ratio_step under a shared Fatness-independent feed-forward envelope and common fixed measured coordinates.',
        'envelope_identity': 'E(t)/E(before key) = ratio(t)/ratio(before key) under settled constant threshold and same fixed coordinates.',
        'quantization': 'Use strict strong/weak final-float output rounding bounds and exact frozen publicpow inverse word enumeration. Expand outer ratio words by their half-ULP rounding cells before forming real-coordinate ratios. Keep all incompatible and near-unity points; do not widen output intervals.',
        'points': 'Reuse all threshold/key offsets declared before these audio outputs. For envelope normalization use exactly the frame immediately before each key event.',
        'assumptions': ['Feed-forward detector/envelope is independent of Fatness for the same input atC0/G0.',
                        'The scalar strong/weak inference is adequate within the strict final-output intervals; known failures are reported, not removed.',
                        'StaticF100 threshold is settled; equality of lateF-step/static outputs is already checked.',
                        'P² and any constant detector gain cancel; inferred relative coordinates are not proprietary internal state observations.'],
        'no_fit_no_selection': True,
        'files': {str(p): sha(p) for p in [Path(__file__), OUT / 'FROZEN-BEFORE.json', OUT / 'RESULTS.json',
                                          OUT / 'RENDER-PROVENANCE.json', OUT / 'public-math/thresholds.cpp',
                                          OUT / 'public-math/thresholds.dylib']},
    })
    for name, expected in frozen['files'].items():
        assert sha(name) == expected
    audio = {}
    for run in provenance['runs']:
        for name, expected in run['wav_sha256'].items():
            assert sha(OUT / name) == expected
            if run['role'] == 'reference':
                path = OUT / name
                audio[path.parent.name, path.stem] = wavfile.read(path)[1]
    lib = ctypes.CDLL(str(OUT / 'public-math/thresholds.dylib'))
    pointer = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
    lib.thresholds.argtypes = [ctypes.c_size_t, ctypes.c_int, ctypes.c_float, pointer, pointer]
    lib.inverse.argtypes = [ctypes.c_double, ctypes.c_double, pointer]
    spec = importlib.util.spec_from_file_location('relative_model_names', OUT.parent / 'threshold_arithmetic.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    models = [':'.join(pair) for pair in module.MODELS]
    cache = {}
    def inverse(case, probe, frame):
        key = case, probe, frame
        if key in cache:
            return cache[key]
        x, y = abs(audio[case, 'weak'][frame, 0]), abs(audio[case, probe][frame, 0])
        xl = (float(x) + float(np.nextafter(x, np.float32(0)))) * .5
        xh = (float(x) + float(np.nextafter(x, np.float32(np.inf)))) * .5
        yl = (float(y) + float(np.nextafter(y, np.float32(0)))) * .5
        yh = (float(y) + float(np.nextafter(y, np.float32(np.inf)))) * .5
        lo, hi = yl / xh, yh / xl
        row = {'case': case, 'probe': probe, 'frame': frame, 'gain_interval': [lo, hi]}
        if hi >= .999:
            row['status'] = 'Nearunity/uncompressed'
        else:
            words = np.empty(6, dtype=np.float64)
            lib.inverse(lo, hi, words)
            row.update(status='Compatible' if words[2] else 'No compatible public-pow word', compatible_words=int(words[2]),
                       nearest_gain_interval_error=float(words[3]))
            if words[2]:
                a, b = np.float32(words[0]), np.float32(words[1])
                real_lo = (float(a) + float(np.nextafter(a, np.float32(0)))) * .5
                real_hi = (float(b) + float(np.nextafter(b, np.float32(np.inf)))) * .5
                row['real_ratio_interval'] = [real_lo, real_hi]
        cache[key] = row
        return row
    threshold_rows, envelope_rows = [], []
    trace = {}
    target = {}
    for probe in ('keyA', 'keyB'):
        base = np.ascontiguousarray(audio['F0', probe], dtype=np.float64)
        for case in frozen['cases']:
            values = np.empty((len(base), 17), dtype=np.float64)
            lib.thresholds(len(base), case['event'], case['initial_fatness'], base, values)
            trace[case['name'], probe] = values
        target[probe] = trace['F100', probe][-1, 1:9].copy()
        for offset in frozen['threshold_points_after_Fatness_event']:
            frame = 192000 + offset
            step = inverse('F0_to100', probe, frame)
            static = inverse('F100', probe, frame)
            row = {'probe': probe, 'frame': frame, 'offset_after_Fatness_event': offset,
                   'step_inverse': step, 'static_inverse': static,
                   'fixed_formula_relative_threshold': {name: float(trace['F0_to100', probe][frame, k + 1] / target[probe][k]) for k, name in enumerate(models)}}
            if step.get('real_ratio_interval') and static.get('real_ratio_interval'):
                a, b = step['real_ratio_interval'];c, d = static['real_ratio_interval']
                row['conditional_relative_threshold_interval'] = [c / b, d / a]
            elif step['status'] == 'Nearunity/uncompressed' and static.get('real_ratio_interval'):
                row['conditional_relative_threshold_lower_bound'] = static['real_ratio_interval'][0]
            threshold_rows.append(row)
        for event in (240000, 264000):
            before = inverse('F100', probe, event - 1)
            for offset in frozen['envelope_points_after_each_key_event']:
                frame = event + offset
                current = inverse('F100', probe, frame)
                prediction = float(trace['F100', probe][frame, 0] / trace['F100', probe][event - 1, 0])
                row = {'probe': probe, 'frame': frame, 'key_event': event, 'offset_after_key_event': offset,
                       'before_inverse': before, 'current_inverse': current,
                       'accepted_fixed_relative_envelope_prediction': prediction}
                if before.get('real_ratio_interval') and current.get('real_ratio_interval'):
                    a, b = before['real_ratio_interval'];c, d = current['real_ratio_interval']
                    row['conditional_relative_envelope_interval'] = [c / b, d / a]
                envelope_rows.append(row)
    formulas = []
    for model in models:
        valid = [r for r in threshold_rows if 'conditional_relative_threshold_interval' in r]
        excess = [max(r['conditional_relative_threshold_interval'][0] - r['fixed_formula_relative_threshold'][model],
                      r['fixed_formula_relative_threshold'][model] - r['conditional_relative_threshold_interval'][1], 0.) for r in valid]
        formulas.append({'formula': model, 'two_sided_constraints': len(valid),
                         'inside_interval': sum(v == 0 for v in excess),
                         'maximum_absolute_interval_violation': max(excess) if excess else None})
    envelope_valid = [r for r in envelope_rows if 'conditional_relative_envelope_interval' in r]
    envelope_excess = [max(r['conditional_relative_envelope_interval'][0] - r['accepted_fixed_relative_envelope_prediction'],
                           r['accepted_fixed_relative_envelope_prediction'] - r['conditional_relative_envelope_interval'][1], 0.) for r in envelope_valid]
    key_agreement = []
    for a in [r for r in threshold_rows if r['probe'] == 'keyA']:
        b = next(r for r in threshold_rows if r['probe'] == 'keyB' and r['frame'] == a['frame'])
        if a.get('conditional_relative_threshold_interval') and b.get('conditional_relative_threshold_interval'):
            al, ah = a['conditional_relative_threshold_interval'];bl, bh = b['conditional_relative_threshold_interval']
            key_agreement.append({'frame': a['frame'], 'common_relative_threshold_interval': [max(al, bl), min(ah, bh)],
                                  'intervals_overlap': max(al, bl) <= min(ah, bh)})
    declaration = json.loads(before_path.read_text())
    assert all(sha(name) == expected for name, expected in declaration['files'].items())
    value = {
        'declaration_sha256': sha(before_path), 'relative_threshold_constraints': threshold_rows,
        'relative_threshold_formula_summary': formulas, 'cross_key_threshold_agreement': key_agreement,
        'relative_envelope_constraints': envelope_rows,
        'relative_envelope_summary': {'two_sided_constraints': len(envelope_valid),
                                      'accepted_prediction_inside_interval': sum(x == 0 for x in envelope_excess),
                                      'maximum_absolute_interval_violation': max(envelope_excess) if envelope_excess else None},
        'unique_inverse_queries': len(cache),
        'incompatible_public_pow_queries': sum(r.get('compatible_words') == 0 for r in cache.values()),
        'no_fit_no_candidate': True,
        'limits': declaration['assumptions'],
    }
    dump(OUT / 'RELATIVE-COORDINATES-RESULTS.json', value)
    print(json.dumps({'threshold_formulas': formulas, 'envelope': value['relative_envelope_summary'],
                      'cross_key_agreement': [sum(r['intervals_overlap'] for r in key_agreement), len(key_agreement)],
                      'incompatible_inverse_queries': value['incompatible_public_pow_queries']}, indent=2))


if __name__ == '__main__':
    main()
