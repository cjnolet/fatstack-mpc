#!/usr/bin/env python3
"""Root-gated execution of one frozen input-floor program; no source variants."""
import argparse
import ctypes
import math
from pathlib import Path
import subprocess
import sys
sys.dont_write_bytecode = True
import numpy as np
from scipy.io import wavfile
import prepare as p
OUT = p.OUT


def check():
    frozen = p.read(OUT / 'FROZEN-BEFORE-BUILD.json')
    p.verify(frozen['files'])
    assert frozen['records'] == 846 and frozen['holdout_records'] == 0
    assert p.sha(p.CANONICAL / 'plugins/Fatstack/src/Fatstack.cpp') == p.RAW_SHA
    assert p.sha(p.OLD / 'render.dylib') == p.NATIVE_SHA
    assert frozen['protocol_sha256'] == p.sha(OUT / 'PROTOCOL.json')
    return frozen


def go(stage):
    authorization = p.read(OUT / 'ROOT-GO.json')
    assert authorization['frozen_before_build_sha256'] == p.sha(OUT / 'FROZEN-BEFORE-BUILD.json')
    assert stage in authorization['stages']
    if stage != 'build':
        assert authorization.get('compiled_lock_sha256') == p.sha(OUT / 'COMPILED-BEFORE-OUTPUT.json'), 'Root must pin reviewed compiled artifacts.'
    if stage in ['variant', 'assessment']:
        assert authorization.get('baseline_parity_sha256') == p.sha(OUT / 'BASELINE-PARITY.json'), 'Root must pin reviewed full baseline proof.'


def fail(stage, error):
    path = OUT / (stage + '-FAILURE.json')
    if not path.exists():
        p.dump(path, {'stage': stage, 'error': repr(error), 'existing_outputs_preserved': True,
                      'no_source_or_gate_retry': True})


def build():
    check(); go('build')
    assert not (OUT / 'COMPILED-BEFORE-OUTPUT.json').exists() and not (OUT / 'renders').exists()
    libraries = {}; logs = []
    try:
        version = subprocess.run([p.COMPILER, '--version'], capture_output=True, text=True, check=True)
        for name, command in p.read(OUT / 'BUILD-COMMANDS.json')['commands'].items():
            library = OUT / 'models' / name / 'render.dylib'
            assert not library.exists()
            result = subprocess.run(command, capture_output=True, text=True)
            receipt = dict(model=name, command=command, returncode=result.returncode,
                           stdout=result.stdout, stderr=result.stderr)
            p.dump(OUT / ('COMPILE-' + name + '.json'), receipt); logs.append(receipt)
            assert result.returncode == 0
            libraries[name] = dict(path=str(library), sha256=p.sha(library),
                                   source_sha256=p.sha(library.parent / 'model.cpp'))
        check()
        p.dump(OUT / 'COMPILED-BEFORE-OUTPUT.json', dict(
            source_freeze_sha256=p.sha(OUT / 'FROZEN-BEFORE-BUILD.json'), libraries=libraries,
            commands=logs, compiler_version=version.stdout, no_library_loaded_yet=True))
        print('Both source artifacts compiled and pinned; no DSP library loaded.', flush=True)
    except Exception as error:
        fail('BUILD', error); raise


def compiled():
    check()
    lock = p.read(OUT / 'COMPILED-BEFORE-OUTPUT.json')
    assert lock['source_freeze_sha256'] == p.sha(OUT / 'FROZEN-BEFORE-BUILD.json')
    assert set(lock['libraries']) == {'canonical', 'input-floor'}
    commands = p.read(OUT / 'BUILD-COMMANDS.json')['commands']
    receipts = {r['model']: r for r in lock['commands']}
    assert len(lock['commands']) == len(receipts) == 2 and set(receipts) == set(commands)
    for name, row in lock['libraries'].items():
        assert Path(row['path']) == OUT / 'models' / name / 'render.dylib'
        assert receipts[name]['command'] == commands[name] and receipts[name]['returncode'] == 0
        assert p.read(OUT / ('COMPILE-' + name + '.json')) == receipts[name]
        assert p.sha(row['path']) == row['sha256']
        assert p.sha(OUT / 'models' / name / 'model.cpp') == row['source_sha256']
    return lock


