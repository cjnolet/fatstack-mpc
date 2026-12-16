#!/usr/bin/env python3
"""Independent full-record auditor. No producer runner/DSP or renderer import.

The source is frozen before this auditor opens candidate output. The producer may
already be running; this is not a claim of pre-render blindness. Actual auditing
requires a separate completion GO binding this source and every final receipt.
"""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import traceback

sys.dont_write_bytecode = True
import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
TRIAL = HERE.parent / 'input-floor'
V12 = HERE.parent.parent / 'refinement-v12-2026-12-16'
FIELDS = ('suite', 'kind', 'family', 'rate', 'history', 'block', 'scalar')
COMPLETION = ('COMPILED-BEFORE-OUTPUT.json', 'BASELINE-PARITY.json',
              'OUTPUTS-FROZEN.json', 'RAW-RESULTS.json', 'INSTRUMENT-GATES.json',
              'ASSESSMENT.json', 'ROOT-GO.json')


def sha(path):
    result = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            result.update(block)
    return result.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def dump(path, value):
    def scalar(item):
        if isinstance(item, np.generic):
            return item.item()
        raise TypeError(type(item).__name__)
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False, default=scalar)
        stream.write('\n')


def verify(files):
    for path, digest in files.items():
        assert sha(path) == digest, path


def preflight(go_path):
    own = read(HERE / 'AUDITOR-FROZEN-BEFORE-READ.json')
    verify(own['files'])
    go = read(go_path)
    assert go['auditor_freeze_sha256'] == sha(HERE / 'AUDITOR-FROZEN-BEFORE-READ.json')
    assert go['allow_complete_candidate_audio_audit'] is True
    assert go['producer_completed'] is True
    assert set(go['completed_receipts']) == set(COMPLETION)
    for name, digest in go['completed_receipts'].items():
        assert sha(TRIAL / name) == digest, name
    frozen = read(TRIAL / 'FROZEN-BEFORE-BUILD.json')
    verify(frozen['files'])
    assert sha(TRIAL / 'FROZEN-BEFORE-BUILD.json') == own['candidate_freeze_sha256']
    producer_go = read(TRIAL / 'ROOT-GO.json')
    assert producer_go['frozen_before_build_sha256'] == own['candidate_freeze_sha256']
    assert set(producer_go['stages']) >= {'variant', 'assessment'}
    assert producer_go['compiled_lock_sha256'] == sha(TRIAL / 'COMPILED-BEFORE-OUTPUT.json')
    assert producer_go['baseline_parity_sha256'] == sha(TRIAL / 'BASELINE-PARITY.json')
    compiled = read(TRIAL / 'COMPILED-BEFORE-OUTPUT.json')
    assert compiled['source_freeze_sha256'] == own['candidate_freeze_sha256']
    assert set(compiled['libraries']) == {'canonical', 'input-floor'}
    assert all(row['returncode'] == 0 for row in compiled['commands'])
    for name, row in compiled['libraries'].items():
        assert sha(row['path']) == row['sha256']
        assert sha(TRIAL / 'models' / name / 'model.cpp') == row['source_sha256']
    baseline = read(TRIAL / 'BASELINE-PARITY.json')
    assert baseline['source_freeze_sha256'] == own['candidate_freeze_sha256']
    assert baseline['compiled_lock_sha256'] == sha(TRIAL / 'COMPILED-BEFORE-OUTPUT.json')
    assert baseline['all846_byte_exact'] is True
    assert len(baseline['records']) == 846
    verify(baseline['failure_files'])
    outputs = read(TRIAL / 'OUTPUTS-FROZEN.json')
    assert outputs['source_freeze_sha256'] == own['candidate_freeze_sha256']
    assert outputs['compiled_lock_sha256'] == sha(TRIAL / 'COMPILED-BEFORE-OUTPUT.json')
    assert outputs['baseline_parity_sha256'] == sha(TRIAL / 'BASELINE-PARITY.json')
    assert outputs['outputs'] == len(outputs['files']) == 846
    verify(outputs['files'])
    rows = read(TRIAL / 'RECORDS.json')['records']
    assert len(rows) == len({row['key'] for row in rows}) == 846
    assert sum(2 * row['frames'] for row in rows) == 1113128984
    assert set(outputs['files']) == {str(TRIAL / 'renders/input-floor' / row['key']) for row in rows}
    assert {row['key'] for row in baseline['records']} == {row['key'] for row in rows}
    return rows, baseline, outputs


