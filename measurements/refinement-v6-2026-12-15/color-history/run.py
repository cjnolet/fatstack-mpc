#!/usr/bin/env python3
"""Bounded reference-only Color history/idle/same-control discriminator; no fitting."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
HOST = ROOT/'build-mac/FatstackRender_artefacts/Release/FatstackRender'
REFERENCE = Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
SOURCE = ROOT/'plugins/Fatstack/src/Fatstack.cpp'
RATE = 96000
SEED = 2026121563
GAP = 96000
CONTROL = 120000
TAIL = 32768
AFTER = 32768
PHASES = (0, 7, 31)
TIMES = {'short': 168000, 'long': 264000}
HISTORIES = {'static': .04, 'up': 0., 'down': .86}


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path, value): path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')
def parameters(color): return {'0': 0., '1': color, '2': .5}
def resend_frame(onset, phase): return onset-8192+phase


def plan():
    # Per-timeline plans preserve identical event splits within each phase.
    plans = {}
    for timeline, onset in TIMES.items():
        cases = []
        for phase in PHASES:
            for history, initial in HISTORIES.items():
                for resend in ('noop', 'same'):
                    cases.append({'name': f'{history}_{resend}_p{phase}',
                        'parameters': parameters(initial),
                        'events': [{'frame': CONTROL, 'parameters': {'0': 0.} if history == 'static' else {'1': .04}},
                                   {'frame': resend_frame(onset, phase), 'parameters': {'0': 0.} if resend == 'noop' else {'1': .04}}]})
            cases.append({'name': f'C0_noop_p{phase}', 'parameters': parameters(0.),
                'events': [{'frame': CONTROL, 'parameters': {'0': 0.}},
                           {'frame': resend_frame(onset, phase), 'parameters': {'0': 0.}}]})
        plans[timeline] = {'cases': cases}
    return plans


def prepare():
    if (OUT/'definition.json').exists(): raise FileExistsError('Definition already frozen')
    assert sha(SOURCE) == '6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee'
    records = []
    rng = np.random.default_rng(SEED)
    noise = rng.standard_normal((TIMES['long']+TAIL+AFTER+37, 2))
    noise *= .04/np.max(abs(noise))
    for timeline, onset in TIMES.items():
        folder = OUT/f'input-{timeline}'; folder.mkdir()
        frames = onset+TAIL+AFTER+37
        for family in ('never_active', 'active_gap', 'continuous'):
            x = noise[:frames].copy()
            x[-37:] = 0
            if family == 'never_active': x[:onset+TAIL] = 0
            if family == 'active_gap': x[GAP:onset+TAIL] = 0
            for pulse in (False, True):
                y = x.copy()
                if pulse: y[onset] += (.1875, -.109375)
                path = folder/f'{family}-{"pulse" if pulse else "no-pulse"}.wav'
                wavfile.write(path, RATE, y.astype(np.float32))
                records.append({'file': str(path.relative_to(OUT)), 'sha256': sha(path),
                    'timeline': timeline, 'family': family, 'pulse': pulse, 'frames': frames,
                    'peak': float(np.max(abs(y))), 'onset_frame': onset})
    for timeline, value in plan().items(): write(OUT/f'plan-{timeline}.json', value)
    write(OUT/'definition.json', {
        'scope': 'New bounded reference-only Color history discriminator; no coefficient fit, production lookup, ramp, source/model change or audio alignment/normalization.',
        'seed': SEED, 'rate': RATE, 'host_block': 128, 'warmup_cycles': 0,
        'initial_colors': HISTORIES, 'final_color': .04, 'fatness': 0., 'gain_normalized': .5,
        'gap_begin': GAP, 'color_change': CONTROL, 'pulse_amplitudes': [.1875, -.109375],
        'timelines': {name: {'onset': onset, 'active_clean_gap_seconds': (onset-GAP)/RATE,
                            'control_to_pulse_seconds': (onset-CONTROL)/RATE,
                            'resends': {str(p): {'frame': resend_frame(onset, p), 'global_mod32': resend_frame(onset, p)%32,
                                                'global_mod64': resend_frame(onset, p)%64} for p in PHASES}}
                      for name, onset in TIMES.items()},
        'clean_paired_tail_frames': TAIL, 'following_noise_frames': AFTER, 'trailing_zero_frames': 37,
        'histories': 'Static control stays at .04; up/down change while input is already silent in never_active/active_gap files. Continuous files retain noise at matched times.',
        'same_value_control': 'Color=.04 resend versus Fatness=0 no-op at identical frames controls host splitting. Public event metadata proves request intent, not proprietary duplicate-event delivery.',
        'hypotheses': [
            'A difference surviving never-active and >1s gaps cannot be attributed solely to retained audio tails.',
            'Short/long active-gap versus time-matched never-active controls separate additional settling time from idle reactivation behavior.',
            'A same-value-resend effect beyond phase-matched no-op behavior supports parameter-event-sensitive state; no effect alone cannot rule out duplicate filtering by host/plugin.',
            'No-op phase controls distinguish event-split/update-phase effects from same-value Color-event effects.'],
        'C0_limitation': 'C0 differential output is an independently rounded diagnostic proxy; feedthrough ratios are not exact internal coefficient bits.',
        'acceptance': 'Reference-history differences only; no general law or candidate selected. Any later law needs a separate lock before fresh validation.',
        'inputs': records})
    dependencies = [Path(__file__), SOURCE, ROOT/'plugins/Fatstack/src/FastApproxMath.h', HOST,
                    REFERENCE/'Contents/MacOS/SausageFattener', OUT/'definition.json',
                    *[OUT/f'plan-{x}.json' for x in TIMES]]
    write(OUT/'frozen-before.json', {'files': {str(p): sha(p) for p in dependencies},
                                   'input_files': {r['file']: r['sha256'] for r in records}})
    print('Frozen definition:12 inputs,21 cases/timeline,252 reference WAVs; no fitted law.')


def check_freeze():
    before = json.loads((OUT/'frozen-before.json').read_text())
    for name, digest in before['files'].items(): assert sha(Path(name)) == digest, name
    for name, digest in before['input_files'].items(): assert sha(OUT/name) == digest, name
    return before


def render():
    before = check_freeze()
    for timeline in TIMES:
        dest = OUT/f'reference-{timeline}'
        if dest.exists(): raise FileExistsError(dest)
        with (OUT/f'render-{timeline}.log').open('w') as log:
            subprocess.run([str(HOST), '--plugin', str(REFERENCE), '--input', str(OUT/f'input-{timeline}'),
                '--output', str(dest), '--plan', str(OUT/f'plan-{timeline}.json'), '--sample-rate', str(RATE),
                '--block-size', '128'], check=True, stdout=log, stderr=subprocess.STDOUT)
        print('Rendered', timeline, flush=True)
    assert check_freeze() == before
    write(OUT/'render-provenance.json', {'dependencies_unchanged': True,
        'outputs': {str(p.relative_to(OUT)): sha(p) for p in OUT.glob('reference-*/*/*') if p.is_file()}})


def metrics(a, b):
    e = a-b
    return {'max_abs_difference': float(np.max(abs(e))), 'rms_difference': float(np.sqrt(np.mean(e*e))),
            'sample_equal': bool(np.array_equal(a, b))}


def load(timeline, case, family, pulse):
    folder = OUT/f'reference-{timeline}'/case
    manifest = json.loads((folder/'manifest.json').read_text())
    declared = next(c for c in plan()[timeline]['cases'] if c['name'] == case)
    assert manifest['sample_rate'] == RATE and manifest['buffer_size'] == 128 and manifest['warmup_cycles'] == 0
    assert manifest['normalized_parameters'] == declared['parameters'] and manifest['automation_events'] == declared['events']
    path = folder/f'{family}-{"pulse" if pulse else "no-pulse"}.wav'
    sr, x = wavfile.read(path)
    expected = TIMES[timeline]+TAIL+AFTER+37
    assert sr == RATE and x.dtype == np.float32 and x.shape == (expected, 2) and np.isfinite(x).all()
    return x.astype(float)


def analyze():
    check_freeze(); definition = json.loads((OUT/'definition.json').read_text())
    history_rows, resend_rows, feedthrough, phase_rows = [], [], [], []
    peaks = []
    for timeline, onset in TIMES.items():
        end = onset+TAIL+AFTER+37
        windows = {'complete_recording': (0, end), 'pre_pulse4096': (onset-4096, onset),
            'first128': (onset, onset+128), 'first4096': (onset, onset+4096),
            'paired_tail32768': (onset, onset+TAIL), 'entire_endpoint': (onset, end),
            'following_noise': (onset+TAIL, end-37)}
        for family in ('never_active', 'active_gap', 'continuous'):
            phase_zero = {}
            for phase in PHASES:
                arrays = {}
                for history in ('static', 'up', 'down', 'C0'):
                    for resend in (('noop',) if history == 'C0' else ('noop', 'same')):
                        case = f'{history}_{resend}_p{phase}'
                        pair = [load(timeline, case, family, p) for p in (False, True)]
                        arrays[history, resend] = (pair[0], pair[1], pair[1]-pair[0])
                        peaks.append(float(np.max(abs(pair[1]))))
                baseline = arrays['C0', 'noop'][2]
                static = arrays['static', 'noop']
                for (history, resend), (nopulse, pulse, differential) in arrays.items():
                    common = {'timeline': timeline, 'family': family, 'phase': phase, 'history': history, 'resend': resend}
                    feedthrough.append({**common, 'pulse_increment': differential[onset].tolist(),
                        'C0_increment': baseline[onset].tolist(), 'ratio_to_C0': (differential[onset]/baseline[onset]).tolist(),
                        'pre_pulse_output_peak': float(np.max(abs(pulse[onset-4096:onset])))})
                    if history != 'C0':
                        for window, (a, b) in windows.items():
                            history_rows.append({**common, 'window': window, 'begin': a, 'end': b,
                                'raw_pulse_vs_constant': metrics(pulse[a:b], static[1][a:b]),
                                'differential_vs_constant': metrics(differential[a:b], static[2][a:b])})
                    if phase == 0: phase_zero[history, resend] = (pulse, differential)
                    else:
                        a, b = onset, end
                        phase_rows.append({**common, 'comparison': 'same history/resend atphase0',
                            'entire_endpoint_raw': metrics(pulse[a:b], phase_zero[history, resend][0][a:b]),
                            'entire_endpoint_differential': metrics(differential[a:b], phase_zero[history, resend][1][a:b])})
                for history in HISTORIES:
                    for window, (a, b) in windows.items():
                        resend_rows.append({'timeline': timeline, 'family': family, 'phase': phase, 'history': history,
                            'window': window, 'begin': a, 'end': b,
                            'raw_same_vs_noop': metrics(arrays[history, 'same'][1][a:b], arrays[history, 'noop'][1][a:b]),
                            'differential_same_vs_noop': metrics(arrays[history, 'same'][2][a:b], arrays[history, 'noop'][2][a:b])})
    report = {'scope': definition['scope'], 'no_fitting': True, 'no_candidate_selected': True,
        'reference_peak': max(peaks), 'history_rows': history_rows, 'same_value_resend_rows': resend_rows,
        'feedthrough_diagnostic': feedthrough, 'phase_rows': phase_rows,
        'C0_limitation': definition['C0_limitation'], 'duplicate_event_limitation': definition['same_value_control']}
    write(OUT/'results.json', report)
    check_freeze()
    write(OUT/'frozen-after.json', {**check_freeze(), 'dependencies_unchanged': True,
        'results_sha256': sha(OUT/'results.json'), 'render_provenance_sha256': sha(OUT/'render-provenance.json')})
    print('Analyzed history', len(history_rows), 'resend', len(resend_rows), 'phase', len(phase_rows), 'peak', max(peaks))
    for row in history_rows:
        if row['phase'] == 0 and row['resend'] == 'noop' and row['history'] in ('up', 'down') and row['window'] == 'entire_endpoint':
            print(row)
    print('Same-value endpoint max', max(r['raw_same_vs_noop']['max_abs_difference'] for r in resend_rows if r['window'] == 'entire_endpoint'))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('command', choices=['prepare', 'render', 'analyze'])
    args = p.parse_args(); globals()[args.command]()
