#!/usr/bin/env python3
"""Secondary coherent-spectrum diagnostics; full raw scores remain primary.

No DSP/renderer/producer-runner imports, fitted gain, response fitting, alignment
or correction. Actual data and even synthetic numerical checks require Root GO.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys
import traceback
sys.dont_write_bytecode = True
import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROLES = ('h2-arm64', 'reference')
BOUNDARY = float.fromhex('0x1.4f8bp-17')


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def dump(path, value):
    def scalar(item):
        if isinstance(item, np.generic): return item.item()
        raise TypeError(type(item).__name__)
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False, default=scalar)
        stream.write('\n')


def authorization(go_path, complete):
    frozen = read(OUT / 'FROZEN-BEFORE.json'); go = read(go_path)
    assert go['frozen_before_sha256'] == sha(OUT / 'FROZEN-BEFORE.json')
    assert 'analysis' in go['stages']
    for path, digest in frozen['files'].items(): assert sha(path) == digest, path
    assert frozen['files'][str(Path(__file__).resolve())] == sha(__file__)
    records = read(OUT / 'RECORDS.json')['records']
    assert len(records) == 84 and len({r['key'] for r in records}) == 84
    assert sum(r['kind'] == 'low' for r in records) == 72
    if complete:
        assert go['raw_results_sha256'] == sha(OUT / 'RAW-RESULTS.json')
        files = go['analysis_output_WAV_sha256']
        assert set(files) == {r['outputs'][role] for r in records for role in ROLES}
        assert len(files) == 168
        for path, digest in files.items(): assert sha(path) == digest, path
    return records, go


def load(path, row):
    rate, values = wavfile.read(path)
    assert rate == row['rate'] and values.dtype == np.float32, path
    assert values.shape == (row['frames'], 2) and np.isfinite(values).all(), path
    return np.ascontiguousarray(values)


def word_equal(a, b):
    return bool(np.array_equal(np.asarray(a, np.float32).view(np.uint32),
                               np.asarray(b, np.float32).view(np.uint32)))


def diagnostic_difference(a, b):
    assert a.shape == b.shape and a.size
    delta = np.subtract(a, b, dtype=np.float64)
    return dict(peak_FS=float(np.abs(delta).max()), rms_FS=float(np.sqrt(np.mean(delta * delta))),
                equal_words=int(np.count_nonzero(a.view(np.uint32) == b.view(np.uint32))),
                words=int(a.size), word_exact=word_equal(a, b))


def db20(value):
    return 20 * math.log10(value) if value > 0 and math.isfinite(value) else None


def ratio(a, b):
    result = np.full(np.shape(a), complex(math.nan, math.nan), dtype=np.complex128)
    valid = np.isfinite(a) & np.isfinite(b) & (np.abs(b) > 0)
    result[valid] = a[valid] / b[valid]
    return result


def delta_response(a, b, gain_limit, phase_limit):
    relative = ratio(a, b); rows = []
    for value in relative:
        valid = bool(np.isfinite(value) and abs(value) > 0)
        gain = db20(abs(value)) if valid else None
        phase = float(np.degrees(np.angle(value))) if valid else None
        rows.append(dict(gain_delta_db=gain, circular_phase_delta_degrees=phase, defined=valid,
                         within_declared_limit=valid and abs(gain) <= gain_limit and abs(phase) <= phase_limit))
    return rows


def peak_width(frequencies, response):
    base = dict(peak_frequency_hz=None, peak_gain_db=None, half_peak_db=None,
                lower_crossing_low_hz=None, lower_crossing_high_hz=None,
                upper_crossing_low_hz=None, upper_crossing_high_hz=None,
                bandwidth_lower_octaves=None, bandwidth_upper_octaves=None,
                lower_censored=True, upper_censored=True, status='undefined_response')
    if not np.all(np.isfinite(response)) or np.any(np.abs(response) <= 0): return base
    gain = 20 * np.log10(np.abs(response)); index = int(np.argmax(gain)); peak = float(gain[index])
    base.update(peak_frequency_hz=float(frequencies[index]), peak_gain_db=peak, half_peak_db=peak / 2)
    if peak <= 0:
        base['status'] = 'no_positive_sampled_boost'; return base
    threshold = peak / 2
    left = next((k for k in range(index - 1, -1, -1) if gain[k] <= threshold), None)
    right = next((k for k in range(index + 1, len(gain)) if gain[k] <= threshold), None)
    if left is not None:
        base.update(lower_crossing_low_hz=float(frequencies[left]), lower_crossing_high_hz=float(frequencies[left + 1]), lower_censored=False)
    if right is not None:
        base.update(upper_crossing_low_hz=float(frequencies[right - 1]), upper_crossing_high_hz=float(frequencies[right]), upper_censored=False)
    if left is not None and right is not None:
        base['bandwidth_lower_octaves'] = math.log2(float(frequencies[right - 1] / frequencies[left + 1]))
        base['bandwidth_upper_octaves'] = math.log2(float(frequencies[right] / frequencies[left]))
        base['status'] = 'measured_grid_brackets_no_interpolation'
    else: base['status'] = 'censored_at_measured_grid_edge'
    return base


def chunk_activity(values, row):
    # Actual block128 calls have two at-most64-frame chunks. Prefix is a
    # multiple of256. At the active end the final observation may be partial.
    begin, end = row['active_begin'], row['tail_begin']
    assert row['block'] == 128 and begin % 64 == 0
    quiet = []; minimum = math.inf; maximum_quiet = running = 0; count = 0
    for start in range(begin, end, 64):
        stop = min(start + 64, end); peak = float(np.max(np.abs(values[start:stop])))
        minimum = min(minimum, peak); count += 1
        if peak <= BOUNDARY:
            quiet.append([start, stop, peak]); running += stop - start; maximum_quiet = max(maximum_quiet, running)
        else: running = 0
    return dict(chunk_count=count, minimum_chunk_peak_FS=minimum, quiet_chunk_count=len(quiet),
                longest_quiet_frames=maximum_quiet, all_chunks_strictly_above_boundary=not quiet,
                every_quiet_chunk=quiet, observation_only_not_private_stage_state=True)


def spectral_power(transform, bins):
    count = (len(transform) - 1) * 2
    powers = np.abs(transform / count) ** 2
    powers[1:-1] *= 2
    mask = np.ones(len(powers), bool); mask[bins] = False
    driven = float(np.sum(powers[bins])); other = float(np.sum(powers[mask]))
    return dict(driven_power_FS2=driven, all_other_bins_including_DC_Nyquist_power_FS2=other,
                other_to_driven_db=10 * math.log10(other / driven) if other > 0 and driven > 0 else None,
                other_exact_zero=other == 0, ratio_defined=driven > 0)


def metadata(row, role):
    return dict(key=row['key'], role=role, rate=row['rate'], history=row['history'],
                color=row['color'], level=row['level'], kind=row['kind'])


def save_csv(folder, name, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    assert fields and rows
    with (folder / name).open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    return sha(folder / name)


def synthetic(go_path):
    authorization(go_path, False)
    # Handdeclared coherent response, scale/phase, censoring and bit controls.
    n = 1024; k = 17; index = np.arange(n, dtype=np.float64)
    x = np.cos(2 * np.pi * k * index / n)
    h = np.fft.rfft(.5 * x)[k] / np.fft.rfft(x)[k]
    assert abs(h - .5) < 1e-14
    check = delta_response(np.array([1j]), np.array([1 + 0j]), .1, .1)[0]
    assert check['circular_phase_delta_degrees'] == 90 and not check['within_declared_limit']
    frequency = np.array([25., 50., 100., 200., 400.])
    response = 10 ** (np.array([0., 2., 4., 2., 0.]) / 20)
    width = peak_width(frequency, response)
    assert width['peak_frequency_hz'] == 100 and not width['lower_censored'] and not width['upper_censored']
    assert peak_width(frequency, np.ones(5))['status'] == 'no_positive_sampled_boost'
    assert not word_equal(np.array([0.], np.float32), np.array([-0.], np.float32))
    dump(OUT / 'analysis-synthetic.json', dict(status='PASS_OWN_ANALYSIS_CONTROLS', coherent_gain=True,
        circular_phase_guard=True, sampled_width_and_censoring=True, signed_zero_word_control=True,
        no_actual_WAV_read=True, source_freeze_sha256=sha(OUT / 'FROZEN-BEFORE.json')))


def analyze(go_path):
    records, go = authorization(go_path, True)
    folder = OUT / 'analysis'; folder.mkdir(exist_ok=False)
    tables = {name: [] for name in ['guards.csv', 'absolute-response.csv', 'transfer.csv', 'peak-width.csv',
        'stationarity.csv', 'common-level.csv', 'period-waveform.csv', 'linearity-waveform.csv',
        'high-thd.csv', 'low-unexcited.csv']}
    inputs = {}; responses = {}; output_paths = {}; progress = []
    def source(row):
        if row['input'] not in inputs: inputs[row['input']] = load(row['input'], row)
        return inputs[row['input']]
    def guard(meta, name, passed, **values):
        tables['guards.csv'].append(dict(meta, guard=name, passes=bool(passed), **values))
    try:
        frequencies = read(OUT / 'FREQUENCIES.json'); bins = np.asarray(frequencies['bins'], dtype=int)
        hz = np.asarray(frequencies['frequencies_hz'], np.float64)
        assert len(bins) == len(set(bins)) == 96 and np.all(np.diff(bins) > 0)
        assert np.array_equal(hz, bins / 2) and np.all(hz >= 20) and np.all(hz <= 20000)
        for rate in [44100, 48000, 96000]:
            n = 2 * rate; fundamental = set(map(int, bins))
            assert max(fundamental) < n // 2
            aliases = {min((order * int(k)) % n, n - (order * int(k)) % n) for k in bins for order in (2, 3, 4, 5)}
            assert not aliases.intersection(fundamental), 'Harmonic aliases overlap driven bins'
        for row in records:
            x = source(row); count = row['period_frames']; assert count == 2 * row['rate']
            for role in ROLES:
                y = load(row['outputs'][role], row); meta = metadata(row, role)
                output_paths[(role, row['rate'], row['history'], row['level'], row['color'])] = row
                guard(meta, 'dual_mono_input_complete_words', word_equal(x[:, 0], x[:, 1]))
                guard(meta, 'dual_mono_output_complete_words', word_equal(y[:, 0], y[:, 1]))
                if row['kind'] == 'low':
                    guard(meta, 'low_input_complete_peak_le_1over32', np.max(np.abs(x)) <= 1 / 32,
                          peak_FS=float(np.max(np.abs(x))), limit_FS=1 / 32)
                    for scope, begin, end in [('complete', 0, row['frames']), ('active', row['active_begin'], row['tail_begin']),
                        ('settled', row['windows']['settled']['begin'], row['windows']['settled']['end'])]:
                        peak = float(np.max(np.abs(y[begin:end])))
                        guard(meta, 'low_output_' + scope + '_peak_lt_0p2', peak < .2, peak_FS=peak, limit_FS=.2)
                    for label, values in [('input', x), ('output', y)]:
                        trace = chunk_activity(values, row)
                        guard(meta, 'low_active_' + label + '_64chunk_activity', trace['all_chunks_strictly_above_boundary'],
                              minimum_peak_FS=trace['minimum_chunk_peak_FS'], quiet_chunks=trace['quiet_chunk_count'],
                              longest_quiet_frames=trace['longest_quiet_frames'], quiet_ranges_json=json.dumps(trace['every_quiet_chunk']))
                for window, spec in row['windows'].items():
                    begin, end = spec['begin'], spec['end']; assert end - begin == 2 * count
                    starts = spec.get('period_starts', [begin, begin + count]); assert starts == [begin, begin + count]
                    periods = []
                    for period, start in enumerate(starts):
                        inp = x[start:start + count]; out = y[start:start + count]
                        fx = np.fft.rfft(inp.astype(np.float64), axis=0)
                        fy = np.fft.rfft(out.astype(np.float64), axis=0)
                        for channel in (0, 1):
                            common = dict(meta, window=window, period=period, channel=channel)
                            if row['kind'] == 'low':
                                response = ratio(fy[bins, channel], fx[bins, channel])
                                key = (role, row['rate'], row['history'], row['level'], row['color'], period, channel)
                                responses[key] = (response, hashlib.sha256(inp[:, channel].tobytes()).hexdigest())
                                for j, f in enumerate(hz):
                                    value = response[j]; valid = bool(np.isfinite(value) and abs(value) > 0)
                                    tables['absolute-response.csv'].append(dict(common, frequency_hz=float(f),
                                        real=float(value.real) if valid else None, imag=float(value.imag) if valid else None,
                                        magnitude_db=db20(abs(value)) if valid else None,
                                        phase_degrees=float(np.degrees(np.angle(value))) if valid else None, defined=valid))
                                power = dict(common)
                                power.update({'input_' + k: v for k, v in spectral_power(fx[:, channel], bins).items()})
                                power.update({'output_' + k: v for k, v in spectral_power(fy[:, channel], bins).items()})
                                power['interpretation'] = 'General non-driven-bin residual; includes quantization/state/leakage/nonlinearity, not unique distortion.'
                                tables['low-unexcited.csv'].append(power)
                            else:
                                tone = int(frequencies['high_tone_bin']); orders = list(frequencies['high_tone_harmonic_orders'])
                                assert orders == list(range(2, 21)) and max(orders) * tone < len(fx)
                                result = dict(common, tone_hz=1000., harmonic_orders='2..20',
                                    interpretation='Single-tone interaction; does not isolate limiter knee or distinguish EQ-driven compression from direct shaping.')
                                for name, spectrum in [('input', fx[:, channel]), ('output', fy[:, channel])]:
                                    fundamental = abs(spectrum[tone]); harmonic = float(np.sqrt(np.sum(np.abs(spectrum[np.array(orders) * tone]) ** 2)))
                                    thd = harmonic / fundamental if fundamental > 0 else None
                                    result[name + '_fundamental_peak_FS'] = float(2 * fundamental / count)
                                    result[name + '_THD_ratio'] = thd
                                    result[name + '_THD_db'] = db20(thd) if thd is not None else None
                                tables['high-thd.csv'].append(result)
                        periods.append(out)
                    for channel in (0, 1):
                        tables['period-waveform.csv'].append(dict(meta, window=window, channel=channel,
                            diagnostic_only_not_bitwise_acceptance=True, **diagnostic_difference(periods[1][:, channel], periods[0][:, channel])))
                progress.append(dict(key=row['key'], role=role))
        # Relative Color/C0 is explicitly secondary, matched by every condition.
        for key, (response, input_sha) in responses.items():
            role, rate, history, level, color, period, channel = key
            base_key = (role, rate, history, level, 0., period, channel)
            base, base_input_sha = responses[base_key]
            common = dict(role=role, rate=rate, history=history, level=level, color=color, period=period, channel=channel)
            guard(common, 'matched_C0_input_period_words', input_sha == base_input_sha)
            relative = ratio(response, base)
            for j, f in enumerate(hz):
                value = relative[j]; valid = bool(np.isfinite(value) and abs(value) > 0)
                tables['transfer.csv'].append(dict(common, frequency_hz=float(f), real=float(value.real) if valid else None,
                    imag=float(value.imag) if valid else None, magnitude_db=db20(abs(value)) if valid else None,
                    phase_degrees=float(np.degrees(np.angle(value))) if valid else None, defined=valid))
            widths = peak_width(hz, relative)
            if color == 0: widths['status'] = 'C0_relative_flat_by_definition_not_plugin_unity'
            tables['peak-width.csv'].append(dict(common, **widths))
            if period == 1:
                comparison = delta_response(response, responses[(*key[:5], 0, channel)][0], .01, .1)
                for j, f in enumerate(hz): tables['stationarity.csv'].append(dict(common, frequency_hz=float(f),
                    gain_limit_db=.01, phase_limit_degrees=.1, **comparison[j]))
            if level == 'full':
                half = responses[(role, rate, history, 'half', color, period, channel)][0]
                comparison = delta_response(response, half, .05, .5)
                for j, f in enumerate(hz): tables['common-level.csv'].append(dict(common, frequency_hz=float(f),
                    gain_limit_db=.05, phase_limit_degrees=.5, **comparison[j]))
        for row in records:
            if row['kind'] != 'low' or row['level'] != 'full': continue
            partner = next(r for r in records if r['kind'] == 'low' and r['level'] == 'half' and
                (r['rate'], r['history'], r['color']) == (row['rate'], row['history'], row['color']))
            x, half_x = source(row), source(partner)
            input_exact = word_equal(x, np.asarray(half_x * np.float32(2), np.float32))
            for role in ROLES:
                y = load(row['outputs'][role], row); hy = load(partner['outputs'][role], partner)
                guard(metadata(row, role), 'whole_input_exact_full_vs_2half', input_exact)
                scopes = [('complete', 0, row['frames'])] + [('settled_period_' + str(i), s, s + row['period_frames'])
                    for i, s in enumerate(row['windows']['settled']['period_starts'])]
                for label, begin, end in scopes:
                    for channel in (0, 1):
                        tables['linearity-waveform.csv'].append(dict(metadata(row, role), window=label, channel=channel,
                            diagnostic_only_not_bitwise_acceptance=True,
                            **diagnostic_difference(y[begin:end, channel], np.asarray(hy[begin:end, channel] * np.float32(2), np.float32))))
        files = {name: save_csv(folder, name, rows) for name, rows in tables.items()}
        authorization(go_path, True)
        dump(folder / 'ANALYSIS.json', dict(status='COMPLETE_SECONDARY_DIAGNOSTICS_ALL_OBSERVATIONS_RETAINED',
            source_freeze_sha256=sha(OUT / 'FROZEN-BEFORE.json'), raw_results_sha256=sha(OUT / 'RAW-RESULTS.json'),
            completion_GO_sha256=sha(go_path), files=files, table_rows={k: len(v) for k, v in tables.items()},
            actual_records=168, low_roles=list(ROLES), frequency_bins=list(map(int, bins)),
            failed_observational_guards=[r for r in tables['guards.csv'] if not r['passes']],
            failed_stationarity_bin_tests=[r for r in tables['stationarity.csv'] if not r['within_declared_limit']],
            failed_common_level_bin_tests=[r for r in tables['common-level.csv'] if not r['within_declared_limit']],
            roles_separate_no_cross_product_or_history_averaging=True,
            per_period_and_channel_tables_precede_any_display_selection=True,
            C0_ratios_secondary_not_whole_plugin_unity=True, widths_are_measured_grid_brackets_not_fits=True,
            no_primary_waveform_normalization_alignment_trimming_fitted_gain_or_correction=True,
            high_THD_interaction_not_unique_limiter_mechanism=True, sonic_identity_established=False))
    except Exception as error:
        dump(folder / 'FAILURE.json', dict(error=repr(error), traceback=traceback.format_exc(),
            completed_record_roles=progress, no_retune_variant_omission_or_gate_change=True))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--go', required=True)
    parser.add_argument('--synthetic', action='store_true'); args = parser.parse_args()
    synthetic(args.go) if args.synthetic else analyze(args.go)
