#!/usr/bin/env python3
"""Root-gated build, baseline and one concrete candidate over930 recordings.

No plugin host or source rewriting. Build compiles a separately frozen
one concrete Float Color candidate, then stops. The canonical source is retained
without another build; old exact930 native proofs are reused explicitly. Common native
bridge/metrics are copied from the frozen V13 runner, with V14 windows added.
"""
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


def go(stage):
    value = p.read(OUT / 'ROOT-GO.json')
    assert value['frozen_before_sha256'] == p.sha(OUT / 'FROZEN-BEFORE.json')
    assert stage in value['stages'], 'Root authorization required before every execution stage.'
    amendment = p.read(OUT / 'SOURCE-PROVENANCE-AMENDMENT.json')
    assert value['provenance_amendment_sha256'] == p.sha(OUT / 'SOURCE-PROVENANCE-AMENDMENT.json')
    assert amendment['original_freeze_sha256'] == p.sha(OUT / 'FROZEN-BEFORE.json')
    assert amendment['original_runner_sha256'] == p.sha(OUT / 'run.py')
    p.verify(amendment['files'])
    if stage == 'candidate':
        assert value['compiled_lock_sha256'] == p.sha(OUT / 'COMPILED-BEFORE-OUTPUT.json')
    if stage == 'candidate':
        assert value['baseline_parity_sha256'] == p.sha(OUT / 'BASELINE-PARITY.json')
        assert value['candidate_lock_sha256'] == p.sha(OUT / 'CANDIDATE-LOCK.json')
    return value


def check():
    frozen = p.read(OUT / 'FROZEN-BEFORE.json')
    p.verify(frozen['files'])
    assert frozen['records'] == 930 and frozen['raw_stereo_words'] == p.TOTAL_WORDS
    assert frozen['holdout_records'] == 0
    assert p.sha(p.CANONICAL / 'plugins/Fatstack/src/Fatstack.cpp') == p.RAW_SHA
    assert p.sha(p.OLD / 'render.dylib') == p.NATIVE_SHA
    assert p.sha(p.OLD / 'bridge.cpp') == p.BRIDGE_SHA
    assert frozen['protocol_sha256'] == p.sha(OUT / 'PROTOCOL.json')
    assert frozen['expected_inputs_sha256'] == p.sha(OUT / 'EXPECTED-INPUTS.json')
    p.verify(p.read(OUT / 'EXPECTED-INPUTS.json')['files'])
    rows = p.read(OUT / 'RECORDS.json')['records']
    assert len(rows) == len({r['key'] for r in rows}) == 930
    assert sum(2 * r['frames'] for r in rows) == p.TOTAL_WORDS
    assert p.read(OUT / 'PROTOCOL.json') == p.protocol(rows)
    expected = p.read(OUT / 'EXPECTED-INPUTS.json')['files']
    assert all(row['latency'] == p.latency_metadata(row, expected) for row in rows)
    return rows


def fail(stage, error):
    path = OUT / (stage + '-FAILURE.json')
    if not path.exists():
        p.dump(path, {'stage': stage, 'error': repr(error),
            'existing_outputs_preserved': True, 'no_source_or_gate_retry': True})


