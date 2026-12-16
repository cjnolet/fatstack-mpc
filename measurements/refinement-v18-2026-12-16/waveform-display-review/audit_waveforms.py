#!/usr/bin/env python3
"""Audit only four accepted-H0 waveform chart cases; no renderer/helper import."""
from pathlib import Path
import csv
import hashlib
import json
import math
import re
import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
CHART = OUT.parent / 'waveform-charts'
sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
read = lambda path: json.loads(Path(path).read_text())


def load(path, expected, rate, frames):
    assert sha(path) == expected
    actual_rate, value = wavfile.read(path)
    assert actual_rate == rate and value.dtype == np.float32
    assert value.shape == (frames, 2) and np.isfinite(value).all()
    return np.ascontiguousarray(value)


def exact_metric(a, b):
    difference = a.astype(np.float64) - b.astype(np.float64)
    absolute = np.abs(difference)
    aa, bb = a.view(np.uint32), b.view(np.uint32)
    ordered_a = np.where(aa & 0x80000000, ~aa, aa ^ 0x80000000).astype(np.int64)
    ordered_b = np.where(bb & 0x80000000, ~bb, bb ^ 0x80000000).astype(np.int64)
    return dict(peak_FS=float(absolute.max()), rms_FS=float(np.sqrt(np.mean(difference * difference))),
        reference_rms_FS=float(np.sqrt(np.mean(b.astype(np.float64) ** 2))),
        equal_words=int(np.count_nonzero(aa == bb)), words=int(a.size),
        count_above_1e_minus6=int(np.count_nonzero(absolute > 1e-6)),
        maximum_ordered_Float_distance=int(np.max(np.abs(ordered_a - ordered_b))),
        peak_at_frame_channel=list(map(int, np.unravel_index(np.argmax(absolute), absolute.shape))))


def check_metric(actual, expected):
    for name, value in actual.items():
        if name in ('rms_FS', 'reference_rms_FS'):
            assert abs(value - expected[name]) <= 1e-15, (name, value, expected[name])
        else:
            assert value == expected[name], (name, value, expected[name])


