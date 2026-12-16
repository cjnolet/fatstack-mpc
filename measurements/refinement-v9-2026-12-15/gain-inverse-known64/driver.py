#!/usr/bin/env python3
"""H2 native-only check on the immutable known64 cohort; never fresh evidence."""
import argparse
import ctypes
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
OLD = OUT.parent / 'gain-audit'
SPEC = importlib.util.spec_from_file_location('closed_gain_audit_driver', OLD / 'driver.py')
old = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(old)


def sha(filename):
    return hashlib.sha256(Path(filename).read_bytes()).hexdigest()


def dump(filename, value):
    encoded = json.dumps(value, indent=2, allow_nan=False,
                         default=lambda v: v.item() if isinstance(v, np.generic) else (_ for _ in ()).throw(TypeError(type(v).__name__))) + '\n'
    with Path(filename).open('x') as stream:
        stream.write(encoded)


def inventory(folder):
    return {str(p): sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}


def check():
    lock = old.read(OUT / 'FROZEN-BEFORE.json')
    old.verify_files(lock['files'])
    old.check()
    old.verify_native()
    old.verify_role('candidate-arm64')
    old.verify_role('reference')
    assert lock['predictor_sha256'] == '4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'
    assert len(old.records()) == 16
    return lock


def verify_outputs():
    check()
    lock = old.read(OUT / 'PREDICTIONS-FROZEN.json')
    assert lock['study_freeze_sha256'] == sha(OUT / 'FROZEN-BEFORE.json')
    old.verify_files(lock['files'])
    assert len(lock['records']) == 16
    expected = {r['key']: r for r in old.records()}
    assert {r['key'] for r in lock['records']} == set(expected)
    for row in lock['records']:
        filename = OUT / row['file']
        record = expected[row['key']]
        audio = old.load(filename, record)
        assert sha(filename) == row['sha256'] and old.raw_sha(audio) == row['raw_audio_sha256']
    return lock


def render():
    lock = check()
    assert not (OUT / 'renders').exists() and not (OUT / 'PREDICTIONS-FROZEN.json').exists()
    library = ctypes.CDLL(lock['predictor'])
    api = library.render_schedule
    floats = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    integers = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
    api.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int, integers, floats, ctypes.c_int, ctypes.c_double]
    api.restype = ctypes.c_int
    records = []
    for job in old.jobs():
        for case in old.read(job['fatstack_plan'])['cases']:
            current = initial = old.normalized_array(case['parameters'])
            frames, values = [], []
            for event in case.get('events', []):
                current = old.normalized_array(event['parameters'], current)
                frames.append(event['frame'])
                values.append(current.copy())
            event_frames = np.ascontiguousarray(frames, np.int32)
            event_values = np.ascontiguousarray(np.asarray(values, np.float32).reshape((-1, 4)))
            audio = np.ascontiguousarray(old.load(job['input'] / 'probe.wav', job))
            output = np.full(audio.shape, np.nan, np.float32)
            status = api(len(audio), audio, output, initial, len(frames), event_frames, event_values, 128, float(job['rate']))
            if status != 0 or not np.isfinite(output).all():
                dump(OUT / 'NATIVE-FAILURE.json', {'status': status, 'job': job['name'], 'case': case['name'],
                    'nonfinite_words': int(np.count_nonzero(~np.isfinite(output))), 'preserved_outputs': inventory(OUT / 'renders')})
            assert status == 0 and np.isfinite(output).all()
            key = f"{job['name']}/{case['name']}/probe.wav"
            filename = OUT / 'renders/native-h2' / key
            filename.parent.mkdir(parents=True)
            assert not filename.exists()
            wavfile.write(filename, job['rate'], output)
            assert old.load(filename, job).tobytes() == output.tobytes()
            records.append({'key': key, 'file': str(filename.relative_to(OUT)), 'sha256': sha(filename),
                            'raw_audio_sha256': old.raw_sha(output), 'status': status})
        print('Known native H2 complete:', job['name'], flush=True)
    check()
    assert len(records) == 16
    dump(OUT / 'PREDICTIONS-FROZEN.json', {'study_freeze_sha256': sha(OUT / 'FROZEN-BEFORE.json'),
        'status': 'ALL16_H2_NATIVE_PREDICTIONS_PUBLISHED_BEFORE_REUSED_AUDIO_SCORING',
        'not_fresh_not_actual_H2_not_reference_rerender': True,
        'records': records, 'files': inventory(OUT / 'renders')})
    verify_outputs()