def api(path):
    library = ctypes.CDLL(str(path)); function = library.render_schedule
    floats = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    integers = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
    function.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int,
                         integers, floats, ctypes.c_int, ctypes.c_double]
    function.restype = ctypes.c_int
    return library, function


def load(path, row):
    rate, samples = wavfile.read(path)
    assert rate == row['rate'] and samples.dtype == np.float32
    assert samples.shape == (row['frames'], 2) and np.isfinite(samples).all(), str(path)
    return np.ascontiguousarray(samples)


def render(function, row, samples):
    result = np.full(samples.shape, np.nan, np.float32)
    initial = np.ascontiguousarray(row['initial'], np.float32)
    frames = np.ascontiguousarray([e['frame'] for e in row['events']], np.int32)
    values = np.ascontiguousarray([e['values'] for e in row['events']], np.float32).reshape(-1, 4)
    status = function(len(samples), samples, result, initial, len(frames), frames,
                      values, row['block'], float(row['rate']))
    assert status == 0 and np.isfinite(result).all(), (row['key'], status)
    return result


def rawsha(samples):
    return p.hashlib.sha256(samples.tobytes()).hexdigest()


def metric(actual, reference):
    difference = actual.astype(np.float64) - reference.astype(np.float64)
    absolute = np.abs(difference)
    rms = float(np.sqrt(np.mean(difference * difference)))
    reference_rms = float(np.sqrt(np.mean(reference.astype(np.float64) ** 2)))
    au, ru = actual.view(np.uint32), reference.view(np.uint32)
    ar = np.where(au & 0x80000000, ~au, au ^ 0x80000000).astype(np.int64)
    rr = np.where(ru & 0x80000000, ~ru, ru ^ 0x80000000).astype(np.int64)
    peak = float(np.max(absolute))
    return dict(peak_FS=peak, rms_FS=rms, reference_rms_FS=reference_rms,
        relative_rms_db=20 * math.log10(rms / reference_rms) if rms and reference_rms else None,
        equal_words=int(np.count_nonzero(au == ru)), words=int(actual.size),
        bitwise_exact=actual.tobytes() == reference.tobytes(), peak_pass=peak <= 1e-6,
        count_above_1e_minus6=int(np.count_nonzero(absolute > 1e-6)),
        maximum_ordered_Float_distance=int(np.max(np.abs(ar - rr))),
        peak_at_frame_channel=list(map(int, np.unravel_index(np.argmax(absolute), absolute.shape))))


def windows(row):
    if row['suite'] == 'color24':
        return dict(prefix=(0, row['prefix']), prime=(row['prefix'], row['prime_end']),
            preprobe=(row['prime_end'], row['onset']), probe=(row['onset'], row['window_end']),
            extra_tail=(row['window_end'], row['frames']),
            probe_plus_extra_tail=(row['onset'], row['frames']))
    onset = row['prefix']; split = min(row['frames'], onset + round(.1 * row['rate']))
    return dict(prefix=(0, onset), first100ms=(onset, split), post100ms=(split, row['frames']))


def score(actual, reference, row):
    result = dict(all=metric(actual, reference),
                  per_channel=[metric(actual[:, ch], reference[:, ch]) for ch in range(2)], windows={})
    for name, (begin, end) in windows(row).items():
        result['windows'][name] = metric(actual[begin:end], reference[begin:end]) if end > begin else dict(words=0)
    return result


def save(path, row, samples):
    path.parent.mkdir(parents=True, exist_ok=True)
    assert not path.exists()
    wavfile.write(path, row['rate'], samples)
    assert load(path, row).tobytes() == samples.tobytes()


