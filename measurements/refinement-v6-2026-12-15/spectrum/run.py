#!/usr/bin/env python3
"""Actual frozen v025/v026 warm spectrum regression; no fitting or source edits."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys

sys.dont_write_bytecode = True
import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
DATA = ROOT/'measurements/model-v2-2026-12-14/spectrum'
PREVIOUS = ROOT/'measurements/refinement-v5-2026-12-15/spectrum'
RATES = (44100, 48000, 96000)
SOURCE = ROOT/'plugins/Fatstack/src/Fatstack.cpp'
PLUGIN = ROOT/'dist/0.2.6/FATSTACK.vst3'
HOST = ROOT/'build-mac/FatstackRender_artefacts/Release/FatstackRender'


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p, x): p.write_text(json.dumps(x, indent=2, allow_nan=False)+'\n')
def write_csv(p, rows):
    with p.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def changes(a, b):
    return {'improved': int(sum(b < a)), 'regressed': int(sum(b > a)),
            'equal': int(sum(b == a))}


def raw(reference, candidate):
    e = candidate.astype(float)-reference.astype(float)
    return {'max_abs_error': float(np.max(abs(e))), 'rms_error': float(np.sqrt(np.mean(e*e))),
            'samples_above_1e_minus6': int(np.count_nonzero(abs(e) > 1e-6)),
            'passes_1e_minus6': bool(np.max(abs(e)) <= 1e-6)}


def summary(rows):
    result = {'cases': len(rows)}
    for role in ('v025', 'v026'):
        result[role] = {'mean_case_rms': float(np.mean([x[role]['rms_error'] for x in rows])),
                        'maximum_sample_error': max(x[role]['max_abs_error'] for x in rows),
                        'passes_1e_minus6': sum(x[role]['passes_1e_minus6'] for x in rows)}
    for metric in ('max_abs_error', 'rms_error'):
        result[metric] = changes(np.array([x['v025'][metric] for x in rows]),
                                 np.array([x['v026'][metric] for x in rows]))
    result['max_output_change'] = max(x['output_change']['max_abs_error'] for x in rows)
    result['max_output_ulp_distance'] = max(x['output_max_ulp_distance'] for x in rows)
    return result


def compare_band_tables(old, new, fine=False):
    keys = ['setting', 'probe', 'low_hz', 'high_hz'] if fine else ['setting', 'probe', 'band']
    def key(row): return tuple(str(row[k]) for k in keys)
    before = {key(row): row for row in old}
    assert len(before) == len(old) == len(new)
    rows = []
    for row in new:
        prior = before[key(row)]
        assert float(prior['reference_power']) == float(row['reference_power'])
        out = {k: row[k] for k in ['sample_rate', *keys]}
        out['eligible'] = row['level_summary_eligible']
        for metric in ['absolute_level_error_db', 'relative_wave_mse_db', 'error_power']:
            a, b = float(prior[metric]), float(row[metric])
            out[metric+'_v025'] = a; out[metric+'_v026'] = b
            out[metric+'_regressed'] = b > a
        rows.append(out)
    return rows


def main():
    if (OUT/'run-freeze-before.json').exists(): raise FileExistsError('Frozen run already exists')
    assert sha(SOURCE) == 'c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167'
    binary_manifest = json.loads((ROOT/'dist/0.2.6/SHA256.json').read_text())
    assert sha(PLUGIN/'Contents/MacOS/FATSTACK') == binary_manifest['dist/0.2.6/FATSTACK.vst3/Contents/MacOS/FATSTACK']
    assert sha(ROOT/'dist/0.2.5/FATSTACK.vst3/Contents/MacOS/FATSTACK') == '732684206d48ebe813ffb4038ef2d2bca128460fbcb8c9f85c3cd86ac3ad8536'
    dependencies = [SOURCE, ROOT/'plugins/Fatstack/src/FastApproxMath.h', HOST,
                    PLUGIN/'Contents/MacOS/FATSTACK', ROOT/'dist/0.2.5/FATSTACK.vst3/Contents/MacOS/FATSTACK',
                    Path(__file__), ROOT/'tools/spectrum_validation.py', DATA/'plan-candidate.json', DATA/'plan-reference.json', ROOT/'dist/0.2.6/SHA256.json', ROOT/'dist/0.2.6/SOURCE-SHA256.json']
    for rate in RATES:
        for folder in [DATA/f'input-{rate}', DATA/f'reference-{rate}', PREVIOUS/f'v025-{rate}', PREVIOUS/f'analysis-v025-{rate}']:
            dependencies += [p for p in folder.rglob('*') if p.is_file()]
        dependencies += [DATA/f'checksums-reference-{rate}.json', PREVIOUS/f'checksums-v025-{rate}.json']
    freeze = {'scope': 'Frozen actual VST3 warm regression, existing probes/reference/v025; no fitting, alignment, trimming or gain correction.',
              'files': {str(p.relative_to(ROOT)): sha(p) for p in dependencies},
              'render': {'label': 'v026', 'block_size': 128, 'warmup_cycles': 1, 'rates': RATES}}
    dump(OUT/'run-freeze-before.json', freeze)
    for rate in RATES:
        (OUT/f'input-{rate}').symlink_to(DATA/f'input-{rate}', target_is_directory=True)
    shutil.copyfile(DATA/'plan-candidate.json', OUT/'plan-candidate.json')
    spec = importlib.util.spec_from_file_location('frozen_spectrum_tool', ROOT/'tools/spectrum_validation.py')
    tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
    tool.render(OUT, HOST, PLUGIN, 'candidate', 'v026')
    for rate in RATES:
        tool.analyze(DATA/f'reference-{rate}', OUT/f'v026-{rate}', OUT/f'analysis-v026-{rate}', rate)
    rows, bands, fine, regions = [], [], [], []
    for rate in RATES:
        old = json.loads((PREVIOUS/f'analysis-v025-{rate}/results.json').read_text())
        new = json.loads((OUT/f'analysis-v026-{rate}/results.json').read_text())
        for case in new['cases']:
            setting, probe = case['setting'], case['probe']
            audio = {}
            for role, folder in [('reference', DATA/f'reference-{rate}'), ('v025', PREVIOUS/f'v025-{rate}'), ('v026', OUT/f'v026-{rate}')]:
                sr, x = wavfile.read(folder/setting/probe)
                assert sr == rate and x.dtype == np.float32 and x.shape == (rate*4+17, 2) and np.isfinite(x).all()
                audio[role] = x
            row = {'sample_rate': rate, 'setting': setting, 'probe': probe,
                   **{role: raw(audio['reference'], audio[role]) for role in ('v025', 'v026')},
                   'output_change': raw(audio['v025'], audio['v026'])}
            def ordered(x):
                u = x.view(np.uint32)
                return np.where((u & 0x80000000) != 0, ~u, u ^ 0x80000000).astype(np.int64)
            row['output_max_ulp_distance'] = int(np.max(abs(ordered(audio['v026'])-ordered(audio['v025']))))
            row['output_changed_samples'] = int(np.count_nonzero(audio['v025'].view(np.uint32) != audio['v026'].view(np.uint32)))
            for metric in ('rms_error', 'max_abs_error'): row[metric+'_regressed'] = row['v026'][metric] > row['v025'][metric]
            rows.append(row)
        compared = compare_band_tables(old['bands'], new['bands']); bands += compared
        with (PREVIOUS/f'analysis-v025-{rate}/spectra.csv').open() as f: oldfine = list(csv.DictReader(f))
        with (OUT/f'analysis-v026-{rate}/spectra.csv').open() as f: newfine = list(csv.DictReader(f))
        fine += compare_band_tables(oldfine, newfine, True)
        for band in ('audible', 'ultrasonic', 'near-nyquist'):
            selected = [x for x in compared if x['band'] == band and x['eligible']]
            regions.append({'sample_rate': rate, 'band': band, 'v025': old['summary'][band], 'v026': new['summary'][band],
                'residual_power_changes': changes(np.array([x['error_power_v025'] for x in selected]), np.array([x['error_power_v026'] for x in selected]))})
    report = {'scope': freeze['scope'], 'absolute_sample_tolerance': 1e-6, 'aggregate': summary(rows),
              'per_rate': {str(r): summary([x for x in rows if x['sample_rate'] == r]) for r in RATES},
              'regions': regions, 'raw_cases': rows,
              'raw_regressions': [x for x in rows if x['rms_error_regressed'] or x['max_abs_error_regressed']],
              'band_rows': len(bands), 'fine_rows': len(fine)}
    dump(OUT/'comparison.json', report); write_csv(OUT/'bands-comparison.csv', bands); write_csv(OUT/'spectra-comparison.csv', fine)
    lines = ['# Warm full-spectrum v0.2.6 regression', '', freeze['scope'], '',
        '| Rate | Raw maximum v025 → v026 | Mean case RMS v025 → v026 | RMS improved/regressed/equal | Pass ≤1e-6 v025 → v026 |',
        '|---|---:|---:|---:|---:|']
    for rate in RATES:
        s = report['per_rate'][str(rate)]; a, b, c = s['v025'], s['v026'], s['rms_error']
        lines.append(f"| {rate} | {a['maximum_sample_error']:.10g} → {b['maximum_sample_error']:.10g} | {a['mean_case_rms']:.10g} → {b['mean_case_rms']:.10g} | {c['improved']}/{c['regressed']}/{c['equal']} | {a['passes_1e_minus6']} → {b['passes_1e_minus6']} |")
    lines += ['', '| Rate / region | Mean absolute level error dB v025 → v026 | Median relative residual MSE dB v025 → v026 | Residual power improved/regressed/equal |', '|---|---:|---:|---:|']
    for s in regions:
        a, b, c = s['v025'], s['v026'], s['residual_power_changes']
        lines.append(f"| {s['sample_rate']} / {s['band']} | {a['mean_absolute_band_level_error_db']:.9g} → {b['mean_absolute_band_level_error_db']:.9g} | {a['median_relative_wave_mse_db']:.7g} → {b['median_relative_wave_mse_db']:.7g} | {c['improved']}/{c['regressed']}/{c['equal']} |")
    lines += ['', 'All 81 complete recordings and all raw regressions/pass counts are retained in comparison.json. All detailed and aggregate band comparisons are in bands-comparison.csv; fine logarithmic cells are in spectra-comparison.csv. Every strict level, spectral residual and raw regression remains counted. Band summaries have no pass criterion. Low-reference bands below -120 dBFS are flagged and excluded only from level summaries; their metrics remain present.', '',
        'White noise reaches Nyquist; quiet/moderate logarithmic chirps cover 20 Hz through .49 Fs. Nine Fatness/Color pairs at each of 44.1/48/96 kHz give 81 cases. Source/reference levels and every recorded sample position are preserved. The unchanged tool uses 32768-sample overlapping Welch Hann windows with boundary zero extension for full sample coverage. Welch power and level agreement do not establish waveform identity.', '',
        'This is an existing-probe warm diagnostic with one complete input warmup cycle, distinct from complete cold-start and fresh idle/reentry validation. No new model selection, fitting, production edit, installation or device action occurred. Inputs are explicit symlinks to frozen data; original reference/v025 recordings and v5 reports were read only.', '',
        'run-freeze-before.json pins the source, both actual plugin binaries, host, tool, input/reference/v025 recordings and original v4 analyses before rendering. run-freeze-after.json verifies those dependencies remain unchanged and hashes new evidence. Reproduce in a fresh destination with this run.py or the unchanged tools/spectrum_validation.py render/analyze subcommands.']
    (OUT/'README.md').write_text('\n'.join(lines)+'\n')
    for path, digest in freeze['files'].items(): assert sha(ROOT/path) == digest, path
    after = {**freeze, 'dependencies_unchanged': True,
             'outputs': {str(p.relative_to(ROOT)): sha(p) for p in OUT.rglob('*') if p.is_file() and not p.is_symlink() and p.name not in ('run-freeze-before.json', 'run-freeze-after.json')}}
    dump(OUT/'run-freeze-after.json', after)
    print(json.dumps(report['aggregate'], indent=2))


if __name__ == '__main__': main()
