#!/usr/bin/env python3
"""Independent retained-table/export audit; does not import or draw chart code."""
from pathlib import Path
import cmath
import csv
import hashlib
import json
import math

OUT = Path(__file__).resolve().parent
V17 = OUT.parent
CHART = V17 / 'spectrum-charts'
SOURCE = V17.parent / 'refinement-v14-2026-12-16/color-eq-lowlevel'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_csv(path):
    with Path(path).open(newline='') as stream:
        return list(csv.DictReader(stream))


def cell(row):
    return (int(row['rate']), row['history'], row['level'], float(row['color']),
        int(row['period']), int(row['channel']), float(row['frequency_hz']))


def setting(row):
    return int(row['rate']), row['history'], row['level'], float(row['color'])


def run():
    receipt_path = CHART / 'CHARTS-COMPLETE.json'
    assert sha(receipt_path) == '2464f582d213013f745c0fb24a2e7ab2a4dff665bd11878811e89f5c5415e7d2'
    receipt = json.loads(receipt_path.read_text())
    assert sha(CHART / 'make_charts.py') == receipt['helper_sha256'] == 'f3836f1be0c6bf8fb0772d3bf02bd413ad703e5acf4c8814888166377b544b3d'
    trusted = json.loads((OUT / 'SOURCE-PINS.json').read_text())['source_files']
    for path, digest in receipt['source_files'].items():
        assert digest == trusted[path] == sha(path)
    analysis = json.loads((SOURCE / 'analysis/ANALYSIS.json').read_text())
    for name in ('absolute-response.csv', 'transfer.csv', 'stationarity.csv'):
        assert sha(SOURCE / 'analysis' / name) == analysis['files'][name]
    assert sha(SOURCE / 'RAW-RESULTS.json') == analysis['raw_results_sha256']
    for item in receipt['figures']:
        assert Path(item['path']).stat().st_size == item['bytes'] and sha(item['path']) == item['sha256']
    assert len(receipt['figures']) == 28 and sha(receipt['pdf']['path']) == receipt['pdf']['sha256']
    for name, digest in receipt['exports'].items():
        assert sha(CHART / name) == digest

    absolute = read_csv(SOURCE / 'analysis/absolute-response.csv')
    relative = read_csv(SOURCE / 'analysis/transfer.csv')
    stationarity = read_csv(SOURCE / 'analysis/stationarity.csv')
    assert len(absolute) == len(relative) == 55296 and len(stationarity) == 27648
    assert all(row['defined'] == 'True' for row in absolute + relative + stationarity)
    index = {(row['role'], cell(row)): row for row in absolute}
    assert len(index) == len(absolute)
    roles = ('h2-arm64', 'reference')
    expected = {(rate, history, level, color, period, channel, frequency)
        for rate in (44100, 48000, 96000) for history in ('immediate', 'silent-first')
        for level in ('full', 'half') for color in (0., .125, .25, .5, .75, 1.)
        for period in (0, 1) for channel in (0, 1)
        for frequency in json.loads((SOURCE / 'FREQUENCIES.json').read_text())['frequencies_hz']}
    assert len(expected) == 27648
    assert set(index) == {(role, key) for role in roles for key in expected}
    stationary = {(row['role'], cell(row)): row for row in stationarity}
    assert len(stationary) == 27648

    exported = read_csv(CHART / 'spectral-errors-all-settings.csv')
    assert len(exported) == 27648 and {cell(row) for row in exported} == expected
    assert len({cell(row) for row in exported}) == len(exported)
    recomputed = {}
    complex_phase_max_disagreement = 0.
    marked = set()
    for row in exported:
        key = cell(row)
        own, reference = (index[(role, key)] for role in roles)
        magnitude = float(own['magnitude_db']) - float(reference['magnitude_db'])
        phase = math.remainder(float(own['phase_degrees']) - float(reference['phase_degrees']), 360.)
        if phase == -180.:
            phase = 180.
        own_complex = complex(float(own['real']), float(own['imag']))
        reference_complex = complex(float(reference['real']), float(reference['imag']))
        direct_phase = math.degrees(cmath.phase(own_complex / reference_complex))
        disagreement = abs(math.remainder(phase - direct_phase, 360.))
        complex_phase_max_disagreement = max(complex_phase_max_disagreement, disagreement)
        assert disagreement < 1e-12
        assert float(row['magnitude_error_db']) == magnitude
        assert float(row['phase_error_degrees']) == phase
        for prefix, source in (('reference', reference), ('fatstack', own)):
            assert float(row[prefix + '_magnitude_db']) == float(source['magnitude_db'])
            assert float(row[prefix + '_phase_degrees']) == float(source['phase_degrees'])
        comparison_key = key[:4] + (1,) + key[5:]
        flags = {}
        for prefix, role in (('reference', 'reference'), ('fatstack', 'h2-arm64')):
            flag = stationary[(role, comparison_key)]['within_declared_limit']
            assert row[prefix + '_period_stationarity_pass'] == flag
            flags[prefix] = flag == 'True'
        if not all(flags.values()):
            marked.add(key[:4] + key[5:])
        recomputed[key] = magnitude, phase

    raw = json.loads((SOURCE / 'RAW-RESULTS.json').read_text())
    raw_low = {setting(row): row for row in raw['rows'] if row['kind'] == 'low'}
    summaries = read_csv(CHART / 'settings-summary.csv')
    assert len(summaries) == 72 and {setting(row) for row in summaries} == set(raw_low)
    for row in summaries:
        key = setting(row)
        cells = [(position, values) for position, values in recomputed.items() if position[:4] == key]
        assert len(cells) == 384
        mag = max(abs(values[0]) for _, values in cells)
        phase = max(abs(values[1]) for _, values in cells)
        assert float(row['max_absolute_spectral_error_db']) == mag
        assert float(row['max_absolute_phase_error_degrees']) == phase
        assert float(row['magnitude_error_frequency_hz']) in {position[-1] for position, values in cells if abs(values[0]) == mag}
        assert float(row['phase_error_frequency_hz']) in {position[-1] for position, values in cells if abs(values[1]) == phase}
        original = raw_low[key]['metrics']['all']
        assert float(row['complete_stereo_peak_error_FS']) == original['max_FS']
        assert float(row['complete_stereo_RMS_error_FS']) == original['RMS_FS']
        assert row['whole_record_byte_exact'] == str(original['byte_exact'])
    mag_max = max(abs(values[0]) for values in recomputed.values())
    phase_max = max(abs(values[1]) for values in recomputed.values())
    assert mag_max == receipt['max_absolute_whole_plugin_magnitude_error_db'] == 0.25798239925455135
    assert phase_max == receipt['max_absolute_phase_error_degrees'] == 1.5161202522170711
    assert len(marked) == 208 and sum(key[4] == 0 for key in marked) == 104
    assert sum(row['within_declared_limit'] == 'False' for row in stationarity) == 400
    assert receipt['common_magnitude_error_axis_limits'][0] < -mag_max
    assert receipt['common_magnitude_error_axis_limits'][1] > mag_max
    assert min(float(row['magnitude_db']) for row in absolute) >= receipt['whole_plugin_magnitude_axis_limits'][0]
    assert max(float(row['magnitude_db']) for row in absolute) <= receipt['whole_plugin_magnitude_axis_limits'][1]
    result = dict(status='INDEPENDENT_INITIAL_CHART_SOURCE_AND_ALL_EXPORT_NUMERICS_PASS',
        audited_chart_receipt_sha256=sha(receipt_path), helper_sha256=receipt['helper_sha256'],
        audit_source_sha256=sha(__file__), source_pins_verified=True,
        all_paired_rows_recomputed=len(exported), all_settings_summaries_recomputed=len(summaries),
        exact_export_magnitude_and_wrapped_phase_field_matches=True,
        phase_crosschecked_from_complex_ratio_max_roundoff_degrees=complex_phase_max_disagreement,
        max_absolute_magnitude_error_db=mag_max, max_absolute_phase_error_degrees=phase_max,
        stationarity_original_failures=400, any_product_marked_cells_both_channels=208,
        any_product_marked_cells_display_channel0=104, all_source_defined_bins_retained=True,
        raw_complete_record_peak_RMS_and_exactness_all72_verified=True,
        all28_figure_hashes_export_hashes_and_PDF_hash_verified=True,
        numerical_or_label_blocker_found=False,
        source_label_review='Absolute Y/X pages, explicit Color/C0 overview, circular phase error, FATSTACK-reference polarity, both periods, channel0 plot/all channels export, all six Colors, common error scale; scope and failure labels are truthful.',
        visual_layout_scope='Root separately identified initial footer overlap and is preserving initial artifacts while producing layout-only follow-up; this receipt does not certify visual readability.',
        original_data_audio_DSP_chart_source_outputs_not_modified=True,
        no_chart_helper_import_execution_or_plot_generation=True,
        no_V17_interpretation_or_V18_or_Git_runtime_UI_device_actions=True)
    destination = OUT / 'INITIAL-CHART-AUDIT.json'
    with destination.open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print(json.dumps(result, indent=2))
    print(sha(destination), destination.name)


if __name__ == '__main__':
    run()
