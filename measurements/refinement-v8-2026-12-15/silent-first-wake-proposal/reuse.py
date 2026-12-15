#!/usr/bin/env python3
"""Audit/reuse existing v6 first-wake audio; no new actual recordings."""
import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PRIOR = ROOT / 'measurements/refinement-v6-2026-12-15/color-history'
MODELS = OUT.parent / 'static-color-id/arithmetic-comparison'
DENSE = OUT.parent / 'dense-lf'
RATE = 96000
TIMELINES = {'short': 168000, 'long': 264000}


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as source:
        for block in iter(lambda: source.read(1024*1024), b''):
            digest.update(block)
    return digest.hexdigest()


def dump(path, value):
    assert not path.exists(), path
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def cases():
    rows = []
    for timeline, onset in TIMELINES.items():
        plan = json.loads((PRIOR / f'plan-{timeline}.json').read_text())
        for name in ['C0_noop_p0', 'static_noop_p0']:
            case = next(case for case in plan['cases'] if case['name'] == name)
            parameters = {'Output': .8, 'Fatness': 0., 'Color': case['parameters']['1'], 'Gain': .5}
            events = [{'frame': event['frame'], 'parameters': {{'0': 'Fatness', '1': 'Color', '2': 'Gain'}[key]: value for key, value in event['parameters'].items()}} for event in case['events']]
            for family in ['never_active', 'active_gap', 'continuous']:
                for probe in ['pulse', 'no-pulse']:
                    filename = family+'-'+probe+'.wav'
                    rows.append({'id': f'{timeline}-{name}-{family}-{probe}', 'timeline': timeline, 'onset': onset,
                                 'case': case, 'color': case['parameters']['1'], 'family': family, 'probe': probe,
                                 'parameters': parameters, 'events': events,
                                 'input': str(PRIOR / f'input-{timeline}' / filename),
                                 'reference': str(PRIOR / f'reference-{timeline}' / name / filename),
                                 'manifest': str(PRIOR / f'reference-{timeline}' / name / 'manifest.json')})
    return rows


def audit_inputs():
    roots = [ROOT / f'measurements/refinement-v{v}-2026-12-15' for v in [4, 5, 6, 7]]
    paths = sorted({path for root in roots for path in root.rglob('*.wav')
                    if any('input' in part.lower() or part == 'schedule' for part in path.relative_to(root).parts[:-1])})
    rows = []
    for path in paths:
        rate, data = wavfile.read(path, mmap=True)
        hot = np.flatnonzero(np.any(data != 0, axis=1) if data.ndim == 2 else data != 0)
        first = int(hot[0]) if len(hot) else None
        rows.append({'file': str(path), 'sha256': sha(path), 'rate': rate, 'frames': len(data),
                     'first_nonzero_frame': first, 'first_nonzero_seconds': None if first is None else first/rate})
    dump(OUT / 'INPUT-PREFIX-AUDIT.json', {
        'scope': 'Read-only scan of v4-v7 WAV files under input-named directories (including generated/copy input paths) or schedule. Does not claim every possible nonstandard fixture directory was enumerated; source/declaration review covers relevant Color studies separately. All-zero files are controls, not later first-wake probes.',
        'input_files_scanned': len(rows), 'all_zero_files': sum(row['first_nonzero_frame'] is None for row in rows),
        'nonzero_files_with_at_least8s_initial_silence': [row for row in rows if row['first_nonzero_seconds'] is not None and row['first_nonzero_seconds'] >= 8],
        'at_least_quarter_second_initial_silence': [row for row in rows if row['first_nonzero_seconds'] is not None and row['first_nonzero_seconds'] >= .25],
        'rows': rows})


