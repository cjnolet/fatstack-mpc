#!/usr/bin/env python3
"""One frozen C0 public-audio experiment for makeup and linked-detector clocks."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import ctypes
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
V7 = ROOT / 'measurements/refinement-v7-2026-12-15/unseen-actual-v027'
SOURCE = ROOT / 'measurements/refinement-v7-2026-12-15/candidate/Fatstack-v027.cpp'
SOURCE_SHA = 'ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
HEADER = ROOT / 'plugins/Fatstack/src/FastApproxMath.h'
PLUGIN = ROOT / 'dist/0.2.7/FATSTACK.vst3'
REFERENCE = Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
HOST = ROOT / 'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
RATE, FRAMES = 96000, 32785
BLOCKS = (1, 31, 63, 64, 65)
EVENTS = (8193, 8223, 8255, 8256, 8257)
CASES = [{'name': 'F0', 'initial_fatness': 0., 'event': -1},
         {'name': 'F100', 'initial_fatness': 1., 'event': -1}] + [
             {'name': f'F0_to100_at{n}', 'initial_fatness': 0., 'event': n} for n in EVENTS]
CPP = r'''
#include "FastApproxMath.h"
#include <algorithm>
#include <cmath>
#include <cstddef>
extern "C" void trace(size_t n,int block,int event,float initial,const double* baseline,double* result) {
 float makeupState=1.f,thresholdState=1.f,fat=initial;
 constexpr float decay=.99896240234375f;
 constexpr double P=1.011566162109375*.9885520935058594;
 constexpr double attack=.00839442,release=.0006889700889587402;
 double envelope=0,previous=1,held32=1,held64=1,heldHost=1;
 size_t nextHost=0;
 for(size_t i=0;i<n;++i) {
  if(int(i)==event){fat=1.f;nextHost=i;}
  const float targetMakeup=std::fma(39.f,fat,1.f);
  const float targetThreshold=float(std::pow(10.,-34.*double(fat)/20.));
  float next=std::fma(decay,makeupState-targetMakeup,targetMakeup);
  makeupState=next==makeupState?targetMakeup:next;
  next=std::fma(decay,thresholdState-targetThreshold,targetThreshold);
  thresholdState=next==thresholdState?targetThreshold:next;
  const double makeup=double(fatstackMath::decibels(makeupState))/double(fatstackMath::decibels(1.f));
  if(i%32==0)held32=makeup;
  if(i%64==0)held64=makeup;
  if(i==nextHost){heldHost=makeup;nextHost=i+size_t(block);}
  const double level=std::max(std::abs(baseline[2*i]),std::abs(baseline[2*i+1]));
  envelope=std::fma(level>envelope?attack:release,level-envelope,envelope);
  const double ratio=envelope/(double(thresholdState)*(P*P));
  const double reduction=ratio>1?double(fatstackMath::pow(float(ratio),-.9f)):1.;
  double* row=result+7*i;
  row[0]=makeup;row[1]=previous;row[2]=held32;row[3]=held64;row[4]=heldHost;
  row[5]=thresholdState;row[6]=reduction;previous=makeup;
 }
}
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def metrics(a, b):
    d = a.astype(np.float64) - b.astype(np.float64)
    return {'max_abs_error_fs': float(np.max(np.abs(d))),
            'rmse_fs': float(np.sqrt(np.mean(d * d))),
            'samples': a.size, 'passes_1e_minus6': bool(np.max(np.abs(d)) <= 1e-6),
            'bitwise_equal_channel_samples': int(np.count_nonzero(a.view(np.uint32) == b.view(np.uint32)))}


def existing_analysis():
    existing = json.loads((V7 / 'RESULTS.json').read_text())
    rows, pinned = [], {}
    for record in existing['records']:
        if record['role'] != 'audio' or not record['reference_accuracy']:
            continue
        data = []
        for role in ('reference', 'new-arm64'):
            path = V7 / 'renders' / role / record['name'] / record['case'] / record['probe']
            rate, audio = wavfile.read(path)
            assert hashlib.sha256(audio.tobytes()).hexdigest() == record['raw_audio_sha256'][role]
            pinned[str(path)] = sha(path)
            data.append(audio)
        reference, model = data
        diff = model.astype(np.float64) - reference.astype(np.float64)
        frame, channel = map(int, np.unravel_index(np.argmax(abs(diff)), diff.shape))
        above = np.flatnonzero(np.max(abs(diff), axis=1) > 1e-6)
        row = {key: record[key] for key in ('suite', 'rate', 'block', 'name', 'case', 'probe')}
        row.update(metrics(model, reference), worst_frame=frame, worst_channel=channel,
                   worst_seconds=frame / rate, worst_reference=float(reference[frame, channel]),
                   worst_fatstack=float(model[frame, channel]),
                   first_frame_over_1e_minus6=int(above[0]) if len(above) else None)
        row['time_regions'] = []
        for begin, end in ((0., .02), (.02, .1), (.1, .5), (.5, 2.4)):
            lo, hi = round(begin * rate), min(round(end * rate), len(model))
            region = diff[lo:hi]
            row['time_regions'].append({'start_seconds': begin, 'end_seconds': end,
                                        'max_abs_error_fs': float(np.max(abs(region))),
                                        'squared_error_sum': float(np.sum(region * region))})
        plan = json.loads((V7 / f'plan-{record["suite"]}-fatstack-{rate}.json').read_text())
        case = next(c for c in plan['cases'] if c['name'] == record['case'])
        prior = [e for e in case.get('events', []) if e['frame'] <= frame]
        row['last_event_before_worst'] = prior[-1] if prior else None
        row['frames_after_last_event'] = frame - prior[-1]['frame'] if prior else None
        if record['case'] == 'combined_events':
            input_path = V7 / f'input-{rate}' / record['probe']
            _, x = wavfile.read(input_path)
            row['worst_neighborhood'] = [{'frame': n, 'input': x[n].tolist(),
                                         'reference': reference[n].tolist(), 'fatstack': model[n].tolist()}
                                        for n in range(max(0, frame - 8), min(len(x), frame + 9))]
        rows.append(row)
    assert len(rows) == 66
    groups = []
    for name in sorted({r['case'] for r in rows}):
        selected = [r for r in rows if r['case'] == name]
        groups.append({'case': name, 'recordings': len(selected),
                       'worst_max_error_fs': max(r['max_abs_error_fs'] for r in selected),
                       'mean_recording_rmse_fs': float(np.mean([r['rmse_fs'] for r in selected])),
                       'passes_1e_minus6': sum(r['passes_1e_minus6'] for r in selected)})
    dump(OUT / 'EXISTING-DATA.json', {
        'scope': 'Read-only localization of all66 frozen v7 reference audio conditions; not causal stage attribution.',
        'groups': groups, 'worst': max(rows, key=lambda r: r['max_abs_error_fs']), 'rows': rows,
        'constraint': 'No Fatness-positive/C0 ablation exists in this cohort; Color/Gain/Fatness are confounded outside neutral F0.',
        'frozen_wav_file_sha256': pinned})


def prepare():
    assert not (OUT / 'FROZEN-BEFORE.json').exists()
    assert sha(SOURCE) == SOURCE_SHA
    assert sha(PLUGIN / 'Contents/MacOS/FATSTACK') == '56b19f3d84766a15e8809a541e651f0acbbf3c98674226fd660adcd4adb6ad12'
    existing_analysis()
    inputs = OUT / 'input-96000'
    inputs.mkdir()
    frames = np.arange(FRAMES)
    left = np.where(frames % 2 == 0, 2. ** -12, -2. ** -12)
    right_sign = np.where(frames % 4 < 2, 1., -1.)
    weak = np.column_stack((left, right_sign * 2. ** -11)).astype(np.float32)
    levels = np.full(FRAMES, 2. ** -11)
    for first, last, power in ((4096, 6144, -3), (6144, 8192, -2), (8192, 12288, -4),
                               (12288, 16384, -2), (16384, 20480, -6), (20480, 24576, -3)):
        levels[first:last] = 2. ** power
    strong = np.column_stack((left, right_sign * levels)).astype(np.float32)
    assert np.array_equal(weak[:, 0].view(np.uint32), strong[:, 0].view(np.uint32))
    for name, audio in (('weak_uncompressed', weak), ('strong_right_key', strong)):
        wavfile.write(inputs / (name + '.wav'), RATE, audio)
    for role in ('reference', 'fatstack'):
        cases = []
        for row in CASES:
            parameters = ({'0': row['initial_fatness'], '1': 0., '2': .5} if role == 'reference' else
                          {'Output': .8, 'Fatness': row['initial_fatness'], 'Color': 0., 'Gain': .5})
            case = {'name': row['name'], 'parameters': parameters}
            if row['event'] >= 0:
                case['events'] = [{'frame': row['event'], 'parameters': {'0' if role == 'reference' else 'Fatness': 1.}}]
            cases.append(case)
        dump(OUT / ('plan-' + role + '.json'), {'cases': cases})
    public = OUT / 'public-math'
    public.mkdir()
    (public / 'trace.cpp').write_text(CPP)
    shutil.copy2(HEADER, public / 'FastApproxMath.h')
    files = [Path(__file__), SOURCE, HEADER, HOST, PLUGIN / 'Contents/MacOS/FATSTACK',
             REFERENCE / 'Contents/MacOS/SausageFattener', OUT / 'EXISTING-DATA.json',
             *sorted(inputs.glob('*.wav')), *sorted(OUT.glob('plan-*.json')), *sorted(public.iterdir())]
    dump(OUT / 'FROZEN-BEFORE.json', {
        'before_any_new_plugin_output': True, 'source_sha256': SOURCE_SHA,
        'files': {str(p): sha(p) for p in files}, 'rate': RATE, 'frames': FRAMES, 'blocks': BLOCKS,
        'cases': CASES, 'renderings_per_role': 70, 'roles': ['reference', 'fatstack'],
        'hypothesis': 'AtC0/G0, guarded weak input removes compression/limiter confounds and tests exact public makeup recurrence/application clock; paired strong key isolates linked reduction without refitting attack.',
        'clocks': ['sample update then apply(current)', 'one-sample delayed application', 'global32-frame hold',
                   'global64-frame hold', 'host-block hold(event splits reset block start)'],
        'fixed_math': 'Existing float-FMA10ms control decay.99896240234375; makeup target1+39F; publicfast_db; accepted peakattack.00839442/release.0006889700889587402; current floatthreshold−34F andP² normalization. No fitted constants.',
        'causal_checks_before_attribution': ['All F0 controls belowlimiter, strong andweak leftwitness agree to1e-7FS.',
             'Weak complete stereo peak<.2FS and strong complete leftwitness peak<.2FS.',
             'All witness denominators remain>1e-6FS.', 'Report F0 andFatness-dependent block invariance separately.'],
        'analysis': 'Complete raw channel/stereo metrics, literalfloatbits, first errors, allclock predictions, pairedstrong/weak reduction and fixedaccepted-envelope prediction. No alignment, gainfit, samplemask, attackfit, sourcecandidate or post-output plan changes.',
        'limits': 'One96k sample-domain public experiment; no universal/reference-match or unique physical-stage claim. Output quantization intervals are conditional scalar-coordinate constraints.',
    })
    print('Frozen140 actual plugin outputs before rendering; no DSP candidate', flush=True)


def check():
    frozen = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    for name, expected in frozen['files'].items():
        assert sha(name) == expected, name
    return frozen


def render():
    frozen = check()
    assert not (OUT / 'RENDER-PROVENANCE.json').exists()
    for role in frozen['roles']:
        for block in BLOCKS:
            (OUT / 'renders' / role / f'b{block}').mkdir(parents=True)
    def one(role):
        runs = []
        for block in BLOCKS:
            destination = OUT / 'renders' / role / f'b{block}'
            command = ['/usr/bin/arch', '-arm64', str(HOST), '--plugin', str(REFERENCE if role == 'reference' else PLUGIN),
                       '--input', str(OUT / 'input-96000'), '--output', str(destination), '--plan', str(OUT / ('plan-' + role + '.json')),
                       '--sample-rate', str(RATE), '--block-size', str(block)]
            result = subprocess.run(command, text=True, capture_output=True)
            (OUT / f'render-{role}-b{block}.log').write_text(result.stdout + result.stderr)
            runs.append({'role': role, 'block': block, 'command': command, 'returncode': result.returncode,
                         'wav_sha256': {str(p.relative_to(OUT)): sha(p) for p in sorted(destination.rglob('*.wav'))}})
            result.check_returncode()
        return runs
    with ThreadPoolExecutor(max_workers=2) as pool:
        runs = [run for group in pool.map(one, frozen['roles']) for run in group]
    assert sum(len(r['wav_sha256']) for r in runs) == 140
    check()
    dump(OUT / 'RENDER-PROVENANCE.json', {'frozen_before_sha256': sha(OUT / 'FROZEN-BEFORE.json'), 'runs': runs})
    print('Rendered140 complete actual plugin outputs', flush=True)


def scalar_intervals(base, actual, prediction):
    x, y = abs(base), abs(actual)
    assert np.min(x) > 1e-6 and np.min(y) > 1e-6
    low_x = (x.astype(float) + np.nextafter(x, np.float32(0)).astype(float)) * .5
    high_x = (x.astype(float) + np.nextafter(x, np.float32(np.inf)).astype(float)) * .5
    low_y = (y.astype(float) + np.nextafter(y, np.float32(0)).astype(float)) * .5
    high_y = (y.astype(float) + np.nextafter(y, np.float32(np.inf)).astype(float)) * .5
    low, high = low_y / high_x, high_y / low_x
    outside = np.maximum(np.maximum(low - prediction, prediction - high), 0)
    return {'samples': len(base), 'public_makeup_inside_conditional_quantization_interval': int(np.count_nonzero(outside == 0)),
            'maximum_scalar_interval_violation': float(np.max(outside)),
            'scope': 'Conditional model: a shared scalar applied to the unrounded F0 path with only final output quantization.'}


def analyze():
    frozen = check()
    assert not (OUT / 'RESULTS.json').exists()
    provenance = json.loads((OUT / 'RENDER-PROVENANCE.json').read_text())
    assert provenance['frozen_before_sha256'] == sha(OUT / 'FROZEN-BEFORE.json')
    for run in provenance['runs']:
        for name, expected in run['wav_sha256'].items():
            assert sha(OUT / name) == expected
    audio = {}
    for role in frozen['roles']:
        for block in BLOCKS:
            for case in CASES:
                for probe in ('weak_uncompressed', 'strong_right_key'):
                    rate, x = wavfile.read(OUT / 'renders' / role / f'b{block}' / case['name'] / (probe + '.wav'))
                    assert rate == RATE and x.shape == (FRAMES, 2) and x.dtype == np.float32 and np.isfinite(x).all()
                    audio[role, block, case['name'], probe] = x
    conditioning = []
    for role in frozen['roles']:
        for block in BLOCKS:
            f0weak = audio[role, block, 'F0', 'weak_uncompressed']
            f0strong = audio[role, block, 'F0', 'strong_right_key']
            assert np.max(abs(f0strong)) < .4
            f0left = metrics(f0strong[:, 0].copy(), f0weak[:, 0].copy())
            assert f0left['max_abs_error_fs'] <= 1e-7
            for case in CASES:
                weak = audio[role, block, case['name'], 'weak_uncompressed']
                strong = audio[role, block, case['name'], 'strong_right_key']
                assert np.max(abs(weak)) < .2 and np.max(abs(strong[:, 0])) < .2
                assert np.min(abs(weak[:, 0])) > 1e-6
            conditioning.append({'role': role, 'block': block, 'F0_strong_peak_fs': float(np.max(abs(f0strong))),
                                 'F0_strong_weak_left': f0left})
    public = OUT / 'public-math'
    command = ['clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-fno-fast-math', '-shared', '-dynamiclib',
               '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
               str(public / 'trace.cpp'), '-o', str(public / 'trace.dylib')]
    result = subprocess.run(command, text=True, capture_output=True)
    (public / 'compile.log').write_text(result.stdout + result.stderr)
    dump(public / 'BUILD.json', {'command': command, 'returncode': result.returncode})
    result.check_returncode()
    lib = ctypes.CDLL(str(public / 'trace.dylib'))
    pointer = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
    lib.trace.argtypes = [ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_float, pointer, pointer]
    rows, invariance = [], []
    clock_names = frozen['clocks']
    for block in BLOCKS:
        base = audio['reference', block, 'F0', 'strong_right_key']
        for case in CASES:
            trace = np.empty((FRAMES, 7), dtype=np.float64)
            lib.trace(FRAMES, block, case['event'], case['initial_fatness'], np.ascontiguousarray(base, dtype=np.float64), trace)
            weak = audio['reference', block, case['name'], 'weak_uncompressed']
            strong = audio['reference', block, case['name'], 'strong_right_key']
            base_weak = audio['reference', block, 'F0', 'weak_uncompressed']
            clocks = []
            for index, name in enumerate(clock_names):
                prediction = np.asarray(base_weak[:, 0].astype(float) * trace[:, index], dtype=np.float32)
                clocks.append({'clock': name, **metrics(prediction, weak[:, 0].copy())})
            reduction = strong[:, 0].astype(float) / weak[:, 0].astype(float)
            fixed_prediction = np.asarray(weak[:, 0].astype(float) * trace[:, 6], dtype=np.float32)
            raw = {}
            for probe in ('weak_uncompressed', 'strong_right_key'):
                ref, candidate = audio['reference', block, case['name'], probe], audio['fatstack', block, case['name'], probe]
                raw[probe] = {'complete_stereo': metrics(candidate, ref),
                              'complete_left_witness': metrics(candidate[:, 0].copy(), ref[:, 0].copy())}
            errors = abs(fixed_prediction.astype(float) - strong[:, 0].astype(float))
            worst = int(np.argmax(errors))
            above = np.flatnonzero(errors > 1e-6)
            row = {'block': block, 'case': case['name'], 'initial_fatness': case['initial_fatness'], 'event': case['event'],
                   'raw_actual_FATSTACK_vs_reference': raw, 'weak_makeup_clock_predictions': clocks,
                   'weak_makeup_quantization_interval': scalar_intervals(base_weak[:, 0], weak[:, 0], trace[:, 0]),
                   'accepted_fixed_envelope_with_reference_makeup': metrics(fixed_prediction, strong[:, 0].copy()),
                   'maximum_reduction_ratio_difference': float(np.max(abs(reduction - trace[:, 6]))),
                   'worst_fixed_envelope_frame': worst, 'first_fixed_envelope_error_over1e_minus6': int(above[0]) if len(above) else None,
                   'worst_ratio_neighborhood': [{'frame': n, 'reference_reduction': float(reduction[n]),
                                                'accepted_predicted_reduction': float(trace[n, 6]),
                                                'threshold_state': float(trace[n, 5]), 'public_makeup': float(trace[n, 0])}
                                               for n in range(max(0, worst - 4), min(FRAMES, worst + 5))]}
            rows.append(row)
    for role in frozen['roles']:
        for case in CASES:
            for probe in ('weak_uncompressed', 'strong_right_key'):
                baseline = audio[role, 1, case['name'], probe]
                for block in BLOCKS[1:]:
                    invariance.append({'role': role, 'case': case['name'], 'probe': probe, 'block_vs1': block,
                                       **metrics(audio[role, block, case['name'], probe], baseline)})
    check()
    dump(OUT / 'RESULTS.json', {
        'scope': frozen['hypothesis'], 'conditioning_checks': conditioning,
        'all_predeclared_conditioning_checks_pass': True, 'rows': rows, 'block_invariance': invariance,
        'no_parameter_fit_no_candidate': True, 'frozen_files_unchanged': True,
        'limits': frozen['limits'], 'public_math_binary_sha256': sha(public / 'trace.dylib')})
    print(json.dumps({'conditioning': True, 'rows': len(rows),
                      'actual_weak_worst': max(r['raw_actual_FATSTACK_vs_reference']['weak_uncompressed']['complete_left_witness']['max_abs_error_fs'] for r in rows),
                      'actual_strong_witness_worst': max(r['raw_actual_FATSTACK_vs_reference']['strong_right_key']['complete_left_witness']['max_abs_error_fs'] for r in rows),
                      'reference_block_worst': max(r['max_abs_error_fs'] for r in invariance if r['role'] == 'reference')}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('prepare', 'render', 'analyze'))
    args = parser.parse_args()
    {'prepare': prepare, 'render': render, 'analyze': analyze}[args.command]()


if __name__ == '__main__':
    main()