def load(path, row):
    rate, values = wavfile.read(path)
    assert rate == row['rate'] and values.dtype == np.float32, str(path)
    assert values.shape == (row['frames'], 2), str(path)
    assert np.isfinite(values).all(), str(path)
    return np.ascontiguousarray(values)


def metric(actual, reference):
    assert actual.shape == reference.shape
    if not actual.size:
        return dict(words=0)
    delta = np.subtract(actual, reference, dtype=np.float64)
    magnitude = np.abs(delta)
    rms = float(np.sqrt(np.square(delta).mean(dtype=np.float64)))
    ref64 = np.asarray(reference, dtype=np.float64)
    reference_rms = float(np.sqrt(np.square(ref64).mean(dtype=np.float64)))
    actual_words, reference_words = actual.view(np.uint32), reference.view(np.uint32)
    def positions(words):
        result = words.astype(np.uint64)
        negative = (words & np.uint32(0x80000000)) != 0
        result[negative] = np.uint64(0xffffffff) - result[negative]
        result[~negative] += np.uint64(0x80000000)
        return result.astype(np.int64)
    peak = float(magnitude.max())
    return dict(peak_FS=peak, rms_FS=rms, reference_rms_FS=reference_rms,
        relative_rms_db=20 * math.log10(rms / reference_rms) if rms and reference_rms else None,
        equal_words=int(np.count_nonzero(actual_words == reference_words)),
        words=int(actual.size), bitwise_exact=bool(np.array_equal(actual_words, reference_words)),
        peak_pass=peak <= 1e-6, count_above_1e_minus6=int(np.count_nonzero(magnitude > 1e-6)),
        maximum_ordered_Float_distance=int(np.abs(positions(actual_words) - positions(reference_words)).max()),
        peak_at_frame_channel=[int(i) for i in np.unravel_index(int(magnitude.argmax()), magnitude.shape)])