def parity():
    lock = compiled(); go('parity')
    assert not (OUT / 'BASELINE-PARITY.json').exists() and not (OUT / 'renders').exists()
    old_library, old = api(p.OLD / 'render.dylib')
    new_library, new = api(lock['libraries']['canonical']['path'])
    rows = []
    try:
        for number, row in enumerate(p.read(OUT / 'RECORDS.json')['records']):
            samples = load(row['input'], row); golden = load(row['golden'], row)
            reference = load(row['reference'], row)
            native = render(old, row, samples); canonical = render(new, row, samples)
            old_equal = native.tobytes() == golden.tobytes()
            new_equal = canonical.tobytes() == native.tobytes()
            item = dict(key=row['key'], suite=row['suite'], native_golden_exact=old_equal,
                canonical_native_exact=new_equal, native_raw_sha256=rawsha(native),
                canonical_raw_sha256=rawsha(canonical), golden_raw_sha256=rawsha(golden),
                before_reference=score(golden, reference, row))
            if not old_equal or not new_equal:
                save(OUT / 'parity-failures/native209' / row['key'], row, native)
                save(OUT / 'parity-failures/canonical' / row['key'], row, canonical)
                item['failed_full_raw_retained'] = True
            rows.append(item)
            if (number + 1) % 25 == 0:
                print('parity', number + 1, '/846', flush=True)
        check(); compiled()
        passed = all(r['native_golden_exact'] and r['canonical_native_exact'] for r in rows)
        p.dump(OUT / 'BASELINE-PARITY.json', dict(source_freeze_sha256=p.sha(OUT / 'FROZEN-BEFORE-BUILD.json'),
            compiled_lock_sha256=p.sha(OUT / 'COMPILED-BEFORE-OUTPUT.json'), all846_byte_exact=passed,
            records=rows, failure_files=p.inventory(OUT / 'parity-failures'),
            exact_output_alias='All exact baseline words alias the pinned actual-H2 golden WAV; all failures retained complete.',
            candidate_outputs_absent=not (OUT / 'renders').exists()))
        print('All846 baseline/native/golden exact:', passed, flush=True)
    except Exception as error:
        fail('PARITY', error); raise


def verify_parity():
    compiled()
    value = p.read(OUT / 'BASELINE-PARITY.json')
    assert value['source_freeze_sha256'] == p.sha(OUT / 'FROZEN-BEFORE-BUILD.json')
    assert value['compiled_lock_sha256'] == p.sha(OUT / 'COMPILED-BEFORE-OUTPUT.json')
    assert value['all846_byte_exact'] and len(value['records']) == 846, 'Baseline mismatch stops candidate.'
    assert {r['key'] for r in value['records']} == {r['key'] for r in p.read(OUT / 'RECORDS.json')['records']}
    assert all(r['native_raw_sha256'] == r['canonical_raw_sha256'] == r['golden_raw_sha256'] for r in value['records'])
    p.verify(value['failure_files'])
    return value


