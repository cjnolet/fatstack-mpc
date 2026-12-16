#!/usr/bin/env python3
"""Post-hoc independent WAV audit; no rendering, shifting, fitting or DSP import."""
from collections import Counter
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
sys.dont_write_bytecode = True
import numpy as np
from scipy.io import wavfile
OUT = Path(__file__).resolve().parent
STUDY = OUT.parent / 'latency-check'
FINAL = STUDY / 'analysis-complete/RESULTS.json'
RESULTS_SHA = '6ef76808d9c2df2e09592010695bc52f8be5e8eac5fc98afa6a3cf6b295aaade'
ROLES = ('native-h2', 'h2-arm64', 'reference', 'native-candidate')
THRESHOLD = 6.25e-9


def read(path): return json.loads(Path(path).read_text())
def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''): h.update(block)
    return h.hexdigest()
def dump(path, value):
    with Path(path).open('x') as f: json.dump(value, f, indent=2, allow_nan=False); f.write('\n')
def first(mask):
    found = np.nonzero(mask)[0]
    return int(found[0]) if len(found) else None
def distribution(values): return dict(sorted(Counter(str(v) for v in values).items()))


def observe(probe, control, onset):
    delta = probe.astype(np.float64) - control.astype(np.float64)
    exact = probe.view(np.uint32) != control.view(np.uint32)
    absolute = np.abs(delta)
    exact_frame = first(exact.any(axis=1)); significant = first((absolute >= THRESHOLD).any(axis=1))
    peak_frame, peak_channel = map(int, np.unravel_index(absolute.argmax(), absolute.shape))
    return dict(first_exact_word_difference_frame=exact_frame,
        first_exact_word_difference_offset=None if exact_frame is None else exact_frame-onset,
        first_significant_difference_frame=significant,
        significant_causal_onset_offset=None if significant is None else significant-onset,
        prefix_words_equal=not bool(exact[:onset].any()),
        prefix_word_differences=int(exact[:onset].sum()),
        prefix_max_difference_FS=float(absolute[:onset].max()),
        prefix_difference_RMS_FS=float(np.sqrt(np.mean(delta[:onset] ** 2))),
        peak_frame=peak_frame, peak_channel=peak_channel, peak_offset_samples=peak_frame-onset,
        peak_difference_FS=float(absolute[peak_frame, peak_channel]),
        per_channel=[dict(first_exact=first(exact[:, ch]), first_significant=first(absolute[:, ch] >= THRESHOLD)) for ch in range(2)]), delta