def run():
    path = CHART / 'CHARTS-COMPLETE.json'
    assert sha(path) == '1530c5e7427bb849888f86cd7b98b2bc2a545592393ee7004619c30fa93a9723'
    receipt = read(path)
    assert sha(CHART / 'make_waveform_charts.py') == receipt['helper_sha256'] == '6902791b73d272891fbb221a54a4e17ffaf6fa24e86bcb8a8230050bd5358bf6'
    assert sha(receipt['selection_file']) == receipt['selection_sha256'] == '4472d86815258594c28f86090c427bbecd4fcddfbac9575fb82616061486883f'
    selection = read(receipt['selection_file'])
    accepted = selection['accepted_H0']
    assert sha(accepted['proof_file']) == accepted['proof_sha256']
    proof = read(accepted['proof_file'])
    assert proof['all930_byte_exact_by_reused_prior_proof'] is True
    assert proof['accepted_native_sha256'] == accepted['native_sha256']
    original = {r['key']: r for r in proof['records']}
    assert len(original) == 930 and len(receipt['cases']) == 4
    results = []
    for case in receipt['cases']:
        key, rate, frames = case['key'], case['rate'], case['frames']
        item = selection['details'][key]
        row = item['record']
        assert original[key] == item['proof_record']
        assert case['initial'] == row['initial'] and case['events'] == row['events']
        assert case['H0_file'] == row['golden'] and case['reference_file'] == row['reference']
        assert case['input_file'] == row['input'] and (rate, frames) == (row['rate'], row['frames'])
        a = load(case['H0_file'], item['H0_expected_sha256'], rate, frames)
        b = load(case['reference_file'], item['reference_expected_sha256'], rate, frames)
        load(case['input_file'], item['input_expected_sha256'], rate, frames)
        assert sha(case['H0_file']) == case['H0_sha256']
        assert sha(case['reference_file']) == case['reference_sha256']
        assert sha(case['input_file']) == case['input_sha256']
        assert hashlib.sha256(a.astype('<f4', copy=False).tobytes()).hexdigest() == original[key]['golden_raw_sha256']
        metrics = exact_metric(a, b)
        check_metric(metrics, item['full_raw_metrics']['all'])
        check_metric(metrics, original[key]['before_reference']['all'])
        for channel in (0, 1):
            check_metric(exact_metric(a[:, channel], b[:, channel]), item['full_raw_metrics']['per_channel'][channel])
        residual = a.astype(np.float64) - b.astype(np.float64)
        peak, rms = metrics['peak_FS'], metrics['rms_FS']
        assert peak == case['complete_stereo_peak_error_FS'] and rms == case['complete_stereo_RMS_error_FS']
        # Independent summation check; no fitted gain or audio processing.
        fsum_rms = math.sqrt(math.fsum((residual * residual).ravel()) / residual.size)
        assert abs(fsum_rms - rms) <= 1e-15
        frame, channel = metrics['peak_at_frame_channel']
        assert [frame, channel] == [case['global_peak_frame'], case['global_peak_channel']]
        assert frame == item['full_peak_witness']['absolute_frame']
        assert channel == item['full_peak_witness']['channel_index_zero_based']
        assert float(a[frame, channel]) == case['global_peak_fatstack_sample']
        assert float(b[frame, channel]) == case['global_peak_reference_sample']
        assert float(residual[frame, channel]) == case['global_peak_signed_error']
        for name, value in [('peak_error_dBFS', peak), ('RMS_error_dBFS', rms),
            ('error_to_reference_RMS_dB', rms / metrics['reference_rms_FS'])]:
            assert abs(20 * math.log10(value) - case[name]) <= 1e-12

        width = min(frames, max(1, round(.05 * rate)))
        per_frame_energy = (residual[:, 0] ** 2 + residual[:, 1] ** 2) / 2
        cumulative = np.concatenate(([0.], np.cumsum(per_frame_energy, dtype=np.float64)))
        sums = cumulative[width:] - cumulative[:-width]
        begin = int(np.argmax(sums))
        end = begin + width
        assert [begin, end] == [case['worst_50ms_begin_frame'], case['worst_50ms_end_frame_exclusive']]
        assert float(np.sqrt(np.mean(residual[begin:end] ** 2))) == case['worst_50ms_stereo_RMS_error_FS']
        zoom_width = min(256, frames)
        zoom_begin = max(0, min(frames - zoom_width, frame - zoom_width // 2))
        assert [zoom_begin, zoom_begin + zoom_width] == [case['peak_zoom_begin_frame'], case['peak_zoom_end_frame_exclusive']]

        assert sha(case['overview_export']) == case['overview_export_sha256']
        Path(case['overview_export']).resolve().relative_to(CHART.resolve())
        with Path(case['overview_export']).open(newline='') as stream:
            bins = list(csv.DictReader(stream))
        assert len(bins) == case['overview_bins'] == 1024
        cursor = 0
        extrema = {(name, ch): [math.inf, -math.inf] for name in ('reference', 'fatstack', 'difference') for ch in (0, 1)}
        for index, entry in enumerate(bins):
            lo, hi = int(entry['begin_frame']), int(entry['end_frame_exclusive'])
            assert lo == cursor == index * frames // 1024 and hi == (index + 1) * frames // 1024
            assert hi > lo
            assert float(entry['center_time_seconds']) == (lo + hi - 1) / (2 * rate)
            for name, source in (('reference', b), ('fatstack', a), ('difference', residual)):
                for ch, label in enumerate(('left', 'right')):
                    lower, upper = float(source[lo:hi, ch].min()), float(source[lo:hi, ch].max())
                    assert lower == float(entry[f'{name}_{label}_min'])
                    assert upper == float(entry[f'{name}_{label}_max'])
                    extrema[(name, ch)][0] = min(extrema[(name, ch)][0], lower)
                    extrema[(name, ch)][1] = max(extrema[(name, ch)][1], upper)
            cursor = hi
        assert cursor == case['bin_frames_total'] == frames
        for name, source in (('reference', b), ('fatstack', a), ('difference', residual)):
            for ch in (0, 1):
                assert extrema[(name, ch)] == [float(source[:, ch].min()), float(source[:, ch].max())]
        output_limit = max(.001, 1.05 * max(float(np.max(np.abs(a))), float(np.max(np.abs(b)))))
        error_limit = max(1e-12, 1.05 * peak)
        assert case['full_output_axis_limits'] == [-output_limit, output_limit]
        assert case['full_residual_axis_limits'] == [-error_limit, error_limit]
        assert case['residual_axis_visual_magnification'] == output_limit / error_limit
        results.append(dict(key=key, slug=case['slug'], metrics=metrics,
            all1024_stereo_product_and_residual_bounds_exact=True, all_original_frames_covered=True,
            global_extrema_and_signed_peak_witness_exact=True, PCM_payload_matches_accepted209_proof=True,
            worst50ms_declared_Float64_cumulative_first_argmax_exact=True,
            peak256sample_zoom_original_interval_exact=True, stated_axes_and_magnification_exact=True,
            RMS_independent_fsum_difference_FS=abs(fsum_rms - rms)))
    worst_peak = max(original.values(), key=lambda r: r['before_reference']['all']['peak_FS'])['key']
    worst_rms = max(original.values(), key=lambda r: r['before_reference']['all']['rms_FS'])['key']
    assert worst_peak == worst_rms == 'main-r44100-delayed/automation_jumps/probe.wav'
    static = [r for r in original.values() if '/grid_' in r['key']]
    assert max(static, key=lambda r: r['before_reference']['all']['rms_FS'])['key'] == 'main-r96000-immediate/grid_F4_C1_G4/probe.wav'
    assert len(receipt['artifacts']) == 8
    for artifact in receipt['artifacts']:
        Path(artifact['path']).resolve().relative_to(CHART.resolve())
        assert Path(artifact['path']).stat().st_size == artifact['bytes'] and sha(artifact['path']) == artifact['sha256']
    assert sha(receipt['PDF_file']) == receipt['PDF_sha256']
    assert len(re.findall(rb'/Type\s*/Page\b', Path(receipt['PDF_file']).read_bytes())) == 4
    result = dict(status='INDEPENDENT_FOUR_CASE_ACCEPTED_WAVEFORM_AUDIT_PASS',
        chart_receipt_sha256=sha(path), chart_helper_sha256=receipt['helper_sha256'],
        selection_sha256=receipt['selection_sha256'], accepted_proof_sha256=accepted['proof_sha256'],
        audit_source_sha256=sha(__file__), cases=results, numerical_or_label_blocker_found=False,
        source_review='Full stereo min/max overview, Float64 FATSTACK-reference before binning, original timeline, common product axes and explicit residual magnification, both exact-sample zooms with path simplification disabled; honest stress/ordinary distinction and no listening/audibility claim.',
        visual_layout_owner='Root; this review verifies source/numerics/PCM/artifact hashes rather than pixels.',
        no_chart_helper_import_or_execution_new_render_model_candidate_audio_or_sealed_data_access=True,
        no_chart_source_output_V17_model_build_Git_production_or_device_change=True)
    destination = OUT / 'NUMERICAL-AUDIT.json'
    with destination.open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print(json.dumps(dict(cases=len(results), status=result['status'], receipt_sha256=sha(destination))))


if __name__ == '__main__':
    run()
