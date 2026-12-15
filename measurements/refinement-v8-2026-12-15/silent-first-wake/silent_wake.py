#!/usr/bin/env python3
"""Fixed C0/.11 after eight seconds before first audio; sixteen actual outputs."""
import argparse
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
DENSE = OUT.parent / 'dense-lf'
sys.path.insert(0, str(DENSE))
import analysis as fixed
import run as original

RATES = [48000, 96000]
COLORS = [0., .11]
MODELS = OUT.parent / 'static-color-id/arithmetic-comparison'


def dump(path, value):
    assert not path.exists(), path
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def plan(product):
    return {'cases': [{'name': original.case_name(color), 'parameters':
                      ({'0': 0., '1': color, '2': .5} if product == 'reference' else
                       {'Output': .8, 'Fatness': 0., 'Color': color, 'Gain': .5}), 'events': []} for color in COLORS]}


def load(product, rate, color, level):
    path = OUT / 'renders' / product / str(rate) / original.case_name(color) / (level+'.wav')
    sr, data = wavfile.read(path)
    assert sr == rate and data.dtype == np.float32 and data.shape == (30*rate, 2)
    assert np.isfinite(data).all()
    return data


def prepare():
    assert not (OUT/'FROZEN-BEFORE.json').exists()
    original.check()
    operands = []
    for rate in RATES:
        assert (8*rate) % 128 == (8*rate) % 32 == 0
        folder = OUT/'inputs'/str(rate)
        folder.mkdir(parents=True)
        for level in ['full', 'half']:
            source = DENSE/'inputs/dense'/str(rate)/(level+'.wav')
            sr, live = wavfile.read(source)
            assert sr == rate and live.shape == (22*rate, 2)
            audio = np.vstack((np.zeros((8*rate, 2), np.float32), live))
            assert np.all(audio[:8*rate].view(np.uint32) == 0)
            assert audio[8*rate:].tobytes() == live.tobytes()
            path = folder/(level+'.wav')
            wavfile.write(path, rate, audio)
            operands += [source, path]
        for product in ['reference', 'fatstack']:
            for color in COLORS:
                folder = DENSE/'renders'/product/f'dense-{rate}'/original.case_name(color)
                operands += [folder/'manifest.json', folder/'full.wav', folder/'half.wav']
    for product in ['reference', 'fatstack']:
        dump(OUT/f'plan-{product}.json', plan(product))
    dump(OUT/'DECLARATION.json', {
        'scope': 'Approved sixteen-output silent-first observational extension. No new target model, coefficient law, LUT, endpoint policy, previous-knob modifier, production source or deployment.',
        'rates': RATES, 'block': 128, 'warmup_cycles': 0, 'colors': COLORS,
        'parameters': 'Fixed fromtime0: F0, normalizedGain.5, Color0/.11; baselineOutput.8 anchored0dB; no events.',
        'input': 'Exactly8s stereo positive digitalzero then exact22s live bytes from frozen dense input. Full/half suffixes unchanged;8s divisibleby128and32 atbothrates. No rightguard or any audio before8s.',
        'actual_outputs': 16, 'products': ['public reference', 'unchanged actual FATSTACK0.2.7'], 'reserved_outputs': 0,
        'primary': 'Complete raw30-second baseline/reference stereo scores including prefix, firstwake, every residual and tail, same original positions/levels. No alignment, normalization, fitted gain, shift or deletion.',
        'history_intervention_diagnostic': 'Separately compare planned live suffix at8..30s against already pinned immediate-audio0..22s output within each product. Known input-onset correspondence is a declared history intervention, not fitted alignment of accuracy scores. Compare C0 controls and Color/C0 transfer jointly; do not claim intended targets or exact internal nodes.',
        'diagnostics': 'Prefix floor; complete and live full-vs2*half; first128/first4096 afteronset; same relative2-4/10-12/14-22s dense windows, peaks and64frame activity; per-tone transfer and full five-coefficient covariance; six correlated time/channel fits, cancellation sums/lattice offsets; no unique word assumption. All failed gates preserved.',
        'fit_method': 'Reuse unchanged frozen dense analysis.fit, bounds/tolerances and frequencies. Primary fit: left/full atlive14-22s (absolute22-30s); otherchannel/time/half held out from thatfit. Effective relative transfer only;DC extrapolated.',
        'native_predictions': 'Before new actual outputs, reuse exact frozen H0/H1/OLD-RAMP libraries for8conditions×3=24own-source mechanism predictions. No H2 or other candidate. Freeze audio hashes and preserve all errors. All8H0 outputs must byte-match the new actual baseline. RejectedH1/OLD-RAMP stay ineligible for promotion regardless of this narrow outcome.',
        'interpretation': 'A changed first-wake response can distinguish activation/control-history mechanisms, but firstwake aftersilence is not automatically an intended coefficient-target observation. Unchanged output can reflect updates duringsilence or another initialization law. Full/half exactness does not prove LTI;C0 proxy and finite-state/hosteffects remain limitations.',
        'no_expansion': 'No reservedC.067 output, parameter excursion, waveformretune or newactual condition underthislock.'})
    files = [Path(__file__), OUT/'DECLARATION.json', OUT/'plan-reference.json', OUT/'plan-fatstack.json',
             DENSE/'analysis.py', DENSE/'run.py', DENSE/'FROZEN-BEFORE.json', DENSE/'TOOLCHAIN.json',
             ROOT/'tools/validate_idle_gate_regression_v5.py', ROOT/'tools/render_candidate_matrix.py',
             MODELS/'FROZEN-BEFORE.json'] + operands
    files += [Path(name) for name in json.loads((DENSE/'FROZEN-BEFORE.json').read_text())['files']
              if any(word in name for word in ['FATSTACK.vst3', 'SausageFattener.vst3', 'FatstackRender', 'Fatstack-v027.cpp', 'desktop/', 'SOURCE-SHA256', 'SDKSettings', '__config'])]
    files += [path for folder in [MODELS/'sdk']+[MODELS/'native-build'/name for name in ['H0', 'H1', 'OLD-RAMP']] for path in folder.rglob('*') if path.is_file()]
    for rate in RATES:
        files += sorted((OUT/'inputs'/str(rate)).glob('*.wav'))
    dump(OUT/'FROZEN-BEFORE.json', {'status': 'BEFORE_ANY_NEW_NATIVE_OR_ACTUAL_OUTPUT', 'files': {str(path): original.sha(path) for path in sorted(set(files))}})
    print('Frozen16 actual/24owned native conditions; existing immediate operands and identical suffix bytes pinned.')