def build():
    go('build'); check()
    assert not (OUT / 'COMPILED-BEFORE-OUTPUT.json').exists()
    assert not (OUT / 'renders').exists() and not list(p.TRIAL.rglob('*.dylib'))
    freeze_path = p.TRIAL / 'SOURCE-FROZEN.json'; source_freeze = p.read(freeze_path)
    p.verify(source_freeze['files']); libraries = {}; receipts = []
    try:
        version = subprocess.run([str(p.COMPILER), '--version'], capture_output=True, text=True, check=True)
        for name, command in p.read(p.TRIAL / 'BUILD-COMMANDS.json')['commands'].items():
            folder = p.TRIAL / name
            result = subprocess.run(command, capture_output=True, text=True)
            receipt = dict(model=name, command=command, returncode=result.returncode,
                stdout=result.stdout, stderr=result.stderr,
                source_freeze_sha256=p.sha(freeze_path),
                source_sha256=p.sha(folder / 'model.cpp'), bridge_sha256=p.sha(folder / 'bridge.cpp'))
            if result.returncode == 0: receipt['library_sha256'] = p.sha(folder / 'render.dylib')
            p.dump(OUT / ('COMPILE-' + name + '.json'), receipt); receipts.append(receipt)
            assert result.returncode == 0
            libraries[name] = dict(path=str(folder / 'render.dylib'),
                sha256=receipt['library_sha256'], source_sha256=receipt['source_sha256'])
        check(); p.verify(source_freeze['files'])
        p.dump(OUT / 'COMPILED-BEFORE-OUTPUT.json', dict(
            source_freeze_sha256=p.sha(OUT / 'FROZEN-BEFORE.json'),
            candidate_source_freeze_sha256=p.sha(freeze_path), libraries=libraries,
            commands=receipts, compiler_version=version.stdout, no_library_loaded_yet=True))
        paths = dict(source=p.TRIAL / 'float-color/model.cpp', library=p.TRIAL / 'float-color/render.dylib',
            source_freeze=freeze_path, build_receipt=OUT / 'COMPILE-float-color.json',
            source_diff=p.TRIAL / 'SOURCE-DIFF.patch')
        lock = dict(candidate_count=1, canonical_base_sha256=p.RAW_SHA,
            source_frozen_before_build=True,
            rationale='Current209 Float Color fallback with unchanged exact-unity shortcut, informed by V6 Color Float arithmetic evidence. Earlier V6/V8 variants lacked the later unity shortcut; all their failures remain preserved. This is a known-data mechanism experiment only.')
        for kind, path in paths.items(): lock.update({kind + '_file': str(path), kind + '_sha256': p.sha(path)})
        p.dump(OUT / 'CANDIDATE-LOCK.json', lock)
        print('One Float Color candidate compiled and pinned; no DSP library loaded.', flush=True)
    except Exception as error: fail('BUILD', error); raise


def compiled():
    lock = p.read(OUT / 'COMPILED-BEFORE-OUTPUT.json')
    assert lock['source_freeze_sha256'] == p.sha(OUT / 'FROZEN-BEFORE.json')
    assert lock['candidate_source_freeze_sha256'] == p.sha(p.TRIAL / 'SOURCE-FROZEN.json')
    assert set(lock['libraries']) == {'float-color'}
    commands = p.read(p.TRIAL / 'BUILD-COMMANDS.json')['commands']
    receipts = {r['model']: r for r in lock['commands']}
    assert len(receipts) == len(lock['commands']) == 1
    for name, row in lock['libraries'].items():
        assert row['path'] == str(p.TRIAL / name / 'render.dylib')
        assert receipts[name] == p.read(OUT / ('COMPILE-' + name + '.json'))
        assert receipts[name]['command'] == commands[name] and receipts[name]['returncode'] == 0
        assert receipts[name]['source_freeze_sha256'] == lock['candidate_source_freeze_sha256']
        assert receipts[name]['source_sha256'] == row['source_sha256']
        assert receipts[name]['library_sha256'] == row['sha256'] == p.sha(row['path'])
        assert p.sha(p.TRIAL / name / 'model.cpp') == row['source_sha256']
        assert receipts[name]['bridge_sha256'] == p.sha(p.TRIAL / name / 'bridge.cpp') == p.BRIDGE_SHA
    assert p.sha(p.TRIAL / 'canonical209/model.cpp') == p.RAW_SHA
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


def rawsha(samples): return p.hashlib.sha256(samples.tobytes()).hexdigest()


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
    if row['suite'] == 'color_eq84':
        result = dict(prefix=(0, row['prefix']), active=(row['active_begin'], row['tail_begin']),
                      tail=(row['tail_begin'], row['frames']))
        result.update({name: (value['begin'], value['end']) for name, value in row['windows'].items()})
        return result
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


