#!/usr/bin/env python3
"""Plot hash-bound analysis tables only; never open audio or a DSP library."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys
import traceback

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
ANALYSIS = OUT / 'analysis'
RATES = (44100, 48000, 96000)
HISTORIES = ('immediate', 'silent-first')
LEVELS = ('full', 'half')
COLORS = (.125, .25, .5, .75, 1.)
ROLES = ('reference', 'h2-arm64')
SELECTED_PERIOD = 1
SELECTED_CHANNEL = 0


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def dump(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def verify_inputs(go_path):
    freeze_path = OUT / 'FROZEN-BEFORE.json'
    frozen = read(freeze_path)
    own = str(Path(__file__).resolve())
    assert frozen['files'][own] == sha(own), 'Plot source changed after freeze'
    go = read(go_path)
    assert go['frozen_before_sha256'] == sha(freeze_path)
    assert 'plot' in go['stages'], 'Root plot authorization is absent'
    summary_path = ANALYSIS / 'ANALYSIS.json'
    assert go['analysis_results_sha256'] == sha(summary_path)
    summary = read(summary_path)
    assert summary['source_freeze_sha256'] == sha(freeze_path)
    assert isinstance(summary['files'], dict) and 'transfer.csv' in summary['files']
    for relative, digest in summary['files'].items():
        name = Path(relative)
        assert not name.is_absolute() and '..' not in name.parts
        assert name.suffix.lower() == '.csv', 'Only CSV table inputs are allowed'
        path = ANALYSIS / name
        assert path.is_file() and not path.is_symlink()
        assert sha(path) == digest, relative
    return summary


def numeric(value):
    # Undefined transfer observations remain visible as gaps, rather than
    # disappearing from the table or being replaced with a fitted response.
    return math.nan if value in ('', 'None', 'null', 'nan', 'NaN') else float(value)


def read_transfer():
    with (ANALYSIS / 'transfer.csv').open(newline='') as stream:
        reader = csv.DictReader(stream)
        required = {'role', 'history', 'rate', 'color', 'level', 'period',
                    'channel', 'frequency_hz', 'magnitude_db', 'phase_degrees',
                    'real', 'imag'}
        assert required <= set(reader.fieldnames or ())
        phase_column = ('unwrapped_phase_degrees' if
                        'unwrapped_phase_degrees' in reader.fieldnames else
                        'phase_degrees')
        rows = []
        for row in reader:
            assert row['role'] in ROLES and row['history'] in HISTORIES
            assert row['level'] in LEVELS
            item = dict(role=row['role'], history=row['history'],
                rate=int(row['rate']), color=float(row['color']),
                level=row['level'], period=int(row['period']),
                channel=int(row['channel']), frequency_hz=float(row['frequency_hz']),
                magnitude_db=numeric(row['magnitude_db']),
                phase_degrees=numeric(row[phase_column]))
            assert item['rate'] in RATES and item['color'] in (0., *COLORS)
            assert item['period'] in (0, 1) and item['channel'] in (0, 1)
            assert math.isfinite(item['frequency_hz']) and item['frequency_hz'] > 0
            rows.append(item)
    assert rows, 'Transfer table is empty'
    return rows, phase_column


def plot(go_path):
    summary = verify_inputs(go_path)
    rows, phase_column = read_transfer()
    selected = [row for row in rows if row['period'] == SELECTED_PERIOD and
                row['channel'] == SELECTED_CHANNEL and row['color'] > 0]
    groups = {}
    for row in selected:
        key = (row['history'], row['level'], row['rate'], row['color'], row['role'])
        groups.setdefault(key, []).append(row)
    expected = {(history, level, rate, color, role) for history in HISTORIES
                for level in LEVELS for rate in RATES for color in COLORS
                for role in ROLES}
    assert set(groups) == expected, 'Missing or unexpected displayed curve'
    for key, group in groups.items():
        group.sort(key=lambda row: row['frequency_hz'])
        assert len(group) == 96, ('Every declared tone bin must remain visible', key)
        assert len({row['frequency_hz'] for row in group}) == len(group), key
    frequency_grids = {tuple(row['frequency_hz'] for row in group) for group in groups.values()}
    assert len(frequency_grids) == 1, 'Displayed curves have different frequency grids'
    destination = OUT / 'plots'
    destination.mkdir(exist_ok=False)
    try:
        # This worker has a separate Matplotlib environment; producer NumPy,
        # SciPy, DSP arithmetic and analysis results are never changed here.
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from matplotlib.lines import Line2D
        matplotlib.rcParams.update({
            'font.family': 'DejaVu Sans', 'font.size': 9,
            'svg.hashsalt': 'fatstack-color-eq-verification-v14',
            'axes.spines.top': False, 'axes.spines.right': False,
            'savefig.facecolor': 'white', 'figure.facecolor': 'white'})
        palette = ('#0072B2', '#D55E00', '#009E73', '#CC79A7', '#E69F00')
        role_style = {'reference': ('-', 1.7), 'h2-arm64': ('--', 1.1)}
        caption = (
            'Secondary Color / matched Color-0 complex transfer; Fatness 0; '
            'quarter Gain (public bin 1051352957, approximately -12.0413 dB).\n'
            'Display selection: period 1, channel 0 only. Every period/channel '
            'and all failures remain in the CSV tables and ANALYSIS.json.\n'
            'Undefined values appear as gaps. These ratios do not establish '
            'whole-plugin unity, private implementation, or sample identity.')
        artifacts = []
        for history in HISTORIES:
            for level in LEVELS:
                fig, axes = plt.subplots(2, 3, figsize=(13.2, 7.8), sharex='col')
                for column, rate in enumerate(RATES):
                    for color, ink in zip(COLORS, palette):
                        for role in ROLES:
                            curve = groups[(history, level, rate, color, role)]
                            frequency = [row['frequency_hz'] for row in curve]
                            style, width = role_style[role]
                            axes[0, column].plot(frequency, [row['magnitude_db'] for row in curve],
                                color=ink, linestyle=style, linewidth=width)
                            axes[1, column].plot(frequency, [row['phase_degrees'] for row in curve],
                                color=ink, linestyle=style, linewidth=width)
                    for ax in axes[:, column]:
                        ax.set_xscale('log')
                        ax.grid(True, which='both', color='#d9dde2', linewidth=.45)
                        ax.axhline(0, color='#555555', linewidth=.6, zorder=0)
                    axes[0, column].set_title(f'{rate / 1000:g} kHz')
                    axes[1, column].set_xlabel('Frequency (Hz)')
                axes[0, 0].set_ylabel('Magnitude relative to Color 0 (dB)')
                phase_label = ('Unwrapped phase' if phase_column.startswith('unwrapped') else 'Wrapped phase')
                axes[1, 0].set_ylabel(f'{phase_label} relative to Color 0 (degrees)')
                handles = [Line2D([0], [0], color=ink, linewidth=2,
                                 label=f'Color {color * 100:g}%')
                           for color, ink in zip(COLORS, palette)]
                handles += [Line2D([0], [0], color='#333333', linestyle='-',
                                   label='Sausage Fattener reference'),
                            Line2D([0], [0], color='#333333', linestyle='--', label='FATSTACK H2')]
                fig.legend(handles=handles, loc='lower center', bbox_to_anchor=(.5, .132),
                           ncol=4, frameon=False)
                fig.suptitle(f'Measured Color response relative to Color 0 — {history}; {level} input', y=.975)
                fig.text(.5, .032, caption, ha='center', va='bottom', fontsize=8)
                fig.subplots_adjust(left=.07, right=.985, bottom=.235, top=.915,
                                    hspace=.24, wspace=.25)
                stem = destination / f'color-relative-{history}-{level}'
                svg, png = stem.with_suffix('.svg'), stem.with_suffix('.png')
                fig.savefig(svg, metadata={'Date': None, 'Creator': 'FATSTACK Color study',
                            'Description': caption})
                fig.savefig(png, dpi=180, metadata={'Software': 'FATSTACK Color study'})
                plt.close(fig)
                artifacts.extend([dict(path=str(path), sha256=sha(path),
                                       kind='scientific-SVG' if path.suffix == '.svg' else 'local-PNG-preview')
                                  for path in (svg, png)])
        verify_inputs(go_path)
        dump(destination / 'PLOTS.json', dict(
            source_freeze_sha256=sha(OUT / 'FROZEN-BEFORE.json'),
            analysis_results_sha256=sha(ANALYSIS / 'ANALYSIS.json'),
            completion_go_sha256=sha(go_path), plot_source_sha256=sha(__file__),
            input_CSV_sha256=summary['files'], output_artifacts=artifacts,
            role_scope=list(ROLES), selected_period=SELECTED_PERIOD,
            selected_channel=SELECTED_CHANNEL, all_analysis_observations_retained=True,
            total_transfer_rows=len(rows), displayed_rows=len(selected),
            displayed_undefined_magnitude_values=sum(not math.isfinite(r['magnitude_db']) for r in selected),
            displayed_undefined_phase_values=sum(not math.isfinite(r['phase_degrees']) for r in selected),
            phase_column=phase_column, matplotlib_version=matplotlib.__version__,
            python_version=sys.version, fixed_SVG_hashsalt=True, SVG_date_omitted=True,
            no_audio_DSP_or_producer_import=True, secondary_diagnostics_only=True))
    except Exception as error:
        dump(destination / 'FAILURE.json', dict(error=repr(error), traceback=traceback.format_exc(),
            source_or_analysis_not_modified=True, existing_plot_files_preserved=True))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--go', required=True)
    plot(parser.parse_args().go)