def variant():
    lock = compiled(); go('variant'); baseline = verify_parity()
    assert not (OUT / 'renders').exists() and not (OUT / 'RAW-RESULTS.json').exists()
    library, function = api(lock['libraries']['input-floor']['path'])
    before = {r['key']: r['before_reference'] for r in baseline['records']}
    rows = []; files = {}
    try:
        for number, row in enumerate(p.read(OUT / 'RECORDS.json')['records']):
            samples = load(row['input'], row); reference = load(row['reference'], row)
            result = render(function, row, samples)
            path = OUT / 'renders/input-floor' / row['key']; save(path, row, result)
            files[str(path)] = p.sha(path)
            after = score(result, reference, row); old = before[row['key']]
            peak_delta = after['all']['peak_FS'] - old['all']['peak_FS']
            rms_delta = after['all']['rms_FS'] - old['all']['rms_FS']
            item = {key: row[key] for key in ['key', 'job', 'case', 'suite', 'kind', 'family', 'rate', 'history', 'block', 'scalar', 'prefix']}
            item.update(before=old, after=after, max_delta_FS=peak_delta, RMS_delta_FS=rms_delta,
                strict_max_regression=peak_delta > 0, strict_RMS_regression=rms_delta > 0,
                old_peak_pass_lost=old['all']['peak_pass'] and not after['all']['peak_pass'],
                passes_per_record_guard=peak_delta <= 1e-6 and rms_delta <= 1e-6 and
                    not (old['all']['peak_pass'] and not after['all']['peak_pass']),
                output=str(path), sha256=files[str(path)], raw_audio_sha256=rawsha(result),
                initial=row['initial'], events=row['events'])
            if row['suite'] == 'color24':
                item['probe'] = row['probe']
            rows.append(item)
            if (number + 1) % 25 == 0:
                print('input-floor', number + 1, '/846', flush=True)
        cohort_fields = ['suite', 'kind', 'family', 'rate', 'history', 'block', 'scalar']
        cohorts = []
        for key in sorted({tuple(r[k] for k in cohort_fields) for r in rows}):
            selected = [r for r in rows if tuple(r[k] for k in cohort_fields) == key]
            old = float(np.mean([r['before']['all']['rms_FS'] for r in selected]))
            new = float(np.mean([r['after']['all']['rms_FS'] for r in selected]))
            cohorts.append(dict(key=dict(zip(cohort_fields, key)), records=len(selected),
                before_mean_RMS_FS=old, after_mean_RMS_FS=new, nonincrease=new <= old))
        means = {}
        for suite in ['all846', 'benchmark822', 'color24']:
            selected = rows if suite == 'all846' else [r for r in rows if r['suite'] == suite]
            old = float(np.mean([r['before']['all']['rms_FS'] for r in selected]))
            new = float(np.mean([r['after']['all']['rms_FS'] for r in selected]))
            means[suite] = dict(records=len(selected), before_mean_RMS_FS=old, after_mean_RMS_FS=new, nonincrease=new <= old)
        c0 = [r for r in rows if r['suite'] == 'color24' and r['kind'] == 'negative']
        assert len(c0) == 4
        zero_keys = p.read(OUT / 'PROTOCOL.json')['candidate_gates']['strict_aggregate_complete_word_improvement_on_all8_zero_controls']
        zero = [r for r in rows if r['key'] in zero_keys]; assert len(zero) == 8
        zero_words = dict(keys=zero_keys,
            before_equal_words=sum(r['before']['all']['equal_words'] for r in zero),
            after_equal_words=sum(r['after']['all']['equal_words'] for r in zero),
            total_words=sum(r['after']['all']['words'] for r in zero),
            per_control=[dict(key=r['key'], before_equal_words=r['before']['all']['equal_words'],
                after_equal_words=r['after']['all']['equal_words'],
                nondecrease=r['after']['all']['equal_words'] >= r['before']['all']['equal_words']) for r in zero])
        macro = next(r for r in rows if r['key'] == 'main-r44100-delayed/automation_jumps/probe.wav')
        gates = dict(all846_per_record_guards=all(r['passes_per_record_guard'] for r in rows),
            no_old_peak_pass_loss=not any(r['old_peak_pass_lost'] for r in rows),
            all846_and_both_suite_mean_RMS_nonincrease=all(r['nonincrease'] for r in means.values()),
            all_cohort_mean_RMS_nonincrease=all(r['nonincrease'] for r in cohorts),
            all4_C0_entire16384plus37_stereo_probe_word_exact=all(r['after']['windows']['probe_plus_extra_tail']['bitwise_exact'] for r in c0),
            all8_complete_zero_control_exact_word_counts_nondecrease=all(r['nondecrease'] for r in zero_words['per_control']),
            all8_zero_controls_complete_aggregate_exact_words_strictly_improved=zero_words['after_equal_words'] > zero_words['before_equal_words'])
        check(); compiled(); verify_parity()
        p.dump(OUT / 'OUTPUTS-FROZEN.json', dict(source_freeze_sha256=p.sha(OUT / 'FROZEN-BEFORE-BUILD.json'),
            compiled_lock_sha256=p.sha(OUT / 'COMPILED-BEFORE-OUTPUT.json'), files=files, outputs=846,
            baseline_parity_sha256=p.sha(OUT / 'BASELINE-PARITY.json'), all_inputs_controls_unchanged=True,
            no_new_reference_or_candidate_plugin_host_output=True))
        p.dump(OUT / 'RAW-RESULTS.json', dict(gates=gates, means=means, cohorts=cohorts, zero_controls=zero_words,
            rows=rows, strict_max_regressions=[r['key'] for r in rows if r['strict_max_regression']],
            strict_RMS_regressions=[r['key'] for r in rows if r['strict_RMS_regression']],
            timing_trial_target=dict(key=macro['key'], max_delta_FS=macro['max_delta_FS'], RMS_delta_FS=macro['RMS_delta_FS'],
                strict_max_improved=macro['max_delta_FS'] < 0, strict_RMS_improved=macro['RMS_delta_FS'] < 0,
                old_timing_promotion_gates_applicable=False, no_timing_or_Color_fix_claim=True),
            source_freeze_sha256=p.sha(OUT / 'FROZEN-BEFORE-BUILD.json'),
            output_lock_sha256=p.sha(OUT / 'OUTPUTS-FROZEN.json'), no_promotion_or_fresh_validation=True))
        print('Complete raw gates:', gates, flush=True)
    except Exception as error:
        fail('VARIANT', error); raise