def adopted_proof(rows):
    """Strict metadata/source/receipt identity; no new or blind replay claim."""
    assert p.sha(p.V13 / 'BASELINE-PARITY.json') == p.EXPECTED['v13_baseline']
    assert p.sha(p.V14 / 'RENDER-h2-arm64.json') == p.EXPECTED['v14_h2']
    old = p.read(p.V13 / 'BASELINE-PARITY.json')
    assert old['all846_byte_exact'] and len(old['records']) == 846
    assert old['source_freeze_sha256'] == p.sha(p.V13 / 'FROZEN-BEFORE-BUILD.json')
    assert old['compiled_lock_sha256'] == p.sha(p.V13 / 'COMPILED-BEFORE-OUTPUT.json')
    previous_compile = p.read(p.V13 / 'COMPILED-BEFORE-OUTPUT.json')
    assert previous_compile['source_freeze_sha256'] == old['source_freeze_sha256']
    control = previous_compile['libraries']['canonical']
    assert control['source_sha256'] == p.RAW_SHA and p.sha(control['path']) == control['sha256']
    old_freeze = p.read(p.V13 / 'FROZEN-BEFORE-BUILD.json')
    assert old_freeze['canonical_source_sha256'] == p.RAW_SHA
    assert old_freeze['files'][str(p.OLD / 'render.dylib')] == p.NATIVE_SHA
    assert old_freeze['files'][str(p.V13 / 'source209/bridge.cpp')] == p.BRIDGE_SHA
    assert old_freeze['files'][str(p.V13 / 'models/canonical/bridge.cpp')] == p.BRIDGE_SHA
    assert p.sha(p.OLD / 'bridge.cpp') == p.BRIDGE_SHA
    original13 = {r['key']: r for r in p.read(p.V13 / 'RECORDS.json')['records']}
    exact13 = {r['key']: r for r in old['records']}
    assert len(original13) == len(exact13) == 846 and set(original13) == set(exact13)
    h2 = p.read(p.V14 / 'RENDER-h2-arm64.json')
    assert h2['source_freeze_sha256'] == p.EXPECTED['v14_freeze']
    assert h2['native_lock_sha256'] == p.sha(p.V14 / 'NATIVE-PREDICTIONS-FROZEN.json')
    assert h2['outputs'] == 84 and h2['native_parity']['all84_byte_exact']
    assert h2['native_parity']['words'] == 197135072
    assert all(r['returncode'] == 0 for r in h2['runs']) and len(h2['runs']) == 12
    lock14 = p.read(p.V14 / 'ARTIFACT-LOCK.json')
    assert lock14['raw_source_sha256'] == p.RAW_SHA
    assert lock14['pins'][str(p.OLD / 'render.dylib')] == p.NATIVE_SHA
    assert lock14['native_bridge_sha256'] == p.BRIDGE_SHA
    original14 = {r['key']: r for r in p.read(p.V14 / 'RECORDS.json')['records']}
    exact14 = {r['key']: r for r in h2['native_parity']['rows']}
    assert len(original14) == len(exact14) == 84 and set(original14) == set(exact14)
    expected_files = p.read(OUT / 'EXPECTED-INPUTS.json')['files']; proof = {}
    for row in rows:
        if row['suite'] != 'color_eq84':
            assert {k: value for k, value in row.items() if k != 'latency'} == original13[row['key']], 'Every original normalized parameter/event/rate/block and file identity must match.'
            item = exact13[row['key']]
            assert item['native_golden_exact'] and item['canonical_native_exact']
            assert item['native_raw_sha256'] == item['canonical_raw_sha256'] == item['golden_raw_sha256']
            words = item['before_reference']['all']['words']
            proof[row['key']] = dict(receipt='V13', raw_audio_sha256=item['golden_raw_sha256'], words=words)
        else:
            key = row['key'].removeprefix('color-eq/'); original = original14[key]
            assert row['key'] == 'color-eq/' + original['key']
            assert all(row[k] == value for k, value in original.items() if k != 'key')
            assert row['golden'] == original['outputs']['h2-arm64']
            assert row['reference'] == original['outputs']['reference']
            item = exact14[key]
            assert item['metric']['byte_exact'] and item['metric']['max_FS'] == 0
            assert item['metric']['equal_words'] == item['metric']['words']
            assert item['native_raw_sha256'] == item['actual_raw_sha256']
            assert h2['files'][row['golden']] == expected_files[row['golden']]
            proof[row['key']] = dict(receipt='V14', raw_audio_sha256=item['actual_raw_sha256'],
                                      words=item['metric']['words'])
        assert proof[row['key']]['words'] == 2 * row['frames']
        assert expected_files[row['golden']] == row['golden_sha256']
        assert expected_files[row['reference']] == row['reference_sha256']
        assert all(path in expected_files for path in row['manifests'].values())
        assert row['latency'] == p.latency_metadata(row, expected_files)
    assert len(proof) == 930 and sum(r['words'] for r in proof.values()) == p.TOTAL_WORDS
    return proof