def prepare():
    audit_inputs()
    rows = cases()
    old_lock = json.loads((PRIOR / 'frozen-before.json').read_text())
    old_render = json.loads((PRIOR / 'render-provenance.json').read_text())
    for row in rows:
        source = Path(row['input'])
        assert sha(source) == old_lock['input_files'][str(source.relative_to(PRIOR))]
        assert sha(Path(row['reference'])) == old_render['outputs'][str(Path(row['reference']).relative_to(PRIOR))]
        manifest = json.loads(Path(row['manifest']).read_text())
        assert manifest['sample_rate'] == RATE and manifest['buffer_size'] == 128 and manifest['warmup_cycles'] == 0
        assert manifest['normalized_parameters'] == row['case']['parameters']
        assert manifest['automation_events'] == row['case']['events']
        assert all(event['parameters'] == {'0': 0.} for event in row['case']['events'])
        if row['family'] == 'never_active':
            _, data = wavfile.read(source)
            assert np.all(data[:row['onset']] == 0)
    dump(OUT / 'CASES.json', {'scope': 'Existing reference selection: two waits, C0/static .04, matched phase0 F0 no-ops, three input histories, pulse/no-pulse pairs.', 'rows': rows})
    dump(OUT / 'DECLARATION.json', {
        'scope': 'Existing-data reuse/prior audit only. No new actual reference/baseline recordings, input generation, candidate source, coefficient target, LUT, endpoint rule, or device/Git operation.',
        'prior_findings': 'v6/color-history contains genuine never-active fixedC.04/96k at1.75/2.75s; no earlier audio/warmup. Static Color remains .04 throughout, with only Fatness0 no-ops. Thus silent-first wake has a partial precedent. v7/first-color-wake starts right audio atframe0 and does not cover it.',
        'prior_native_search': 'The v6 driver/render/report performs reference-history comparisons only. Text/source search found no earlier H0/H1/OLD-RAMP native scoring of these exact never_active inputs; source models already remain frozen and rejected where applicable.',
        'native_mechanisms': ['H0 frozen207', 'H1 rejected float target/double state/absolute interpolation', 'OLD-RAMP rejected float target/float state/accumulation'],
        'cases': 24, 'native_outputs': 72, 'actual_new_outputs': 0,
        'primary': 'Complete raw stereo model/reference scores at original positions and levels, including silence/noise/startup. No gain fit, alignment, shift, startup deletion, or normalization.',
        'diagnostic_windows': ['first128 afterpulse', 'first4096 afterpulse', 'clean32768 afterpulse', 'following32768 noise'],
        'transfer_diagnostic': 'For never_active/active_gap only, subtract each separately recorded no-pulse output from pulse output as a labeled diagnostic; take the32768-frame clean tail and direct complex Fourier sums at the same28 dense frequencies. Divide C.04/C0 per channel; apply the unchanged dense generic stable fit and covariance. C0 is independently rounded and paired subtraction does not establish exact internal nodes/words. Compare descriptive sums to existing audio-at0 dense fits, with input/history/state differences explicit.',
        'fit_bounds_and_method': 'Exactly reuse frozen dense-lf/analysis.py fit(), including 5..300Hz and all other unchanged bounds/tolerances. No bandwidth fit or quantization.',
        'limitations': 'Short paired impulse-derived transfer cannot establish target calculation or remove unknown finite-state/host-split effects. These are existing-data mechanism diagnostics, not fresh model validation.'})
    files = [Path(__file__), OUT/'INPUT-PREFIX-AUDIT.json', OUT/'CASES.json', OUT/'DECLARATION.json',
             PRIOR/'README.md', PRIOR/'run.py', PRIOR/'results.json', PRIOR/'summary.json', PRIOR/'frozen-before.json', PRIOR/'render-provenance.json',
             ROOT/'tools/validate_idle_gate_regression_v5.py', ROOT/'tools/render_candidate_matrix.py',
             DENSE/'analysis.py', DENSE/'run.py', DENSE/'TRANSFER-ID.json', DENSE/'TOOLCHAIN.json',
             MODELS/'FROZEN-BEFORE.json']
    files += [Path(row[key]) for row in rows for key in ['input', 'reference', 'manifest']]
    files += [PRIOR/f'plan-{timeline}.json' for timeline in TIMELINES]
    files += [path for folder in [MODELS/'sdk']+[MODELS/'native-build'/name for name in ['H0', 'H1', 'OLD-RAMP']] for path in folder.rglob('*') if path.is_file()]
    dump(OUT/'FROZEN-BEFORE.json', {'status': 'BEFORE_ANY_NEW_NATIVE_DIAGNOSTIC_OUTPUT', 'files': {str(path): sha(path) for path in sorted(set(files))}})
    print('Frozen72 unchanged native diagnostics against24 existing reference recordings; no new actual audio.')


