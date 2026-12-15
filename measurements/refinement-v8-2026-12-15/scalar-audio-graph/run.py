#!/usr/bin/env python3
"""One measured-rate reduction-first float audio graph; detector unchanged."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse
import difflib
import hashlib
import json
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
STAGE = OUT.parent / 'stage-rounding'
WITNESS = OUT.parent / 'precision-witness'
BASE = ROOT / 'measurements/refinement-v7-2026-12-15/candidate/Fatstack-v027.cpp'
BASE_SHA = 'ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
sys.path.insert(0, str(ROOT / 'tools'))
import validate_idle_gate_regression_v5 as api


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def prepare():
    assert not (OUT / 'FROZEN-BEFORE.json').exists()
    assert sha(BASE) == BASE_SHA
    original = BASE.read_text()
    helper = '''// Measured audio boundaries use float graph samples. Saturate only at
// these boundaries for finite values outside float range. A double product
// of two float operands is exact, so its final cast gives the same normal
// rounding as one float multiply without overflowing first at extreme input.
float measuredAudioFloat(double value) {
    const double maximum = std::numeric_limits<float>::max();
    return static_cast<float>(std::clamp(value, -maximum, maximum));
}

'''
    anchor = 'struct Tables {'
    assert original.count(anchor) == 1
    candidate = original.replace(anchor, helper + anchor)
    before = '''                for(int ch=0;ch<2;++ch)
                    b[ch][n]=compAwake?a[ch][n]*linear*reduction*p[n].fatGain/limiterUnityGain:a[ch][n];'''
    after = '''                for(int ch=0;ch<2;++ch) {
                    if(compAwake && identifiedHpPair) {
                        const float input=measuredAudioFloat(a[ch][n]);
                        const float reduced=measuredAudioFloat(double(input)*static_cast<float>(reduction));
                        b[ch][n]=measuredAudioFloat(double(reduced)*static_cast<float>(p[n].rawMakeup));
                    } else {
                        b[ch][n]=compAwake?a[ch][n]*linear*reduction*p[n].fatGain/limiterUnityGain:a[ch][n];
                    }
                }'''
    assert candidate.count(before) == 1
    candidate = candidate.replace(before, after)
    limit_before = '''            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)
                b[ch][n]=limitAwake?tables.limit(a[ch][n]*limiterUnityGain,p[n].knee):a[ch][n];'''
    limit_after = '''            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                if(limitAwake && identifiedHpPair) {
                    const float input=measuredAudioFloat(a[ch][n]);
                    const float driven=measuredAudioFloat(double(input)*static_cast<float>(limiterInputGain));
                    b[ch][n]=static_cast<float>(tables.limit(double(driven)*ceiling,p[n].knee));
                } else {
                    b[ch][n]=limitAwake?tables.limit(a[ch][n]*limiterUnityGain,p[n].knee):a[ch][n];
                }
            }'''
    assert candidate.count(limit_before) == 1
    candidate = candidate.replace(limit_before, limit_after)
    assert candidate.replace(limit_after, limit_before).replace(after, before).replace(helper, '') == original
    (OUT / 'H0.cpp').write_text(original)
    (OUT / 'H1.cpp').write_text(candidate)
    (OUT / 'H1.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True), candidate.splitlines(True),
        fromfile='canonical207 H0', tofile='private measured-rate scalar-audio H1')))
    (OUT / 'DATASETS.json').write_bytes((STAGE / 'DATASETS.json').read_bytes())
    records = json.loads((OUT / 'DATASETS.json').read_text())['records']
    assert len(records) == 1056
    evidence_paths = [
        WITNESS / 'run.py', WITNESS / 'scalar_constraints.cpp', WITNESS / 'FastApproxMath.h',
        WITNESS / 'FROZEN-BEFORE.json', WITNESS / 'RESULTS.json', WITNESS / 'CONSTRAINTS.json',
        WITNESS / 'RENDER-PROVENANCE.json', WITNESS / 'PUBLIC-MAKEUP-PREDICTIONS.json',
        WITNESS / 'audit.py', WITNESS / 'FINAL-AUDIT.json',
        WITNESS / 'check_owned_hp_baseline.py', WITNESS / 'OWNED-HP-F0-BEFORE.json', WITNESS / 'OWNED-HP-F0-RESULTS.json',
        WITNESS / 'plan-fatstack.json', WITNESS / 'plan-reference.json',
    ]
    evidence_paths += [WITNESS / 'post-primary/reduction-first' / name for name in
        ['run.py', 'reduction_first.cpp', 'HYPOTHESIS-BEFORE.json', 'BUILD.json', 'RESULTS.json', 'CONSTRAINTS.json', 'SELF-CHECK.json']]
    for probe in ['w9', 'w11', 'w13']:
        evidence_paths.append(WITNESS / 'input-96000' / (probe + '.wav'))
        for role in ['reference', 'fatstack']:
            evidence_paths.append(WITNESS / 'renders' / role / 'F0' / (probe + '.wav'))
    dump(OUT / 'EVIDENCE.json', {'files': {str(p): sha(p) for p in evidence_paths},
        'interpretation': 'Known-data H4 reduction-first common-word constraints and F0 split-float witness. Conditional coordinates do not reveal an observed reference internal state.',
        'limitations': 'Quiet 96k evidence motivates audio order only. No detector, threshold, attack, coefficient or scalar fitting is authorized by this evidence.'})
    declaration = {
        'scope': 'ONE new private scalar-audio graph on canonical H0. Existing data are selection only. Prepared and built before any native audio; stop for parent source/plan review.',
        'measured_rate_gate': 'All new audio expressions apply only when identifiedHpPair!=0 (44.1/48/96k). The original fallback expressions are literally retained for other rates and sleeping/bypass branches.',
        'audio_changes': [
            'Compressor input X rounds through float; float X times float reduction rounds float; result times float rawMakeup rounds float.',
            'Limiter input times float 1.011566162109375 rounds float. Existing Tables::limit receives double(driven)*ceiling in its original output coordinates.',
            'Existing limiter result rounds through float before independent Output trim; Tables::limit itself is unchanged.'
        ],
        'extreme_finite_policy': 'At measured compressor and limiter scalar boundaries only, clamp finite double to +/-float max before float conversion. Float-operand products use exact double product then clamped float conversion: identical normal scalar rounding, declared saturation outside float range. Existing raw nonfinite-input sanitization remains unchanged; no new NaN rule or unrelated protection.',
        'unchanged': ['All Color source bytes, internal state, coefficients, targets, controls and clocks.',
            'Every threshold/detector/envelope/reduction calculation and linearGain calibration.',
            'Every parameter map, idle-gate rule, output trim and Tables::limit law.'],
        'prohibited': 'No fitting/retuning, endpoint accumulation, prior-control target modifier, LUT/history correction, reserved .067 scoring, new reference recording, product/source/Git/device mutation.',
        'broad_gate': [
            'All 1056 whole H0 native recordings must reproduce prior ARM golden bytes exactly; all H1 samples finite.',
            'At each rate in each of legacy616/v6fresh243/v7ref84, audio-only mean full raw RMS must strictly improve H0.',
            'No corpus/rate worst full raw maximum may grow by >1e-6 FS; static C0 full raw 1e-6 pass count may not decrease.',
            'All 162 meaningful four-control plus 72 meaningful Color matched-time windows must stay within 1e-6 FS of H1 own cold/static history.'
        ],
        'witness_gate': 'On three complete 96k F0 precision witnesses, H0 must reproduce actual FATSTACK bytes; H1 left channel must equal all 288051 reference float words. Report stereo and left raw differences without alignment, normalization or gain fit.',
        'reporting': 'Retain every per-case/rate/cohort raw max/RMS regression and raw 1e-6 pass/fail, including startup/events/tails. No source adjustment after any scores.',
        'safety_followup': 'After source review, sanitizer and extreme finite/nonfinite-input checks at measured and fallback rates. Verify no measuredAudioFloat change to normal/subnormal multiplication and literal fallback output equality.',
        'decision': 'Any failed broad/witness/safety gate rejects promotion. Passing reused data remains selection only; independently frozen new full-plugin validation and artifact checks required before any promotion.',
        'sources': {'H0.cpp': sha(OUT / 'H0.cpp'), 'H1.cpp': sha(OUT / 'H1.cpp')},
        'cases': 1056,
    }
    dump(OUT / 'DECLARATION.json', declaration)
    sdk = OUT / 'sdk'
    sdk.mkdir()
    for p in (STAGE / 'sdk').iterdir():
        if p.is_file():
            (sdk / p.name).write_bytes(p.read_bytes())
    (OUT / 'FastApproxMath.h').write_bytes((STAGE / 'FastApproxMath.h').read_bytes())
    assert sha(OUT / 'FastApproxMath.h') == '045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4'
    files = {str(p): sha(p) for p in evidence_paths}
    for r in records:
        for key in ['plan', 'input', 'golden', 'reference']:
            if r[key] is not None and r[key] not in files:
                files[r[key]] = sha(r[key])
    for p in [BASE, Path(__file__), Path(api.__file__), STAGE / 'DATASETS.json', OUT / 'H0.cpp', OUT / 'H1.cpp',
              OUT / 'H1.patch', OUT / 'EVIDENCE.json', OUT / 'DECLARATION.json', OUT / 'DATASETS.json',
              OUT / 'FastApproxMath.h', *list(sdk.iterdir())]:
        files[str(p)] = sha(p)
    flags = ['clang++', '-std=c++17', '-O3', '-shared', '-dynamiclib', '-fvisibility=hidden',
             '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1']
    builds = {}
    for model in ['H0', 'H1']:
        d = OUT / 'native-build' / model
        d.mkdir(parents=True)
        (d / 'model.cpp').write_bytes((OUT / (model + '.cpp')).read_bytes())
        (d / 'FastApproxMath.h').write_bytes((OUT / 'FastApproxMath.h').read_bytes())
        (d / 'bridge.cpp').write_text(api.BRIDGE)
        command = flags + ['-I' + str(sdk), str(d / 'bridge.cpp'), '-o', str(d / 'render.dylib')]
        result = subprocess.run(command, capture_output=True, text=True)
        (d / 'compile.log').write_text(result.stdout + result.stderr)
        assert result.returncode == 0, result.stderr
        builds[model] = {'command': command, 'files': {str(p): sha(p) for p in d.iterdir() if p.is_file()}}
        files.update(builds[model]['files'])
    dump(OUT / 'BUILD-FROZEN-BEFORE.json', {'before_any_native_audio': True, 'builds': builds})
    files[str(OUT / 'BUILD-FROZEN-BEFORE.json')] = sha(OUT / 'BUILD-FROZEN-BEFORE.json')
    dump(OUT / 'FROZEN-BEFORE.json', {'before_any_native_audio': True, 'files': files, 'flags': flags,
        'compiler_version': subprocess.check_output(['clang++', '--version'], text=True)})
    print('Prepared, built and frozen one scalar graph; no native output. Stop for source/plan review.', flush=True)


def check():
    lock = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    for path, expected in lock['files'].items():
        assert sha(path) == expected, path
    return lock


def metric(a, b):
    error = a.astype(float) - b.astype(float)
    maximum = float(np.max(abs(error)))
    return {'max_abs_error': maximum, 'rmse': float(np.sqrt(np.mean(error * error))),
        'passes_1e_minus6': maximum <= 1e-6, 'exact': a.tobytes() == b.tobytes(),
        'different_float_words': int(np.count_nonzero(a.view(np.uint32) != b.view(np.uint32))), 'samples': int(a.size)}


def witness():
    check()
    assert not (OUT / 'WITNESS-RESULTS.json').exists()
    case = json.loads((WITNESS / 'plan-fatstack.json').read_text())['cases'][0]
    assert case['name'] == 'F0'
    renderers = {m: api.NativeRenderer(OUT / 'native-build' / m / 'render.dylib') for m in ['H0', 'H1']}
    rows = []
    for probe in ['w9', 'w11', 'w13']:
        rate, x = wavfile.read(WITNESS / 'input-96000' / (probe + '.wav'))
        sr, gold = wavfile.read(WITNESS / 'renders/fatstack/F0' / (probe + '.wav'))
        rr, reference = wavfile.read(WITNESS / 'renders/reference/F0' / (probe + '.wav'))
        assert rate == sr == rr == 96000
        rendered = {m: api.render_audio(r, x, rate, 64, case['parameters'], []) for m, r in renderers.items()}
        assert rendered['H0'].tobytes() == gold.tobytes(), probe
        assert np.isfinite(rendered['H1']).all(), probe
        rows.append({'probe': probe, 'H0_actual_FATSTACK_exact': True,
            'reference_stereo': {m: metric(y, reference) for m, y in rendered.items()},
            'reference_left': {m: metric(y[:, 0].copy(), reference[:, 0].copy()) for m, y in rendered.items()}})
    exact = all(r['reference_left']['H1']['exact'] for r in rows)
    check()
    dump(OUT / 'WITNESS-RESULTS.json', {'rows': rows, 'H1_all_288051_reference_left_words_exact': exact,
        'left_channel_words': sum(r['reference_left']['H1']['samples'] for r in rows),
        'no_new_audio_or_fit': True, 'scope': 'Known-data selection, not independent validation.'})
    print(json.dumps({'H1_all_288051_reference_left_words_exact': exact, 'rows': rows}, indent=2), flush=True)


def evaluate():
    check()
    records = json.loads((OUT / 'DATASETS.json').read_text())['records']
    renderers = {m: api.NativeRenderer(OUT / 'native-build' / m / 'render.dylib') for m in ['H0', 'H1']}
    dest = OUT / 'native-audio'
    dest.mkdir()
    completed = 0

    def one(record):
        nonlocal completed
        rate, x = wavfile.read(record['input'])
        sr, golden = wavfile.read(record['golden'])
        assert sr == rate == record['rate']
        case = record['case']
        audio = {m: api.render_audio(r, x, rate, record['block'], case['parameters'], case.get('events', [])) for m, r in renderers.items()}
        assert audio['H0'].tobytes() == golden.tobytes(), record['id']
        assert np.isfinite(audio['H1']).all(), record['id']
        path = dest / (record['id'] + '.f32')
        path.parent.mkdir(exist_ok=True)
        audio['H1'].tofile(path)
        errors = None
        if record['reference'] is not None:
            rr, reference = wavfile.read(record['reference'])
            assert rr == rate and reference.shape == golden.shape
            errors = {m: metric(y, reference) for m, y in audio.items()}
        row = {'id': record['id'], 'cohort': record['cohort'], 'rate': rate, 'case': case['name'],
            'group': record['group'], 'probe': record['probe'], 'silence': not bool(np.any(x)),
            'C0_static': not case.get('events') and case['parameters']['Color'] == 0,
            'H0_ARM_golden_exact': True, 'H1_sha256': sha(path), 'reference_errors': errors, 'H1_vs_H0': metric(audio['H1'], audio['H0'])}
        if errors is not None:
            row['max_regression'] = errors['H1']['max_abs_error'] - errors['H0']['max_abs_error']
            row['rmse_regression'] = errors['H1']['rmse'] - errors['H0']['rmse']
        completed += 1
        if completed % 100 == 0:
            print('Scalar graph cases completed', completed, flush=True)
        return row

    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(one, records))
    check()
    dump(OUT / 'NATIVE-RESULTS.json', {'all1056_H0_goldens_exact': True, 'all_H1_finite': True, 'rows': rows})


def summarize():
    check()
    rows = json.loads((OUT / 'NATIVE-RESULTS.json').read_text())['rows']
    records = json.loads((OUT / 'DATASETS.json').read_text())['records']
    summary, gates = [], []
    for corpus in ['legacy616', 'v6fresh243', 'v7ref84']:
        for rate in [44100, 48000, 96000]:
            selected = [r for r in rows if r['cohort'] == corpus and r['rate'] == rate and not r['silence']]
            stats = {m: {'mean_rmse': float(np.mean([r['reference_errors'][m]['rmse'] for r in selected])),
                'worst_max': max(r['reference_errors'][m]['max_abs_error'] for r in selected),
                'passes_1e_minus6': sum(r['reference_errors'][m]['passes_1e_minus6'] for r in selected),
                'C0_static_passes': sum(r['reference_errors'][m]['passes_1e_minus6'] for r in selected if r['C0_static'])} for m in ['H0', 'H1']}
            checks = [stats['H1']['mean_rmse'] < stats['H0']['mean_rmse'],
                stats['H1']['worst_max'] <= stats['H0']['worst_max'] + 1e-6,
                stats['H1']['C0_static_passes'] >= stats['H0']['C0_static_passes']]
            gates.extend(checks)
            summary.append({'cohort': corpus, 'rate': rate, 'audio_recordings': len(selected), 'models': stats,
                'gates_mean_max_C0': checks, 'RMS_improved_vs_H0': sum(r['rmse_regression'] < 0 for r in selected),
                'RMS_regressed_vs_H0': sum(r['rmse_regression'] > 0 for r in selected),
                'max_regressed_vs_H0': sum(r['max_regression'] > 0 for r in selected),
                'max_regressed_over1e_minus6_vs_H0': sum(r['max_regression'] > 1e-6 for r in selected)})
    windows = []
    for record in records:
        if record['cohort'] not in ['static72', 'color32'] or record['history'] == 'static':
            continue
        cold = next(q for q in records if q['cohort'] == record['cohort'] and q['rate'] == record['rate'] and q['probe'] == record['probe'] and q['case']['name'] == record['cold_name'])
        a = np.fromfile(OUT / 'native-audio' / (record['id'] + '.f32'), np.float32).reshape((-1, 2))
        b = np.fromfile(OUT / 'native-audio' / (cold['id'] + '.f32'), np.float32).reshape((-1, 2))
        for wait in [2, 10, 20]:
            start = (4 + wait) * record['rate']
            end = start + record['rate'] // 4
            windows.append({'id': record['id'], 'cold_id': cold['id'], 'cohort': record['cohort'], 'case': record['case']['name'],
                'rate': record['rate'], 'probe': record['probe'], 'wait_seconds': wait, **metric(a[start:end], b[start:end])})
    assert sum(w['cohort'] == 'static72' for w in windows) == 162
    assert sum(w['cohort'] == 'color32' for w in windows) == 72
    static_pass = all(w['passes_1e_minus6'] for w in windows)
    gates.append(static_pass)
    witness_result = json.loads((OUT / 'WITNESS-RESULTS.json').read_text())
    gates.append(witness_result['H1_all_288051_reference_left_words_exact'])
    check()
    decision = 'PROMISING_OLD_DATA_SELECTION_REQUIRES_SAFETY_AND_FRESH_VALIDATION' if all(gates) else 'REJECT_NO_PROMOTION'
    dump(OUT / 'RESULTS.json', {'decision': decision, 'summary': summary, 'static_history_pass': static_pass,
        'static_worst_max': max(w['max_abs_error'] for w in windows), 'static_windows': windows,
        'all_per_case': 'NATIVE-RESULTS.json', 'witness_results_sha256': sha(OUT / 'WITNESS-RESULTS.json'),
        'all1056_H0_goldens_exact': True, 'all_H1_finite': True, 'no_product_Git_device_or_new_reference_changes': True,
        'safety_or_fresh_validation_complete': False, 'scope': 'Existing selection data only; equality on the witness does not prove whole-plugin sample equality.'})
    print(json.dumps({'decision': decision, 'summary': summary, 'static_history_pass': static_pass,
        'static_worst_max': max(w['max_abs_error'] for w in windows)}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['prepare', 'witness', 'evaluate', 'summarize'])
    globals()[parser.parse_args().stage]()