def check():
    lock = json.loads((OUT/'FROZEN-BEFORE.json').read_text())
    for name, digest in lock['files'].items():
        assert original.sha(name) == digest, name


def predict():
    check()
    assert not (OUT/'renders').exists(), 'Predictions must precede new actual outputs.'
    sys.path.insert(0, str(ROOT/'tools'))
    spec = importlib.util.spec_from_file_location('frozen_silent_native', ROOT/'tools/validate_idle_gate_regression_v5.py')
    api = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(api)
    renderers = {name: api.NativeRenderer(MODELS/'native-build'/name/'render.dylib') for name in ['H0', 'H1', 'OLD-RAMP']}
    destination = OUT/'native-audio'
    destination.mkdir()
    rows = []
    for rate in RATES:
        for color in COLORS:
            for level in ['full', 'half']:
                _, data = wavfile.read(OUT/'inputs'/str(rate)/(level+'.wav'))
                row = {'rate': rate, 'color': color, 'level': level, 'models': {}}
                for name, renderer in renderers.items():
                    audio = api.render_audio(renderer, data, rate, 128, {'Output': .8, 'Fatness': 0., 'Color': color, 'Gain': .5}, [])
                    assert np.isfinite(audio).all()
                    path = destination/f'{name}-{rate}-{original.case_name(color)}-{level}.f32'
                    audio.tofile(path)
                    row['models'][name] = {'file': str(path.relative_to(OUT)), 'sha256': original.sha(path)}
                rows.append(row)
    check()
    dump(OUT/'PREDICTIONS-BEFORE-ACTUAL.json', {'status': 'BEFORE_ANY_NEW_ACTUAL_OUTPUT', 'rows': rows, 'frozen_before_sha256': original.sha(OUT/'FROZEN-BEFORE.json')})
    print('Pinned24 unchanged native predictions before actual audio.')