def baseline():
    go('baseline'); rows = check(); proof = adopted_proof(rows)
    assert not (OUT / 'BASELINE-PARITY.json').exists() and not (OUT / 'renders').exists()
    results = []
    try:
        for number, row in enumerate(rows):
            golden = load(row['golden'], row); reference = load(row['reference'], row)
            digest = rawsha(golden)
            assert digest == proof[row['key']]['raw_audio_sha256'], row['key']
            results.append(dict(key=row['key'], suite=row['suite'],
                adopted_exact_proof=proof[row['key']], golden_raw_sha256=digest,
                original_row_parameters_events_rate_block_file_identity_exact=True,
                latency_metadata=row['latency'],
                before_reference=score(golden, reference, row)))
            if (number + 1) % 25 == 0: print('baseline metrics', number + 1, '/930', flush=True)
        check(); adopted_proof(rows)
        p.dump(OUT / 'BASELINE-PARITY.json', dict(source_freeze_sha256=p.sha(OUT / 'FROZEN-BEFORE.json'),
            records=results, all930_byte_exact_by_reused_prior_proof=True, raw_stereo_words=p.TOTAL_WORDS,
            V13_prior_baseline_sha256=p.EXPECTED['v13_baseline'],
            V14_prior_H2_sha256=p.EXPECTED['v14_h2'], accepted_native_sha256=p.NATIVE_SHA,
            all_baseline_reference_full_raw_metrics_freshly_recomputed=True,
            all1860_original_file_records_report_zero_latency_and_disable_compensation=True,
            original_sample_positions_no_alignment_latencycompensation_shift_or_padding=True,
            causal_onset_not_measured_by_host_latency_metadata=True,
            explicitly_reused_known_proof_not_new_blind_replay=True,
            exact_output_alias='All baseline words alias pinned actual H2 golden WAVs with exact old native proof.',
            no_candidate_output=True, no_library_loaded_or_native_build_replay=True))
    except Exception as error: fail('BASELINE', error); raise


def verify_baseline(rows):
    proof = adopted_proof(rows); value = p.read(OUT / 'BASELINE-PARITY.json')
    assert value['source_freeze_sha256'] == p.sha(OUT / 'FROZEN-BEFORE.json')
    assert value['accepted_native_sha256'] == p.NATIVE_SHA
    assert value['all930_byte_exact_by_reused_prior_proof'] and value['raw_stereo_words'] == p.TOTAL_WORDS
    assert value['V13_prior_baseline_sha256'] == p.EXPECTED['v13_baseline']
    assert value['V14_prior_H2_sha256'] == p.EXPECTED['v14_h2']
    assert value['all_baseline_reference_full_raw_metrics_freshly_recomputed']
    assert value['all1860_original_file_records_report_zero_latency_and_disable_compensation']
    assert value['original_sample_positions_no_alignment_latencycompensation_shift_or_padding']
    assert len(value['records']) == 930
    assert {r['key'] for r in value['records']} == {r['key'] for r in rows}
    assert all(r['adopted_exact_proof'] == proof[r['key']] and
               r['golden_raw_sha256'] == proof[r['key']]['raw_audio_sha256'] and
               r['original_row_parameters_events_rate_block_file_identity_exact'] for r in value['records'])
    original = {r['key']: r for r in rows}
    assert all(r['latency_metadata'] == original[r['key']]['latency'] for r in value['records'])
    return value