def check():
    lock = json.loads((OUT/'FROZEN-BEFORE.json').read_text())
    for filename, expected in lock['files'].items():
        assert sha(filename) == expected, filename


def evaluate():
    check()
    sys.path.insert(0, str(ROOT/'tools'))
    sys.path.insert(0, str(DENSE))
    api = module('reused_frozen_native_api', ROOT/'tools/validate_idle_gate_regression_v5.py')
    fixed = module('reused_dense_analysis', DENSE/'analysis.py')
    destination = OUT/'native-audio'
    destination.mkdir()
    renderers = {name: api.NativeRenderer(MODELS/'native-build'/name/'render.dylib') for name in ['H0', 'H1', 'OLD-RAMP']}
    outputs = {}
    rows = []
    for row in cases():
        rate, data = wavfile.read(row['input'])
        _, reference = wavfile.read(row['reference'])
        assert rate == RATE
        outputs['reference', row['id']] = reference
        record = {key: row[key] for key in ['id', 'timeline', 'onset', 'color', 'family', 'probe']}
        record['models'] = {}
        for name, renderer in renderers.items():
            audio = api.render_audio(renderer, data, RATE, 128, row['parameters'], row['events'])
            assert np.isfinite(audio).all()
            path = destination/(name+'-'+row['id']+'.f32')
            audio.tofile(path)
            outputs[name, row['id']] = audio
            onset = row['onset']
            record['models'][name] = {'complete_raw': fixed.metric(audio, reference), 'file': str(path.relative_to(OUT)), 'sha256': sha(path),
                'diagnostic_windows': {label: fixed.metric(audio[start:end], reference[start:end]) for label, start, end in [
                    ('first128', onset, onset+128), ('first4096', onset, onset+4096),
                    ('clean32768', onset, onset+32768), ('following_noise32768', onset+32768, onset+65536)]}}
        rows.append(record)
    transfer = []
    frequencies = fixed.FREQ
    rotation = np.exp(-2j*np.pi*np.outer(frequencies, np.arange(32768))/RATE)
    for timeline, onset in TIMELINES.items():
        for family in ['never_active', 'active_gap']:
            for product in ['reference', 'H0', 'H1', 'OLD-RAMP']:
                responses = {}
                for color, cname in [(0., 'C0_noop_p0'), (.04, 'static_noop_p0')]:
                    pulse = outputs[product, f'{timeline}-{cname}-{family}-pulse']
                    no_pulse = outputs[product, f'{timeline}-{cname}-{family}-no-pulse']
                    differential = pulse[onset:onset+32768].astype(float)-no_pulse[onset:onset+32768].astype(float)
                    responses[color] = rotation@differential
                relative = responses[.04]/responses[0.]
                for channel in [0, 1]:
                    _, fitted = fixed.fit(.04, relative[:, channel], RATE)
                    c = np.array(fitted['coefficients'])
                    transfer.append({'product': product, 'timeline': timeline, 'family': family, 'channel': channel,
                                     'relative_transfer': fixed.complex_rows(relative[:, channel]), 'descriptive_fit': fitted,
                                     'DC_denominator_divided_by_2_minus24': float((1+c[3]+c[4])/2**-24),
                                     'DC_numerator_divided_by_2_minus24': float(sum(c[:3])/2**-24)})
    check()
    dump(OUT/'RESULTS.json', {'scope': 'Existing reference/native complete raw scoring and conditional paired-tail transfer fits; no fresh actual recording or target-law selection.',
         'rows': rows, 'transfer_diagnostics': transfer, 'actual_new_outputs': 0, 'native_outputs': 72,
         'all_frozen_dependencies_unchanged': True, 'reserved_outputs': 0})
    for name in ['H0', 'H1', 'OLD-RAMP']:
        for family in ['never_active', 'active_gap', 'continuous']:
            selected = [row['models'][name]['complete_raw'] for row in rows if row['family'] == family]
            print({'model': name, 'family': family, 'mean_raw_rms': float(np.mean([row['rmse'] for row in selected])), 'worst_raw_max': max(row['max_abs_error'] for row in selected)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['prepare', 'evaluate'])
    arguments = parser.parse_args()
    globals()[arguments.stage]()