def main():
    assert sha(FINAL) == RESULTS_SHA
    result = read(FINAL)
    assert result['conditions'] == 54 and result['complete_raw_records'] == 108
    assert len(result['onsets']) == 216 and len(result['raw']) == 108
    assert result['all_complete_raw_scores_at_original_positions']
    assert result['no_shift_alignment_padding_trim_or_fitted_gain']
    assert result['actual_candidate_VST_not_measured']
    assert result['source_freeze_sha256'] == sha(STUDY / 'FROZEN-BEFORE.json')
    for path, digest in result['files'].items(): assert sha(path) == digest, path
    receipts = {role: read(STUDY / filename) for role, filename in [
        ('native-h2', 'NATIVE-h2.json'), ('native-candidate', 'NATIVE-candidate.json'),
        ('h2-arm64', 'RENDER-h2-arm64.json'), ('reference', 'RENDER-reference.json')]}
    expected = {path: digest for receipt in receipts.values() for path, digest in receipt['files'].items()}
    records = read(STUDY / 'RECORDS.json')['records']
    by_condition = {}
    for row in records: by_condition.setdefault((row['job'], row['case']), {})[Path(row['input']).name] = row
    declared = {(r['role'], r['job'], r['case']): r for r in result['onsets']}
    assert len(by_condition) == 54 and len(declared) == 216
    audited = []; candidate_impacts = []; examples = {}; actual_native_equal_files = 0
    for (job, case), pair in sorted(by_condition.items()):
        assert set(pair) == {'probe.wav', 'control.wav'}
        row = pair['probe.wav']; streams = {}; stats = {}
        for role in ROLES:
            arrays = []
            for name in ['probe.wav', 'control.wav']:
                path = pair[name]['outputs'][role]
                assert sha(path) == expected[path], path
                rate, array = wavfile.read(path)
                assert rate == row['rate'] and array.dtype == np.float32
                assert array.shape == (row['frames'], 2) and np.isfinite(array).all()
                arrays.append(array)
            calculated, delta = observe(*arrays, row['onset'])
            official = declared[role, job, case]['diagnostic']
            assert official['fixed_significant_threshold_FS'] == THRESHOLD
            assert official['known_input_onset_frame'] == row['onset']
            assert all(calculated[k] == official[k] for k in calculated), (role, job, case)
            assert declared[role, job, case]['rate'] == row['rate']
            audited.append(dict(role=role, job=job, case=case, rate=row['rate'], block=row['block'],
                                mode=row['mode'], color=row['color'], **calculated))
            streams[role] = arrays; stats[role] = calculated
            if row['mode'] == 'warm' and row['rate'] == 48000 and row['block'] == 128 and role != 'native-h2':
                examples[role, case] = dict(response=delta[row['onset']:, 0] / .0625,
                    official=official, rate=row['rate'])
        for a, b in zip(streams['native-h2'], streams['h2-arm64']):
            assert a.tobytes() == b.tobytes(); actual_native_equal_files += 1
        old, new = stats['native-h2'], stats['native-candidate']
        candidate_impacts.append(dict(job=job, case=case, rate=row['rate'], block=row['block'], mode=row['mode'],
            significant_onset_offset_unchanged=old['significant_causal_onset_offset'] == new['significant_causal_onset_offset'],
            exact_onset_offset_unchanged=old['first_exact_word_difference_offset'] == new['first_exact_word_difference_offset'],
            peak_offset_delta_samples=new['peak_offset_samples']-old['peak_offset_samples'],
            prefix_max_before_FS=old['prefix_max_difference_FS'], prefix_max_after_FS=new['prefix_max_difference_FS']))
    assert actual_native_equal_files == 108
    host = {}
    for role, manifests in result['reported_latency_metadata'].items():
        values = []
        for entry in manifests:
            assert sha(entry['file']) == entry['sha256']
            manifest = read(entry['file'])
            assert manifest['latency_compensation'] is False and entry['latency_compensation'] is False
            assert entry['files'] == [dict(file=f['file'], reported_latency_samples=f['latency_samples']) for f in manifest['files']]
            values += [f['latency_samples'] for f in manifest['files']]
        assert len(values) == 108
        host[role] = distribution(values)
    groups = {}
    for role in ROLES:
        selected = [r for r in audited if r['role'] == role]
        groups[role] = dict(conditions=len(selected),
            significant_offset_samples=distribution(r['significant_causal_onset_offset'] for r in selected),
            exact_offset_samples=distribution(r['first_exact_word_difference_offset'] for r in selected),
            peak_offset_samples=distribution(r['peak_offset_samples'] for r in selected),
            nonzero_prefix_conditions=sum(r['prefix_word_differences'] > 0 for r in selected),
            maximum_prefix_difference_FS=max(r['prefix_max_difference_FS'] for r in selected),
            maximum_prefix_difference_RMS_FS=max(r['prefix_difference_RMS_FS'] for r in selected))
    # Concrete examples only, selected after reading the completed result metadata.
    # Independent central derivative checks the saved group-delay units/formula.
    frequency_examples = []
    for (role, case), item in sorted(examples.items()):
        response = item['response']; n = len(response); rate = item['rate']
        spectrum = np.fft.rfft(response); frequency = np.fft.rfftfreq(n, 1 / rate)
        omega = 2 * np.pi * frequency / rate
        wanted = {int(round(target * n / rate)): target for target in [100, 1000, 10000]}
        selected = {}
        with gzip.open(item['official']['frequency_diagnostic']['path'], 'rt', newline='') as stream:
            reader = csv.DictReader(stream)
            for k, line in enumerate(reader):
                if k in wanted: selected[k] = line
                if k >= max(wanted): break
        assert len(selected) == 3
        valid = np.abs(spectrum) > 1e-12
        for k, target in wanted.items():
            left = k
            while left > 0 and valid[left-1]: left -= 1
            right = k+1
            while right < len(valid) and valid[right]: right += 1
            phase = np.unwrap(np.angle(spectrum[left:right])); local = k-left
            assert local > 0 and local+1 < len(phase) and valid[k-1:k+2].all()
            central_group = -(phase[local+1]-phase[local-1]) / (omega[k+1]-omega[k-1])
            line = selected[k]
            assert abs(float(line['frequency_Hz'])-frequency[k]) < 1e-10
            assert abs(float(line['magnitude'])-abs(spectrum[k])) < 1e-12
            assert abs(float(line['phase_radians_unwrapped'])-phase[local]) < 1e-10
            assert abs(float(line['group_delay_samples'])-central_group) < 1e-7
            frequency_examples.append(dict(role=role, case=case, requested_frequency_Hz=target,
                sampled_frequency_Hz=float(frequency[k]), magnitude=float(abs(spectrum[k])),
                phase_radians=float(phase[local]), group_delay_samples=float(line['group_delay_samples']),
                independent_central_derivative_samples=float(central_group),
                finite_pulse_tail_samples=n, known_input_origin_preserved=True))
    audit = dict(status='PASS_INDEPENDENT_LATENCY_WAV_AND_SOURCE_AUDIT',
        source_results_sha256=RESULTS_SHA, source_review_sha256=sha(OUT / 'SOURCE-REVIEW.json'),
        audit_source_sha256=sha(__file__), chronology='Post-hoc: official completed-results counts were read before this separately saved independent WAV audit. No blind or predeclared validation claim.',
        roles=groups, reported_host_latency_samples=host, independently_verified_pair_conditions=216,
        independently_verified_actualH2_native_exact_files=actual_native_equal_files,
        all_recorded_onset_prefix_peak_values_equal_independent_WAV_calculations=True,
        candidate_direct_timing_impact=candidate_impacts,
        all54_candidate_significant_and_exact_offsets_unchanged=all(r['significant_onset_offset_unchanged'] and r['exact_onset_offset_unchanged'] for r in candidate_impacts),
        all54_candidate_peak_offsets_unchanged=all(r['peak_offset_delta_samples'] == 0 for r in candidate_impacts),
        frequency_examples=frequency_examples, central_derivative_group_delay_units_samples_checked=True,
        raw_original_positions_never_shifted_or_corrected=True, no_new_render_or_DSP_import=True,
        actual_candidate_VST_and_MPC_physical_IO_not_measured=True,
        significant_onset_scope='Fixed6.25e-9FS probe/control onset in54conditions, not all possible input/parameter/host latency.',
        original_partial_analysis_still_incomplete_and_retained=True,
        sonically_failed_candidate_not_promoted=True,
        rows=audited)
    dump(OUT / 'AUDIT-RESULTS.json', audit)
    print('PASS:216independent probe/control onsets/prefixes/peaks;108actualH2/native files exact;27phase/group-delay examples verified.')


if __name__ == '__main__': main()