def candidate_lock():
    compiled()
    lock = p.read(OUT / 'CANDIDATE-LOCK.json')
    assert lock['canonical_base_sha256'] == p.RAW_SHA and lock['candidate_count'] == 1
    assert lock['rationale'] and lock['source_frozen_before_build'] is True
    for kind in ['source', 'library', 'source_freeze', 'build_receipt', 'source_diff']:
        assert p.sha(lock[kind + '_file']) == lock[kind + '_sha256']
    assert lock['source_sha256'] != p.RAW_SHA
    assert lock['source_file'] == str(p.TRIAL / 'float-color/model.cpp')
    assert lock['library_file'] == str(p.TRIAL / 'float-color/render.dylib')
    assert lock['source_freeze_file'] == str(p.TRIAL / 'SOURCE-FROZEN.json')
    freeze = p.read(lock['source_freeze_file']); p.verify(freeze['files'])
    assert freeze['no_build_or_candidate_output_yet'] is True
    assert freeze['files'][lock['source_file']] == lock['source_sha256']
    assert freeze['files'][str(p.OLD / 'bridge.cpp')] == p.BRIDGE_SHA
    for path in [p.COMPILER, p.SDK / 'usr/include/c++/v1/cmath', p.SDK / 'usr/include/math.h',
                 p.OLD / 'LICENSE', p.OLD / 'framework/LICENSE', p.OLD / 'FastApproxMath.h',
                 p.OLD / 'FloatGainMapping.h']:
        assert freeze['files'][str(path)] == p.read(OUT / 'EXPECTED-INPUTS.json')['files'][str(path)]
    receipt = p.read(lock['build_receipt_file'])
    assert receipt['source_freeze_sha256'] == lock['source_freeze_sha256']
    assert receipt['source_sha256'] == lock['source_sha256']
    assert receipt['bridge_sha256'] == p.BRIDGE_SHA
    assert receipt['library_sha256'] == lock['library_sha256'] and receipt['returncode'] == 0
    command = receipt['command']
    assert command[0] == str(p.COMPILER)
    assert all(flag in command for flag in ['-fno-fast-math', '-ffp-contract=off',
        '-fno-associative-math', '-nostdinc++', '-isysroot'])
    assert str(p.SDK) in command
    assert not any(flag in command for flag in ['-ffast-math', '-Ofast'])
    return lock


def response(rows, outputs):
    """Fixed original-bin diagnostic, with all1536 errors retained."""
    frequencies = p.read(p.V14 / 'FREQUENCIES.json')
    bins = np.asarray(frequencies['bins'], dtype=np.int64)
    assert len(bins) == 96
    targets = set(p.target_keys(rows)); results = []; cache = {}
    def samples(row, role):
        path = outputs[row['key']] if role == 'candidate' else row['golden'] if role == 'baseline' else row['reference']
        if path not in cache: cache[path] = load(path, row)
        return cache[path]
    for row in rows:
        if row['key'] not in targets: continue
        matches = [r for r in rows if r['suite'] == 'color_eq84' and r['kind'] == 'low' and
                   r['rate'] == row['rate'] and r['history'] == row['history'] and
                   r['level'] == row['level'] and r['color'] == 0.]
        assert len(matches) == 1; zero = matches[0]
        for period, start in enumerate(row['windows']['settled']['period_starts']):
            count = row['period_frames']; stop = start + count
            transfers = {}
            for role in ['baseline', 'candidate', 'reference']:
                y = np.fft.rfft(samples(row, role)[start:stop].astype(np.float64), axis=0)[bins]
                z = np.fft.rfft(samples(zero, role)[start:stop].astype(np.float64), axis=0)[bins]
                assert np.isfinite(y).all() and np.isfinite(z).all() and np.all(np.abs(z) > 0)
                transfers[role] = y / z
            errors = {}
            for role in ['baseline', 'candidate']:
                relative = transfers[role] / transfers['reference']
                assert np.isfinite(relative).all() and np.all(np.abs(relative) > 0)
                errors[role] = (20 * np.log10(np.abs(relative)), np.degrees(np.angle(relative)))
            for index, k in enumerate(bins):
                for channel in range(2):
                    results.append(dict(key=row['key'], color=row['color'], level=row['level'],
                        period=period, channel=channel, frequency_hz=float(k / 2),
                        before_gain_error_db=float(errors['baseline'][0][index, channel]),
                        after_gain_error_db=float(errors['candidate'][0][index, channel]),
                        before_phase_error_degrees=float(errors['baseline'][1][index, channel]),
                        after_phase_error_degrees=float(errors['candidate'][1][index, channel])))
    assert len(results) == 1536
    summary = {}
    for name, field in [('magnitude', 'gain_error_db'), ('phase', 'phase_error_degrees')]:
        before = max(abs(r['before_' + field]) for r in results)
        after = max(abs(r['after_' + field]) for r in results)
        summary[name] = dict(before_max_abs=before, after_max_abs=after, strictly_improves=after < before)
    return dict(rows=results, summary=summary, bins=96, no_fit_alignment_or_frequency_interpolation=True,
                secondary_diagnostic_not_primary_record_pass=True)