def analyze():
    lock = check()
    verify_outputs()
    assert not (OUT / 'RESULTS.json').exists()
    rows = []
    for record in old.records():
        h2 = old.load(OUT / 'renders/native-h2' / record['key'], record)
        h1 = old.load(old.path('candidate-arm64', record), record)
        reference = old.load(old.path('reference', record), record)
        baseline, new = old.metric(h1, reference), old.metric(h2, reference)
        rows.append(record | {'H1_vs_reference': baseline, 'H2_native_vs_reference': new,
            'H2_native_vs_H1': old.metric(h2, h1),
            'regression': {'worse_rmse': new['rmse'] > baseline['rmse'],
                'worse_maximum': new['max_abs_error'] > baseline['max_abs_error'],
                'fewer_equal_samples': new['equal_samples'] < baseline['equal_samples'],
                'lost_pass': baseline['passes_1e_minus6'] and not new['passes_1e_minus6']}})
    anchors = [r for r in rows if r['family'] == 'static']
    quiet = [r for r in rows if r['family'] == 'quiet-events']
    assert len(anchors) == 10 and len(quiet) == 2
    hot_means = {str(rate): {name: float(np.mean([r[name]['rmse'] for r in rows
        if r['family'] == 'hot-events' and r['rate'] == rate]))
        for name in ['H1_vs_reference', 'H2_native_vs_reference']} for rate in [48000, 96000]}
    gates = {
        'all10_anchor_outputs_byte_identical_H1': all(r['H2_native_vs_H1']['audio_bytes_equal'] for r in anchors),
        'quiet_offgrid_complete_RMS_strictly_improves_both_rates': all(r['H2_native_vs_reference']['rmse'] < r['H1_vs_reference']['rmse'] for r in quiet),
        'no_individual_max_increase_above_1e_minus6': all(r['H2_native_vs_reference']['max_abs_error'] <= r['H1_vs_reference']['max_abs_error'] + 1e-6 for r in rows),
        'no_lost_1e_minus6_pass': not any(r['regression']['lost_pass'] for r in rows),
        'hot_mean_RMS_each_rate_within_H1_plus_1e_minus8': all(v['H2_native_vs_reference'] <= v['H1_vs_reference'] + 1e-8 for v in hot_means.values())}
    regressions = [r for r in rows if any(r['regression'].values())]
    dump(OUT / 'RESULTS.json', {'study_freeze_sha256': sha(OUT / 'FROZEN-BEFORE.json'),
        'predictions_lock_sha256': sha(OUT / 'PREDICTIONS-FROZEN.json'),
        'scope': 'Known64selectionevidenceonly;16newH2nativepredictionscomparedwithimmutablehistoricalH1/referenceoutputs. Nofresh/actualH2/referenceaudio.',
        'gates': gates, 'all_gates_pass': all(gates.values()), 'hot_means': hot_means,
        'regressions_any_metric_count': len(regressions), 'regressions_any_metric': regressions,
        'records': rows, 'no_source_plan_threshold_change_or_audio_overwrite': True})
    print(json.dumps({'gates': gates, 'all_pass': all(gates.values()), 'regressions': len(regressions)}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['check', 'render', 'analyze'])
    args = parser.parse_args()
    if args.stage == 'render':
        render()
    elif args.stage == 'analyze':
        analyze()
    else:
        check()
        print('Knowncohort/H2source hashes verified; no model/audio invoked.')
