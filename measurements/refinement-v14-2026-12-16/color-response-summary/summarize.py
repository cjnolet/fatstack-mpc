#!/usr/bin/env python3
"""Post-hoc descriptive localization; original tests and audio remain unchanged."""
from pathlib import Path
import cmath
import csv
import hashlib
import json
import math

OUT = Path(__file__).resolve().parent
STUDY = OUT.parent / 'color-eq-lowlevel'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def accumulate(table, key, value, frequency):
    result = table.setdefault(key, dict(observations=0, max_abs_gain_db=0., max_abs_phase_degrees=0.))
    result['observations'] += 1
    gain = abs(20 * math.log10(abs(value)))
    phase = abs(math.degrees(cmath.phase(value)))
    if gain > result['max_abs_gain_db']:
        result.update(max_abs_gain_db=gain, gain_frequency_hz=frequency)
    if phase > result['max_abs_phase_degrees']:
        result.update(max_abs_phase_degrees=phase, phase_frequency_hz=frequency)


def main():
    analysis_path = STUDY / 'analysis/ANALYSIS.json'
    analysis = json.loads(analysis_path.read_text())
    source = STUDY / 'analysis/transfer.csv'
    assert sha(analysis_path) == '1a3b751a6f64d1fdf0019c27308e9d1e4de09e9de3ea723ff6e0091c1daa6e85'
    assert sha(source) == analysis['files']['transfer.csv']
    values = {}
    with source.open(newline='') as stream:
        for row in csv.DictReader(stream):
            key = (row['role'], int(row['rate']), row['history'], row['level'], float(row['color']),
                   int(row['period']), int(row['channel']), float(row['frequency_hz']))
            assert key not in values
            values[key] = complex(float(row['real']), float(row['imag']))
    periods, products = {}, {}
    for key, value in values.items():
        role, rate, history, level, color, period, channel, frequency = key
        if period == 1:
            earlier = values[(role, rate, history, level, color, 0, channel, frequency)]
            accumulate(periods, (role, rate, history, level, color), value / earlier, frequency)
        if role == 'h2-arm64':
            reference = values[('reference', rate, history, level, color, period, channel, frequency)]
            accumulate(products, (rate, history, level, color), value / reference, frequency)
    result = dict(
        status='POSTHOC_DESCRIPTIVE_SUMMARY_NO_NEW_ACCEPTANCE_RULE',
        chronology='After the frozen analysis reported 400 absolute-period stationarity failures, '
                   'Root first calculated these grouped diagnostics in an inline tool call. This saved '
                   'source transcribes that calculation for reproducibility; it was not frozen before '
                   'the first calculation or before reference output. No input, model or threshold was changed.',
        source_sha256=sha(__file__), analysis_sha256=sha(analysis_path), transfer_csv_sha256=sha(source),
        complete_transfer_observations=len(values),
        relative_Color_period_variation=[dict(role=k[0], rate=k[1], history=k[2], level=k[3], color=k[4], **v)
                                        for k, v in sorted(periods.items())],
        H2_versus_reference_relative_Color_error=[dict(rate=k[0], history=k[1], level=k[2], color=k[3], **v)
                                                  for k, v in sorted(products.items())],
        all_original_absolute_stationarity_failures_retained=400,
        no_new_threshold_fitting_alignment_normalization_or_audio_correction=True,
        limits='Describes the already secondary Color/C0 response, not an original private node. '
               'C0 is a self-ratio. Maxima retain every frequency/channel/period in each declared group. '
               'This does not establish a physical cause, coefficient identity, or whole-plugin equivalence.')
    with (OUT / 'RESULTS.json').open('x') as stream:
        stream.write(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps(dict(period_groups=len(periods), product_groups=len(products),
                         observations=len(values), results_sha256=sha(OUT / 'RESULTS.json'))))


if __name__ == '__main__':
    main()
