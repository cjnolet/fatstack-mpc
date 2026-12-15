#!/usr/bin/env python3
"""No-fit test of the accepted limiter law without linear table interpolation.

Existing audio is selection data only. Never writes production DSP or artifacts.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import difflib
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import validate_idle_gate_regression_v5 as api


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dump(p, data):
    p.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def prepare():
    assert not (OUT / 'FROZEN-BEFORE.json').exists()
    source = ROOT / 'plugins/Fatstack/src/Fatstack.cpp'
    assert sha(source) == 'ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
    old = source.read_text()
    before = '''        const double position = argument * (tableSize / 8.0);
        const auto index = static_cast<size_t>(position);
        const double fraction = position - double(index);
        const double shaped = std::fma(fraction, tanhValues[index + 1] - tanhValues[index], tanhValues[index]);'''
    assert old.count(before) == 1
    new = old.replace(before, '        const double shaped = std::tanh(argument);')
    (OUT / 'H0.cpp').write_text(old)
    (OUT / 'H1.cpp').write_text(new)
    (OUT / 'H1.patch').write_text(''.join(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                                             fromfile='frozen207', tofile='private exact tanh')))
    records = json.loads((OUT.parent / 'stage-rounding/DATASETS.json').read_text())['records']
    dump(OUT / 'DATASETS.json', {'records': records})
    files = [Path(__file__), source, ROOT / 'plugins/Fatstack/src/FastApproxMath.h',
             Path(api.__file__), OUT / 'H0.cpp', OUT / 'H1.cpp', OUT / 'H1.patch', OUT / 'DATASETS.json']
    pinned = {str(p): sha(p) for p in files}
    for r in records:
        for k in ('plan', 'input', 'golden', 'reference'):
            p = r[k]
            if p is not None and p not in pinned:
                pinned[p] = sha(p)
    dump(OUT / 'FROZEN-BEFORE.json', {
        'before_any_new_candidate_output': True,
        'hypothesis': 'Replace only 4096-point linear tanh interpolation by double std::tanh in the already measured limiter law. All constants, upstream stages, gain, bounds, FMA, clocks, controls and states remain unchanged. No fit, normalization or alignment.',
        'prior_work': 'Earlier limiter algebraic isolation already used analytical tanh; this tests the numerical table approximation in the current joint exact-HP207 graph. It is not a new limiter-law fit.',
        'selection_scope': 'All 943 existing raw reference conditions; nine mapping and 104 static recordings are guards. Existing data cannot independently validate selection.',
        'gate': [
            'H0 must reproduce all 1056 frozen ARM golden outputs bitwise; H1 must be finite.',
            'At each corpus/rate audio mean RMSE must strictly decrease; no corpus/rate worst maximum increase over 1e-6FS; C0 static pass counts cannot decrease.',
            'All meaningful four-control and Color static-history windows must remain within 1e-6FS.',
            'Passing is selection only. Fresh frozen plugin/reference validation and real-time cost checks required before promotion.'
        ],
        'files': pinned,
    })
    print('Frozen one limiter approximation hypothesis / 1056 existing conditions.', flush=True)


def check():
    for p, expected in json.loads((OUT / 'FROZEN-BEFORE.json').read_text())['files'].items():
        assert sha(p) == expected, p


def metric(a, b):
    e = a.astype(np.float64) - b.astype(np.float64)
    return {'max_abs_error': float(np.max(abs(e))), 'rmse': float(np.sqrt(np.mean(e * e))),
            'passes_1e_minus6': bool(np.max(abs(e)) <= 1e-6),
            'different_float_words': int(np.count_nonzero(a.view(np.uint32) != b.view(np.uint32)))}


def evaluate():
    check()
    renderers = api.compile_models({k: OUT / (k + '.cpp') for k in ('H0', 'H1')}, OUT / 'native-build')
    dump(OUT / 'BUILD-FROZEN-BEFORE.json', {
        'before_any_new_candidate_output': True,
        'files': {str(p.relative_to(OUT)): sha(p) for p in (OUT / 'native-build').rglob('*') if p.is_file()}
    })
    records = json.loads((OUT / 'DATASETS.json').read_text())['records']
    static_audio = {}
    def one(r):
        sr, x = wavfile.read(r['input'])
        gr, golden = wavfile.read(r['golden'])
        assert sr == gr == r['rate']
        c = r['case']
        z = {k: api.render_audio(v, x, sr, r['block'], c['parameters'], c.get('events', []))
             for k, v in renderers.items()}
        assert z['H0'].tobytes() == golden.tobytes(), r['id']
        assert np.isfinite(z['H1']).all(), r['id']
        raw = None
        if r['reference'] is not None:
            rr, y = wavfile.read(r['reference'])
            assert rr == sr and y.shape == x.shape
            raw = {k: metric(a, y) for k, a in z.items()}
        if r['cohort'] in ('static72', 'color32'):
            # Keep only the predeclared matched-time windows, not full recordings.
            static_audio[r['id']] = [z['H1'][(4 + wait) * sr:(4 + wait) * sr + sr // 4].copy()
                                     for wait in (2, 10, 20)]
        p = c['parameters']
        return {'id': r['id'], 'cohort': r['cohort'], 'rate': sr, 'case': c['name'],
                'probe': r['probe'], 'silence': not bool(np.any(x)),
                'C0_static': not c.get('events') and p['Color'] == 0,
                'H1_sha256': hashlib.sha256(z['H1'].tobytes()).hexdigest(),
                'H1_vs_H0': metric(z['H1'], z['H0']), 'reference': raw}
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(one, records))
    summaries, gates = [], []
    for corpus in ('legacy616', 'v6fresh243', 'v7ref84'):
        for rate in (44100, 48000, 96000):
            rr = [r for r in rows if r['cohort'] == corpus and r['rate'] == rate and not r['silence']]
            stats = {k: {'mean_rmse': float(np.mean([r['reference'][k]['rmse'] for r in rr])),
                         'worst_max': max(r['reference'][k]['max_abs_error'] for r in rr),
                         'passes_1e_minus6': sum(r['reference'][k]['passes_1e_minus6'] for r in rr),
                         'C0_static_passes': sum(r['reference'][k]['passes_1e_minus6'] for r in rr if r['C0_static'])}
                     for k in ('H0', 'H1')}
            checks = [stats['H1']['mean_rmse'] < stats['H0']['mean_rmse'],
                      stats['H1']['worst_max'] <= stats['H0']['worst_max'] + 1e-6,
                      stats['H1']['C0_static_passes'] >= stats['H0']['C0_static_passes']]
            gates.extend(checks)
            summaries.append({'cohort': corpus, 'rate': rate, 'audio_recordings': len(rr),
                              **stats, 'gates_mean_max_C0': checks})
    static = []
    for r in records:
        if r['cohort'] not in ('static72', 'color32') or r['history'] == 'static':
            continue
        cold = next(q for q in records if q['cohort'] == r['cohort'] and q['rate'] == r['rate']
                    and q['case']['name'] == r['cold_name'] and q['probe'] == r['probe'])
        for index, wait in enumerate((2, 10, 20)):
            static.append({'id': r['id'], 'wait_seconds': wait,
                           **metric(static_audio[r['id']][index], static_audio[cold['id']][index])})
    assert len(static) == 234
    gates.append(all(r['passes_1e_minus6'] for r in static))
    check()
    report = {'decision': 'PROMISING_SELECTION_ONLY' if all(gates) else 'REJECT_NO_PROMOTION',
              'all1056_H0_golden_exact': True, 'all_H1_finite': True,
              'summary': summaries, 'static_windows': static,
              'all_per_case': rows, 'production_source_unchanged': True,
              'limits': 'Existing selection data only. Does not establish exactness or separately identify proprietary limiter arithmetic.'}
    dump(OUT / 'RESULTS.json', report)
    print(json.dumps({k: report[k] for k in ('decision', 'summary')}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('prepare', 'evaluate'))
    globals()[parser.parse_args().stage]()