def aggregates(rows):
    def summary(selected):
        old = float(np.mean([r['before']['all']['rms_FS'] for r in selected]))
        new = float(np.mean([r['after']['all']['rms_FS'] for r in selected]))
        return dict(records=len(selected), before_mean_RMS_FS=old, after_mean_RMS_FS=new, nonincrease=new <= old)
    suites = {'all930': summary(rows)}
    suites.update({suite: summary([r for r in rows if r['suite'] == suite]) for suite in p.COUNTS})
    cohorts = []
    for key in sorted({tuple(r[k] for k in p.COHORT_FIELDS) for r in rows}):
        selected = [r for r in rows if tuple(r[k] for k in p.COHORT_FIELDS) == key]
        cohorts.append(dict(key=dict(zip(p.COHORT_FIELDS, key)), **summary(selected)))
    individual = []
    for field in p.COHORT_FIELDS:
        for value in sorted({r[field] for r in rows}, key=str):
            individual.append(dict(field=field, value=value, **summary([r for r in rows if r[field] == value])))
    return suites, cohorts, individual


def candidate():
    go('candidate'); rows = check(); baseline_receipt = verify_baseline(rows); lock = candidate_lock()
    assert not (OUT / 'renders').exists() and not (OUT / 'RAW-RESULTS.json').exists()
    library, function = api(lock['library_file'])
    before = {r['key']: r['before_reference'] for r in baseline_receipt['records']}
    results = []; files = {}; outputs = {}
    try:
        for number, row in enumerate(rows):
            samples = load(row['input'], row); reference = load(row['reference'], row)
            result = render(function, row, samples)
            path = OUT / 'renders/candidate' / row['key']; save(path, row, result)
            files[str(path)] = p.sha(path); outputs[row['key']] = str(path)
            after = score(result, reference, row); old = before[row['key']]
            peak_delta = after['all']['peak_FS'] - old['all']['peak_FS']
            rms_delta = after['all']['rms_FS'] - old['all']['rms_FS']
            item = {k: row[k] for k in ['key', 'job', 'case', 'suite', 'kind', 'family',
                'rate', 'history', 'block', 'scalar', 'prefix']}
            item.update(before=old, after=after, max_delta_FS=peak_delta, RMS_delta_FS=rms_delta,
                strict_max_regression=peak_delta > 0, strict_RMS_regression=rms_delta > 0,
                old_peak_pass_lost=old['all']['peak_pass'] and not after['all']['peak_pass'],
                passes_per_record_guard=peak_delta <= 1e-6 and rms_delta <= 1e-6 and
                    not (old['all']['peak_pass'] and not after['all']['peak_pass']),
                output=str(path), sha256=files[str(path)], raw_audio_sha256=rawsha(result),
                initial=row['initial'], events=row['events'], latency_metadata=row['latency'],
                original_positions_no_shift_padding_alignment_latencycompensation=True)
            for name in ['probe', 'color', 'level']:
                if name in row: item[name] = row[name]
            results.append(item)
            if (number + 1) % 25 == 0: print('candidate', number + 1, '/930', flush=True)
        # Lock every full raw candidate output before any target spectrum score.
        p.dump(OUT / 'OUTPUTS-FROZEN.json', dict(files=files, outputs=930,
            raw_stereo_words=p.TOTAL_WORDS, source_freeze_sha256=p.sha(OUT / 'FROZEN-BEFORE.json'),
            candidate_lock_sha256=p.sha(OUT / 'CANDIDATE-LOCK.json'),
            baseline_parity_sha256=p.sha(OUT / 'BASELINE-PARITY.json'),
            full_raw_unchanged_plans_no_new_reference=True))
        spectra = response(rows, outputs)
        p.dump(OUT / 'TARGET-RESPONSE.json', spectra)
        means, cohorts, individual = aggregates(results)
        target = [r for r in results if r['key'] in p.target_keys(rows)]; assert len(target) == 4
        target_before = float(np.mean([r['before']['all']['rms_FS'] for r in target]))
        target_after = float(np.mean([r['after']['all']['rms_FS'] for r in target]))
        gates = dict(all930_per_record_guards=all(r['passes_per_record_guard'] for r in results),
            no_old_peak_pass_loss=not any(r['old_peak_pass_lost'] for r in results),
            overall_and_every_suite_mean_RMS_nonincrease=all(r['nonincrease'] for r in means.values()),
            every_full_cohort_mean_RMS_nonincrease=all(r['nonincrease'] for r in cohorts),
            every_individual_field_mean_RMS_nonincrease=all(r['nonincrease'] for r in individual),
            each_of_four_target_complete_RMS_strictly_improves=all(r['after']['all']['rms_FS'] < r['before']['all']['rms_FS'] for r in target),
            target_mean_complete_RMS_strictly_improves=target_after < target_before,
            target_response_max_abs_magnitude_error_strictly_improves=spectra['summary']['magnitude']['strictly_improves'],
            target_response_max_abs_circular_phase_error_strictly_improves=spectra['summary']['phase']['strictly_improves'])
        check(); verify_baseline(rows); candidate_lock()
        p.dump(OUT / 'RAW-RESULTS.json', dict(gates=gates, all_known_data_gates_pass=all(gates.values()),
            means=means, cohorts=cohorts, individual_field_groups=individual,
            target_complete_RMS=dict(keys=p.target_keys(rows), before_mean_RMS_FS=target_before,
                after_mean_RMS_FS=target_after,
                each_record=[dict(key=r['key'], before_RMS_FS=r['before']['all']['rms_FS'],
                                  after_RMS_FS=r['after']['all']['rms_FS'],
                                  strictly_improves=r['after']['all']['rms_FS'] < r['before']['all']['rms_FS']) for r in target]), rows=results,
            strict_max_regressions=[r['key'] for r in results if r['strict_max_regression']],
            strict_RMS_regressions=[r['key'] for r in results if r['strict_RMS_regression']],
            source_freeze_sha256=p.sha(OUT / 'FROZEN-BEFORE.json'),
            output_lock_sha256=p.sha(OUT / 'OUTPUTS-FROZEN.json'),
            target_response_sha256=p.sha(OUT / 'TARGET-RESPONSE.json'),
            known_data_only_no_promotion=True, fresh_validation_still_required=True,
            sonic_identity_established=False, old_failures_remain_failures=True,
            promotion_blocked_on_separate_measured_causal_onset_latency_study=True,
            no_lag_explained_as_intentional_before_investigation=True,
            host_reported_zero_latency_not_claimed_measured_causal_onset=True))
        print('All known-data gates:', all(gates.values()), gates, flush=True)
    except Exception as error: fail('CANDIDATE', error); raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['check', 'build', 'baseline', 'candidate'])
    stage = parser.parse_args().stage
    if stage == 'check': go('check'); check(); print('All expected source/data pins verified; no sample decode or DSP load.')
    else: globals()[stage]()