def render(product):
    check()
    assert (OUT/'PREDICTIONS-BEFORE-ACTUAL.json').exists()
    for rate in RATES:
        destination = OUT/'renders'/product/str(rate)
        assert not destination.exists()
        command = [str(original.HOST), '--plugin', str(original.REFERENCE if product == 'reference' else original.BASELINE),
                   '--input', str(OUT/'inputs'/str(rate)), '--output', str(destination), '--plan', str(OUT/f'plan-{product}.json'),
                   '--sample-rate', str(rate), '--block-size', '128']
        with (OUT/f'render-{product}-{rate}.log').open('w') as log:
            result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
        check()
        dump(OUT/f'RENDER-{product}-{rate}.json', {'command': command, 'returncode': result.returncode,
             'files': {str(path.relative_to(OUT)): original.sha(path) for path in sorted(destination.rglob('*')) if path.is_file()}})
        assert result.returncode == 0
        print(f'Rendered4 {product} conditions at{rate}.', flush=True)


def analyze():
    check()
    assert len(list((OUT/'renders').rglob('*.wav'))) == 16
    for product in ['reference', 'fatstack']:
        for rate in RATES:
            provenance = json.loads((OUT/f'RENDER-{product}-{rate}.json').read_text())
            assert provenance['returncode'] == 0
            for filename, expected in provenance['files'].items():
                assert original.sha(OUT/filename) == expected, filename
    manifests = []
    for path in (OUT/'renders').rglob('manifest.json'):
        manifest = json.loads(path.read_text())
        product = path.relative_to(OUT/'renders').parts[0]
        color_key = '1' if product == 'reference' else 'Color'
        assert any(np.float32(manifest['normalized_parameters'][color_key]).view(np.uint32) == np.float32(color).view(np.uint32) for color in COLORS)
        assert not manifest.get('automation_events') and manifest['warmup_cycles'] == 0 and manifest['buffer_size'] == 128
        expected = next(case for case in plan(product)['cases'] if case['name'] == path.parent.name)
        assert all(np.float32(manifest['normalized_parameters'][key]).view(np.uint32) == np.float32(value).view(np.uint32) for key, value in expected['parameters'].items())
        manifests.append(str(path))
    assert len(manifests) == 8
    predictions = json.loads((OUT/'PREDICTIONS-BEFORE-ACTUAL.json').read_text())
    raw, histories, guards, native, fits, transfers = [], [], [], [], [], []
    for rate in RATES:
        for color in COLORS:
            for level in ['full', 'half']:
                reference, baseline = load('reference', rate, color, level), load('fatstack', rate, color, level)
                raw.append({'rate': rate, 'color': color, 'level': level, 'complete_raw': fixed.metric(baseline, reference)})
                pred = next(row for row in predictions['rows'] if row['rate'] == rate and row['color'] == color and row['level'] == level)
                row = {'rate': rate, 'color': color, 'level': level, 'models': {}}
                for name, model in pred['models'].items():
                    path = OUT/model['file']
                    assert original.sha(path) == model['sha256']
                    audio = np.fromfile(path, np.float32).reshape(30*rate, 2)
                    row['models'][name] = {'complete_raw': fixed.metric(audio, reference), 'H0_vs_actual_baseline': fixed.metric(audio, baseline) if name == 'H0' else None}
                    if name == 'H0':
                        assert audio.tobytes() == baseline.tobytes()
                native.append(row)
            for product in ['reference', 'fatstack']:
                full, half = load(product, rate, color, 'full'), load(product, rate, color, 'half')
                windows = [('complete', 0, 30*rate), ('live', 8*rate, 30*rate), ('first128', 8*rate, 8*rate+128),
                           ('first4096', 8*rate, 8*rate+4096)] + [(f'live{start}_{end}', (8+start)*rate, (8+end)*rate) for start, end in [(2,4),(10,12),(14,22)]]
                guards.append({'product': product, 'rate': rate, 'color': color,
                               'prefix_output_peak_full': float(np.max(np.abs(full[:8*rate]))),
                               'prefix_output_peak_half': float(np.max(np.abs(half[:8*rate]))),
                               'full_output_peak': float(np.max(np.abs(full))),
                               'live_activity_full': fixed.chunks(full[8*rate:], rate),
                               'live_activity_half': fixed.chunks(half[8*rate:], rate),
                               'power2': [{'window': label, **fixed.metric(full[start:end], half[start:end]*np.float32(2))} for label, start, end in windows]})
                for level, data in [('full', full), ('half', half)]:
                    immediate = fixed.load(product, 'dense', rate, color, level)
                    histories.append({'product': product, 'rate': rate, 'color': color, 'level': level,
                                      'scope': 'Declared input timing intervention; not an aligned accuracy score.',
                                      'complete_live_suffix_vs_immediate': fixed.metric(data[8*rate:], immediate)})
        for product in ['reference', 'fatstack']:
            measured = []
            for level in ['full', 'half']:
                zero, data = load(product, rate, 0., level), load(product, rate, .11, level)
                cold_zero, cold = fixed.load(product, 'dense', rate, 0., level), fixed.load(product, 'dense', rate, .11, level)
                for start, end in [(2,4),(10,12),(14,22)]:
                    relative = fixed.tones(data, rate, 8+start, 8+end)/fixed.tones(zero, rate, 8+start, 8+end)
                    immediate = fixed.tones(cold, rate, start, end)/fixed.tones(cold_zero, rate, start, end)
                    for channel in [0,1]:
                        target = relative[:, channel]
                        measured.append({'level': level, 'start': start, 'end': end, 'channel': channel, 'target': target})
                        ratio = target/immediate[:, channel]
                        transfers.append({'product': product, 'rate': rate, 'level': level, 'live_start': start, 'live_end': end, 'channel': channel,
                                          'relative_C0_transfer': fixed.complex_rows(target), 'silent_first_vs_immediate_max_amplitude_db': float(np.max(np.abs(20*np.log10(np.abs(ratio))))),
                                          'silent_first_vs_immediate_max_phase_degrees': float(np.max(np.abs(np.angle(ratio, deg=True))))})
            training = next(row for row in measured if row['level']=='full' and row['start']==14 and row['channel']==0)
            theta, fit = fixed.fit(.11, training['target'], rate)
            _, constrained = fixed.fit(.11, training['target'], rate, True)
            estimates = []
            for row in measured:
                if row['level']=='full':
                    _, other = fixed.fit(.11, row['target'], rate)
                    estimates.append(other['coefficients'])
            estimates = np.array(estimates)
            c = np.array(fit['coefficients'])
            fit['observed_six_correlated_fit_covariance_5x5'] = np.cov(estimates, rowvar=False).tolist()
            sums = []
            local = np.array(fit['linearized_covariance_5x5'])
            empirical = np.cov(estimates, rowvar=False)
            for name, constant, weights in [('D0',1.,[0,0,0,1,1]), ('N0',0.,[1,1,1,0,0])]:
                weights = np.array(weights,float)
                value = (constant+weights@c)/2**-24
                observed = (constant+estimates@weights)/2**-24
                sums.append({'name':name,'sum_divided_by_2_minus24':float(value),'signed_nearest_integer_offset':float(value-np.rint(value)),
                             'local_sigma_lattice_units':float(np.sqrt(max(weights@local@weights,0))/2**-24),
                             'empirical_sigma_lattice_units':float(np.sqrt(max(weights@empirical@weights,0))/2**-24),
                             'observed_six_fit_range_lattice_units':[float(min(observed)),float(max(observed))]})
            fits.append({'product':product,'rate':rate,'color':.11,'free_fit':fit,'optional_b1_equals_a1':constrained,'cancellation_sums':sums})
    check()
    dump(OUT/'RESULTS.json', {'scope':'Complete raw accuracy and separately declared timing intervention. Effective transfer is conditional; no intended target, unique word or LTI proof.',
         'actual_outputs':16,'reserved_outputs':0,'all8_native_H0_actual_baselines_exact':True,
         'primary_raw':raw,'history_intervention':histories,'guards':guards,'native_diagnostic_scores':native,
         'transfer_records':transfers,'fits':fits})
    print(json.dumps({'raw_comparisons':len(raw),'worst_raw_max':max(row['complete_raw']['max_abs_error'] for row in raw),'actual_outputs':16,'reserved_outputs':0}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['prepare','predict','render','analyze'])
    parser.add_argument('--product', choices=['reference','fatstack'], default='reference')
    arguments = parser.parse_args()
    render(arguments.product) if arguments.stage == 'render' else globals()[arguments.stage]()