def windows(row):
    if row['suite'] == 'color24':
        return dict(prefix=(0, row['prefix']), prime=(row['prefix'], row['prime_end']),
            preprobe=(row['prime_end'], row['onset']), probe=(row['onset'], row['window_end']),
            extra_tail=(row['window_end'], row['frames']), probe_plus_extra_tail=(row['onset'], row['frames']))
    split = min(row['frames'], row['prefix'] + int(row['rate']) // 10)
    return dict(prefix=(0, row['prefix']), first100ms=(row['prefix'], split), post100ms=(split, row['frames']))


def score(actual, reference, row):
    return dict(all=metric(actual, reference),
        per_channel=[metric(actual[:, channel], reference[:, channel]) for channel in (0, 1)],
        windows={name: metric(actual[begin:end], reference[begin:end])
                 for name, (begin, end) in windows(row).items()})


def metric_controls():
    words = np.array([[0, 0x80000000], [0x3f800000, 0xbf800000],
                      [0x00800000, 0x80800000]], dtype=np.uint32)
    values = words.view(np.float32)
    result = metric(values, np.zeros_like(values))
    assert result['words'] == 6 and result['equal_words'] == 1
    assert result['peak_FS'] == 1 and result['count_above_1e_minus6'] == 2
    assert result['rms_FS'] == float(np.sqrt(1 / 3))
    assert result['reference_rms_FS'] == 0 and result['relative_rms_db'] is None
    assert result['maximum_ordered_Float_distance'] == 0x3f800001
    assert result['peak_at_frame_channel'] == [1, 0]
    same = metric(values, values)
    assert same['bitwise_exact'] and same['rms_FS'] == 0 and same['equal_words'] == 6
    assert metric(values[:0], values[:0]) == dict(words=0)
    return dict(signed_zero_distance_and_mismatch=True, complete_both_channels=True,
                known_peak_RMS_count_index=True, exact_identity=True, empty_prefix_preserved=True)


def raw(go_path):
    rows, baseline, output_lock = preflight(go_path)
    folder = HERE / 'raw-audit'; folder.mkdir(exist_ok=False)
    audited, discrepancies = [], []
    def match(ours, theirs, label):
        if ours != theirs:
            discrepancies.append(dict(location=label, ours=ours, producer=theirs))
    try:
        controls = metric_controls()
        producer = read(TRIAL / 'RAW-RESULTS.json')
        assert producer['source_freeze_sha256'] == sha(TRIAL / 'FROZEN-BEFORE-BUILD.json')
        assert producer['output_lock_sha256'] == sha(TRIAL / 'OUTPUTS-FROZEN.json')
        by_key = {row['key']: row for row in producer['rows']}
        before_by_key = {row['key']: row for row in baseline['records']}
        assert len(by_key) == 846 and set(by_key) == {row['key'] for row in rows}
        for index, row in enumerate(rows):
            reference = load(row['reference'], row); golden = load(row['golden'], row)
            path = TRIAL / 'renders/input-floor' / row['key']; actual = load(path, row)
            before, after = score(golden, reference, row), score(actual, reference, row)
            old = before_by_key[row['key']]; recorded = by_key[row['key']]
            golden_raw_sha = hashlib.sha256(golden.tobytes()).hexdigest()
            assert old['native_golden_exact'] is True and old['canonical_native_exact'] is True
            assert old['native_raw_sha256'] == old['canonical_raw_sha256'] == old['golden_raw_sha256'] == golden_raw_sha
            match(before, old['before_reference'], row['key'] + '/baseline_score')
            match(before, recorded['before'], row['key'] + '/before_score')
            match(after, recorded['after'], row['key'] + '/after_score')
            for key in (*FIELDS, 'key', 'job', 'case', 'prefix', 'initial', 'events'):
                match(row[key], recorded[key], row['key'] + '/metadata/' + key)
            assert recorded['output'] == str(path) and recorded['sha256'] == output_lock['files'][str(path)]
            assert recorded['raw_audio_sha256'] == hashlib.sha256(actual.tobytes()).hexdigest()
            peak_delta = after['all']['peak_FS'] - before['all']['peak_FS']
            rms_delta = after['all']['rms_FS'] - before['all']['rms_FS']
            lost = before['all']['peak_pass'] and not after['all']['peak_pass']
            calculated = dict(max_delta_FS=peak_delta, RMS_delta_FS=rms_delta,
                strict_max_regression=peak_delta > 0, strict_RMS_regression=rms_delta > 0,
                old_peak_pass_lost=lost, passes_per_record_guard=peak_delta <= 1e-6 and rms_delta <= 1e-6 and not lost)
            for key, value in calculated.items():
                match(value, recorded[key], row['key'] + '/' + key)
            audited.append(dict(key=row['key'], metadata={k: row[k] for k in FIELDS},
                before=before, after=after, **calculated))
            if (index + 1) % 50 == 0:
                print('independent raw audit', index + 1, '/846', flush=True)
        means = {}
        for suite in ('all846', 'benchmark822', 'color24'):
            selected = audited if suite == 'all846' else [r for r in audited if r['metadata']['suite'] == suite]
            old_mean = float(np.mean([r['before']['all']['rms_FS'] for r in selected]))
            new_mean = float(np.mean([r['after']['all']['rms_FS'] for r in selected]))
            means[suite] = dict(records=len(selected), before_mean_RMS_FS=old_mean,
                                after_mean_RMS_FS=new_mean, nonincrease=new_mean <= old_mean)
        cohorts = []
        for key in sorted({tuple(r['metadata'][name] for name in FIELDS) for r in audited}):
            selected = [r for r in audited if tuple(r['metadata'][name] for name in FIELDS) == key]
            old_mean = float(np.mean([r['before']['all']['rms_FS'] for r in selected]))
            new_mean = float(np.mean([r['after']['all']['rms_FS'] for r in selected]))
            cohorts.append(dict(key=dict(zip(FIELDS, key)), records=len(selected), before_mean_RMS_FS=old_mean,
                                after_mean_RMS_FS=new_mean, nonincrease=new_mean <= old_mean))
        assert len(cohorts) == 26
        c0_keys = {r['key'] for r in rows if r['suite'] == 'color24' and r['kind'] == 'negative'}
        zero_keys = [r['key'] for r in rows if r['suite'] == 'color24' and r['probe'] == 'zero.wav']
        assert len(c0_keys) == 4 and len(zero_keys) == 8
        zero = [r for r in audited if r['key'] in zero_keys]
        zero_words = dict(keys=zero_keys, before_equal_words=sum(r['before']['all']['equal_words'] for r in zero),
            after_equal_words=sum(r['after']['all']['equal_words'] for r in zero),
            total_words=sum(r['after']['all']['words'] for r in zero),
            per_control=[dict(key=r['key'], before_equal_words=r['before']['all']['equal_words'],
                after_equal_words=r['after']['all']['equal_words'],
                nondecrease=r['after']['all']['equal_words'] >= r['before']['all']['equal_words']) for r in zero])
        gates = dict(all846_per_record_guards=all(r['passes_per_record_guard'] for r in audited),
            no_old_peak_pass_loss=not any(r['old_peak_pass_lost'] for r in audited),
            all846_and_both_suite_mean_RMS_nonincrease=all(r['nonincrease'] for r in means.values()),
            all_cohort_mean_RMS_nonincrease=all(r['nonincrease'] for r in cohorts),
            all4_C0_entire16384plus37_stereo_probe_word_exact=all(
                r['after']['windows']['probe_plus_extra_tail']['bitwise_exact'] for r in audited if r['key'] in c0_keys),
            all8_complete_zero_control_exact_word_counts_nondecrease=all(r['nondecrease'] for r in zero_words['per_control']),
            all8_zero_controls_complete_aggregate_exact_words_strictly_improved=
                zero_words['after_equal_words'] > zero_words['before_equal_words'])
        match(means, producer['means'], 'suite_means'); match(cohorts, producer['cohorts'], 'all26_joint_cohorts')
        match(zero_words, producer['zero_controls'], 'all8_complete_zero_controls'); match(gates, producer['gates'], 'all_raw_gates')
        maxima = [r['key'] for r in audited if r['strict_max_regression']]
        RMS = [r['key'] for r in audited if r['strict_RMS_regression']]
        match(maxima, producer['strict_max_regressions'], 'strict_peak_regression_list')
        match(RMS, producer['strict_RMS_regressions'], 'strict_RMS_regression_list')
        macro = next(r for r in audited if r['key'] == 'main-r44100-delayed/automation_jumps/probe.wav')
        timing = dict(key=macro['key'], max_delta_FS=macro['max_delta_FS'], RMS_delta_FS=macro['RMS_delta_FS'],
            strict_max_improved=macro['max_delta_FS'] < 0, strict_RMS_improved=macro['RMS_delta_FS'] < 0,
            old_timing_promotion_gates_applicable=False, no_timing_or_Color_fix_claim=True)
        match(timing, producer['timing_trial_target'], 'reported_unfixed_timing_target')
        preflight(go_path)
        dump(folder / 'RAW-AUDIT.json', dict(status='PASS' if not discrepancies else 'FAIL_DISCREPANCIES_RETAINED',
            source_freeze_sha256=sha(HERE / 'AUDITOR-FROZEN-BEFORE-READ.json'), completion_go_sha256=sha(go_path),
            producer_RAW_RESULTS_sha256=sha(TRIAL / 'RAW-RESULTS.json'), metric_controls=controls,
            complete_records=846, complete_stereo_words=sum(r['after']['all']['words'] for r in audited),
            independent_metrics_exactly_match_producer=not discrepancies, discrepancies=discrepancies,
            means=means, cohorts=cohorts, zero_controls=zero_words, gates=gates,
            strict_peak_regressions=maxima, strict_RMS_regressions=RMS, timing_trial_target=timing,
            all_rows=audited, no_alignment_normalization_trimming_floor_subtraction_or_selection=True,
            candidate_passes_all_raw_gates=all(gates.values()), sonic_identity_established=False))
        assert not discrepancies, 'Independent audit differences preserved in RAW-AUDIT.json'
        print('Independent full raw audit PASS; candidate gates:', gates, flush=True)
    except Exception as error:
        dump(folder / 'FAILURE.json', dict(error=repr(error), traceback=traceback.format_exc(),
            completed_records=len(audited), completed_keys=[r['key'] for r in audited], discrepancies=discrepancies,
            audit_incomplete_or_failed=True, no_tolerance_source_gate_or_selection_retry=True))
        raise


def instrument(go_path):
    rows, baseline, outputs = preflight(go_path)
    assert read(HERE / 'raw-audit/RAW-AUDIT.json')['status'] == 'PASS'
    folder = HERE / 'instrument-audit'; folder.mkdir(exist_ok=False)
    try:
        old_folder = V12 / 'color25-ftz-audit'
        sys.path.insert(0, str(old_folder))
        spec = importlib.util.spec_from_file_location('v12_independent_auditor', old_folder / 'audit.py')
        independent = importlib.util.module_from_spec(spec); spec.loader.exec_module(independent)
        assert Path(independent.fm.__file__).resolve() == (old_folder / 'independent_ftz.py').resolve()
        assert Path(independent.m.__file__).resolve() == (V12 / 'color25-direct-audit/exact_cells.py').resolve()
        arrays = {(row['job'], row['scalar'], row['probe']):
                  load(TRIAL / 'renders/input-floor' / row['key'], row)
                  for row in rows if row['suite'] == 'color24'}
        assert len(arrays) == 24
        # The inherited independent role switch selects the fixed C0-floor
        # predicate; it does not identify the candidate as the reference plugin.
        own_gates = independent.gates('reference', arrays)
        dump(folder / 'INDEPENDENT-INSTRUMENT.json', own_gates)
        recorded = read(TRIAL / 'INSTRUMENT-GATES.json')
        assert recorded['source_freeze_sha256'] == sha(TRIAL / 'FROZEN-BEFORE-BUILD.json')
        assert recorded['output_lock_sha256'] == sha(TRIAL / 'OUTPUTS-FROZEN.json')
        independent.compare_gates(own_gates, recorded['gates'])
        raw_report = read(HERE / 'raw-audit/RAW-AUDIT.json')
        combined = dict(raw_report['gates'], all10_inherited_instrument_gates=own_gates['all_pass'])
        assessment = read(TRIAL / 'ASSESSMENT.json')
        assert assessment['gates'] == combined
        assert assessment['all_declared_known_data_gates_pass'] == all(combined.values())
        assert assessment['source_freeze_sha256'] == sha(TRIAL / 'FROZEN-BEFORE-BUILD.json')
        assert assessment['raw_results_sha256'] == sha(TRIAL / 'RAW-RESULTS.json')
        assert assessment['instrument_receipt_sha256'] == sha(TRIAL / 'INSTRUMENT-GATES.json')
        assert assessment['sonic_identity_established'] is False
        preflight(go_path)
        dump(folder / 'FINAL-AUDIT.json', dict(status='PASS_INDEPENDENT_RAW_AND_INSTRUMENT_RESULT_AUDIT',
            raw_audit_sha256=sha(HERE / 'raw-audit/RAW-AUDIT.json'),
            complete_independent_instrument_sha256=sha(folder / 'INDEPENDENT-INSTRUMENT.json'),
            source_freeze_sha256=sha(HERE / 'AUDITOR-FROZEN-BEFORE-READ.json'), completion_go_sha256=sha(go_path),
            all10_instrument_flags_and_exact_cells_and_role_global_models_match=True,
            all846_full_raw_records_and_all26_joint_cohorts_recomputed=True,
            complete_stereo_words=raw_report['complete_stereo_words'], gates=combined,
            candidate_passes_all_declared_known_data_gates=all(combined.values()),
            independent_predicate_source=str(old_folder / 'audit.py'),
            predicate_scope='Operational conditional instrument model only; no private state, forcing location, coefficient identity or LTI claim.',
            legacy_RMS_audit_comparison='Inherited V12 compensated-summation comparison: rtol5e-13/atol1e-27 for diagnostic RMS only; exact gates/cells/words. Raw primary metrics compare exactly.',
            no_bias_or_waveform_correction_coefficient_fit_rerender_or_promotion=True,
            sonic_identity_established=False))
        print('Independent instrument/result audit PASS; all candidate gates:', all(combined.values()), flush=True)
    except Exception as error:
        dump(folder / 'FAILURE.json', dict(error=repr(error), traceback=traceback.format_exc(),
            no_changed_source_predicate_score_tolerance_or_candidate=True, audit_does_not_pass=True))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('raw', 'instrument'))
    parser.add_argument('--go', required=True)
    args = parser.parse_args()
    globals()[args.stage](args.go)
