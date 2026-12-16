#!/usr/bin/env python3
"""Read-only Color prior audit and supplied complete-raw scorer. Never renders."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
ACTIVE = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
V8 = PROJECT / 'measurements/refinement-v8-2026-12-15'


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def audit():
    evidence = [
        'high-color-silent-first/REPORT.md',
        'high-color-silent-first/DECLARATION.json',
        'high-color-silent-first/RESULTS.json',
        'silent-first-wake/README.md',
        'silent-first-wake/RESULTS.json',
        'static-color-id/README.md',
        'color-target-float-state/REPORT.md',
        'color-zero-gain-decoupling-proposal/PROPOSAL.md',
        'coefficient-history-feasibility/TEST-PROPOSAL.md',
        'coefficient-history-feasibility/REFERENCE-OPERANDS.json',
        'posthoc-high-color-public-nodes/REPORT.md',
        'stage-rounding/REPORT.md',
        'stage-rounding/run.py',
        'stage-rounding/H0.cpp',
        'stage-rounding/H1.cpp',
        'stage-rounding/H1.patch',
        'scalar-audio-graph/REPORT.md',
        'scalar-audio-graph/H0.cpp',
        'scalar-audio-graph/H1.cpp',
        'scalar-audio-graph/H1.patch',
    ]
    files = [V8 / p for p in evidence]
    for rel in [
        'refinement-v6-2026-12-15/color-isolation/float-kernel/README.md',
        'refinement-v6-2026-12-15/color-closed-loop/README.md',
        'refinement-v6-2026-12-15/color-target-constraints/FINDINGS.md',
        'refinement-v7-2026-12-15/first-color-wake/README.md',
        'refinement-v7-2026-12-15/color-first-active-clock/README.md',
    ]:
        files.append(PROJECT / 'measurements' / rel)
    active = ACTIVE / 'plugins/Fatstack/src/Fatstack.cpp'
    files += [active, HERE / 'README.md', Path(__file__)]
    sources = {n: (V8 / n).read_text() for n in [
        'stage-rounding/H0.cpp', 'stage-rounding/H1.cpp',
        'scalar-audio-graph/H0.cpp', 'scalar-audio-graph/H1.cpp']}
    level = 'const double level=std::max(std::abs(a[0][n]),std::abs(a[1][n]))*linear;'
    boundary = ('roundModuleBuffer(b,count);\n            '
                'idleGates[3].end(a[0],a[1],b[0],b[1],count,sampleRate);')
    result = {
        'scope': 'Existing text/source audit only; no compile/render/library load/audio prediction.',
        'files': {str(p): sha(p) for p in files},
        'literal_checks': {
            'old_H0_detector_uses_double_gain_buffer': level in sources['stage-rounding/H0.cpp'],
            'old_H1_detector_line_unchanged': level in sources['stage-rounding/H1.cpp'],
            'old_H1_rounds_gain_handoff_before_detector': boundary in sources['stage-rounding/H1.cpp'],
            'adopted_scalar_H0_detector_line': level in sources['scalar-audio-graph/H0.cpp'],
            'adopted_scalar_H1_detector_line_unchanged': level in sources['scalar-audio-graph/H1.cpp'],
            'active_detector_still_double_gain_buffer': level in active.read_text(),
            'active_compressor_audio_has_float_input_boundary':
                'const float input=measuredAudioFloat(a[ch][n]);' in active.read_text(),
        },
        'prior_coverage': 'Detector input cast occurred inside old207 all-module buffer trial; no exact isolated current209 trial identified.',
    }
    assert all(result['literal_checks'].values()), result['literal_checks']
    operands = read(V8 / 'coefficient-history-feasibility/REFERENCE-OPERANDS.json')
    result['operand_counts'] = {
        'history_rows': len(operands['history_rows']),
        'history_groups': dict(Counter(r['group'] for r in operands['history_rows'])),
        'broad_rows': len(operands['broad_rows']),
        'broad_groups': dict(Counter(r['group'] for r in operands['broad_rows'])),
        'counts_are_independent_waveforms': False,
    }
    high = read(V8 / 'high-color-silent-first/RESULTS.json')
    result['high_color_existing_primary'] = {
        'conditions': len(high['primary_raw']),
        'passes_1e_minus6': sum(r['complete_raw']['passes_1e_minus6'] for r in high['primary_raw']),
        'worst_max_abs_error': max(r['complete_raw']['max_abs_error'] for r in high['primary_raw']),
        'all_actual_native_exact': all(r['bitwise_equal'] for r in high['native_actual_checks']),
        'cold_native_only_conditions': len(high['native_only_cold_scores']),
    }
    write(HERE / 'AUDIT.json', result)
    print(json.dumps({k: v for k, v in result.items() if k != 'files'}, indent=2))


def score(bindings, output):
    # Imported only for externally supplied audio; this utility has no host path.
    import numpy as np
    from scipy.io import wavfile
    spec = read(bindings)
    assert spec['complete_raw_no_transforms'] is True
    assert spec['source_build_freeze_sha256'] and spec['bindings_frozen_before_outputs'] is True

    def load(entry, frames, rate):
        path = Path(entry['path'])
        assert sha(path) == entry['sha256'], str(path)
        if path.suffix == '.f32':
            data = np.fromfile(path, dtype='<f4').reshape((-1, 2))
        else:
            found_rate, data = wavfile.read(path)
            assert found_rate == rate
        assert data.dtype == np.float32 and data.shape == (frames, 2)
        assert np.isfinite(data).all()
        return data

    def metric(a, b):
        error = a.astype(np.float64) - b.astype(np.float64)
        maximum = float(np.max(np.abs(error)))
        return {'max_abs_error': maximum, 'rmse': float(np.sqrt(np.mean(error * error))),
                'equal_float_words': a.tobytes() == b.tobytes(),
                'different_float_words': int(np.count_nonzero(a.view(np.uint32) != b.view(np.uint32))),
                'samples': int(a.size), 'passes_1e_minus6': maximum <= 1e-6}

    rows = []
    for row in spec['rows']:
        a, b, y = (load(row[k], row['frames'], row['rate'])
                   for k in ('baseline', 'candidate', 'reference'))
        item = {k: row[k] for k in ('id', 'group', 'rate')}
        item.update({'baseline': metric(a, y), 'candidate': metric(b, y),
                     'candidate_vs_baseline': metric(b, a)})
        item['rms_regression'] = item['candidate']['rmse'] - item['baseline']['rmse']
        item['max_regression'] = item['candidate']['max_abs_error'] - item['baseline']['max_abs_error']
        item['require_exact_preservation'] = row.get('require_exact_preservation', False)
        item['preservation_pass'] = not item['require_exact_preservation'] or item['candidate_vs_baseline']['equal_float_words']
        rows.append(item)
    groups = defaultdict(list)
    for row in rows:
        groups[(row['group'], row['rate'])].append(row)
    summaries = []
    for (group, rate), members in sorted(groups.items()):
        summaries.append({'group': group, 'rate': rate, 'conditions': len(members),
            'baseline_mean_rmse': float(np.mean([r['baseline']['rmse'] for r in members])),
            'candidate_mean_rmse': float(np.mean([r['candidate']['rmse'] for r in members])),
            'baseline_worst_max': max(r['baseline']['max_abs_error'] for r in members),
            'candidate_worst_max': max(r['candidate']['max_abs_error'] for r in members),
            'strict_RMS_regressions': sum(r['rms_regression'] > 0 for r in members),
            'strict_max_regressions': sum(r['max_regression'] > 0 for r in members),
            'preservation_failures': sum(not r['preservation_pass'] for r in members)})
    write(output, {'scope': 'Supplied complete raw recordings only; no gain/alignment/latency fit or trimming.',
                   'bindings_sha256': sha(bindings), 'summaries': summaries, 'rows': rows,
                   'acceptance_decision': 'NOT_DEFINED_BY_THIS_METRIC_UTILITY'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('audit')
    scoring = sub.add_parser('score')
    scoring.add_argument('bindings', type=Path)
    scoring.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.command == 'audit':
        audit()
    else:
        score(args.bindings, args.output)