def assessment():
    compiled(); go('assessment'); verify_parity()
    raw = p.read(OUT / 'RAW-RESULTS.json'); outputs = p.read(OUT / 'OUTPUTS-FROZEN.json')
    assert raw['source_freeze_sha256'] == p.sha(OUT / 'FROZEN-BEFORE-BUILD.json')
    assert raw['output_lock_sha256'] == p.sha(OUT / 'OUTPUTS-FROZEN.json')
    assert outputs['outputs'] == 846; p.verify(outputs['files'])
    assert not (OUT / 'ASSESSMENT.json').exists()
    try:
        result = subprocess.run([sys.executable, '-B', str(OUT / 'instrument_worker.py')], capture_output=True, text=True)
        p.dump(OUT / 'INSTRUMENT-WORKER-ATTEMPT.json', dict(returncode=result.returncode, stdout=result.stdout, stderr=result.stderr))
        assert result.returncode == 0
        instrument = p.read(OUT / 'INSTRUMENT-GATES.json')
        assert instrument['source_freeze_sha256'] == p.sha(OUT / 'FROZEN-BEFORE-BUILD.json')
        assert instrument['output_lock_sha256'] == p.sha(OUT / 'OUTPUTS-FROZEN.json')
        check(); compiled(); verify_parity()
        gates = dict(raw['gates'], all10_inherited_instrument_gates=instrument['gates']['all_pass'])
        p.dump(OUT / 'ASSESSMENT.json', dict(status='KNOWN_DATA_FLOOR_PROGRAM_COMPLETE_NO_PROMOTION', gates=gates,
            all_declared_known_data_gates_pass=all(gates.values()),
            source_freeze_sha256=p.sha(OUT / 'FROZEN-BEFORE-BUILD.json'),
            raw_results_sha256=p.sha(OUT / 'RAW-RESULTS.json'),
            instrument_receipt_sha256=p.sha(OUT / 'INSTRUMENT-GATES.json'),
            complete_raw_failures_remain_failures=True, old_timing_trial_gates_not_claimed_passed=True,
            independent_fresh_validation_required_before_any_promotion=True,
            sonic_identity_established=False, private_floor_location_precision_unproven=True,
            no_source_variant_or_recorded_zero_correction=True))
        print('All known-data floor-program gates:', all(gates.values()), gates, flush=True)
    except Exception as error:
        fail('ASSESSMENT', error); raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['check', 'build', 'parity', 'variant', 'assessment'])
    stage = parser.parse_args().stage
    if stage == 'check':
        check(); print('Frozen source/data verified; no DSP load.')
    else:
        globals()[stage]()
