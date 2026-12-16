#!/usr/bin/env python3
"""Source/result inventory only. Does not calculate new controls/coefficients."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[2]
ACTIVE = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
RAW = '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def create(name, value):
    with (OUT / name).open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    canonical = ACTIVE / 'plugins/Fatstack/src/Fatstack.cpp'
    assert sha(canonical) == RAW
    names = [
        'tools/research_sample_linear.py', 'tools/research_sample_linear_v3.py',
        'tools/research_sample_color_schedule.py', 'tools/research_color_v4.py',
        'tools/trial_color_ramp_v6.py', 'tools/trial_color_target_delta_v6.py',
        'tools/trial_color_precision_v6.py', 'tools/trial_color_zero_target_v6.py',
        'tools/analyze_color_target_trajectory_v6.py',
        'measurements/sample-accuracy-2026-12-14/linear/control_float_helpers/helper.c',
        'measurements/sample-accuracy-2026-12-15/linear-v3/coefficient-update-search.json',
        'measurements/sample-accuracy-2026-12-15/linear-v3/coefficient-activation-search.json',
        'measurements/sample-accuracy-2026-12-15/linear-v3/schedule16-results.json',
        'measurements/refinement-v6-2026-12-15/color-ramp-whole-path/coefficient-state.cpp',
        'measurements/refinement-v6-2026-12-15/color-target-delta-whole-path/paired_hp_colour_target_delta.cpp',
        'measurements/refinement-v6-2026-12-15/color-target-constraints/FINDINGS.md',
        'measurements/refinement-v6-2026-12-15/color-target-constraints/trajectory-control/DECLARATION.json',
        'measurements/refinement-v6-2026-12-15/color-target-constraints/trajectory-control/RESULTS.json',
        'measurements/refinement-v6-2026-12-15/color-isolation/float-kernel/SUPPORTED-C1.json',
        'measurements/refinement-v6-2026-12-15/color-closed-loop/plan-immediate.json',
        'measurements/refinement-v6-2026-12-15/color-closed-loop/plan-delayed.json',
        'measurements/refinement-v6-2026-12-15/color-closed-loop/SUMMARY.json',
        'measurements/refinement-v7-2026-12-15/static-color/RESULTS.json',
        'measurements/refinement-v7-2026-12-15/first-color-wake/README.md',
        'measurements/refinement-v7-2026-12-15/color-first-active-clock/README.md',
        'measurements/refinement-v8-2026-12-15/static-color-id/arithmetic-comparison/H1.patch',
        'measurements/refinement-v8-2026-12-15/color-target-float-state/H2.patch',
        'measurements/refinement-v8-2026-12-15/static-color-id/README.md',
        'measurements/refinement-v8-2026-12-15/color-target-float-state/REPORT.md',
        'measurements/refinement-v8-2026-12-15/coefficient-history-feasibility/TEST-PROPOSAL.md',
        'measurements/refinement-v11-2026-12-15/color-mechanism/AUDIT.json',
        'measurements/refinement-v11-2026-12-15/color-mechanism/PROPOSAL.md',
        'measurements/refinement-v11-2026-12-15/color-own-wake/REPORT.md',
        'measurements/refinement-v11-2026-12-15/color-own-wake/SOURCE-DIFFS.patch',
        'measurements/refinement-v11-2026-12-15/three-knob-triage/REPORT.md',
        'measurements/refinement-v11-2026-12-15/color-silent-first-audit/RESULTS.json',
        'measurements/refinement-v11-2026-12-15/color-silent-first-audit/REPORT.md',
    ]
    pins = {str(REPO / name): sha(REPO / name) for name in names}
    for path in [canonical, ACTIVE / 'plugins/Fatstack/src/FastApproxMath.h',
                 ACTIVE / 'plugins/Fatstack/src/FloatGainMapping.h',
                 ACTIVE / 'docs/REFERENCE-MATCHING-POLICY.md',
                 ACTIVE / 'plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt',
                 ACTIVE / 'LICENSE', Path(__file__)]:
        pins[str(path)] = sha(path)
    v3 = json.loads((REPO / 'measurements/sample-accuracy-2026-12-15/linear-v3/coefficient-update-search.json').read_text())
    executed = [row for row in v3['candidates'] if row['calc'] == 0 and row['interpolation'] == 1]
    assert len(executed) == 2
    v3source = (REPO / 'tools/research_sample_linear_v3.py').read_text()
    v6prev = (REPO / 'tools/trial_color_target_delta_v6.py').read_text()
    checks = {
        'old_v3_double_formula_rounds_target_before_float_delta': 'target[k]=float(end[k]);delta[k]=(target[k]-state[k])*(1.f/32.f);' in v3source,
        'old_v3_accumulates_float_current': 'if(mode==1)state[k]+=delta[k];' in v3source,
        'old_v6_previous_target_storage_float': 'std::array<float,5> current{1,0,0,0,0}, previousTarget{1,0,0,0,0}, delta{};' in v6prev,
        'canonical_controls_snap_on_stagnation': 'return next == state ? target : next;' in canonical.read_text(),
        'canonical_double_targets_absolute_interpolation': 'p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);' in canonical.read_text(),
    }
    assert all(checks.values())
    roots = [REPO / 'tools', REPO / 'plugins/Fatstack/src',
             REPO / 'measurements/sample-accuracy-2026-12-14',
             REPO / 'measurements/sample-accuracy-2026-12-15']
    roots += [REPO / f'measurements/refinement-v{v}-2026-12-15' for v in range(4, 12)]
    scanned, previous_target_sources = {}, []
    for root in roots:
        if not root.exists():
            continue
        for path in root.rglob('*'):
            if not path.is_file() or path.is_symlink() or path.suffix not in {'.py', '.cpp', '.h', '.hpp', '.c'}:
                continue
            if '__pycache__' in path.parts:
                continue
            try:
                source = path.read_text()
            except UnicodeDecodeError:
                continue
            if not any(token in source for token in ('colorFilter', 'MeasuredColourRamp', 'ColorCoefficient', 'float_linear_32')):
                continue
            scanned[str(path)] = sha(path)
            if 'previousTarget' in source:
                lines = [line.strip() for line in source.splitlines() if 'previousTarget' in line]
                previous_target_sources.append({'path': str(path), 'sha256': sha(path), 'lines': lines})
    create('PRIOR-AUDIT.json', {
        'scope': 'Read-only source/result audit. No new finite-control, coefficient, audio or model prediction; no builds, plugin/DSP loads or product/Git/UI/device mutation.',
        'canonical_source': str(canonical), 'canonical_raw_sha256': RAW,
        'stale_staging_root_runtime_not_used': True, 'files_sha256': pins,
        'literal_manual_review_checks': checks,
        'old_v3_executed_double_formula_float_target_delta_current_configs': [
            {key: row[key] for key in ('calc', 'amplitude', 'reciprocal', 'bandwidth', 'interpolation')} for row in executed],
        'bounded_color_source_scan': {'files': scanned, 'count': len(scanned),
                                     'previousTarget_occurrences': previous_target_sources},
        'precise_missing_interactions': [
            {'graph': 'double T, double P, double D=(T-P)/32; float C=round32(double(C)+D)',
             'prior_exact_implementation_found': False, 'new_family': 'Missing storage/rounding interaction of a known general difference-accumulator family, not a new target formula.'},
            {'graph': 'double T, double D=(T-double(C))/32; float C=round32(double(C)+D)',
             'prior_exact_implementation_found': False, 'new_family': 'Missing interaction, but conditional C1 self-correcting bound already rejects its exact endpoint interpretation under canonical settled target.'}],
        'limits': 'Named-source semantic review and bounded token search do not prove absence of all equivalent programs. Known failed float-target current/previous-target trials stay failed; V11 silent-first failed gate still forbids extraction.',
        'new_predictions_not_executed': True,
    })
    print(json.dumps({'source_files_scanned': len(scanned), 'previousTarget_source_files': len(previous_target_sources),
                      'all_literal_checks_pass': True, 'prior_audit_sha256': sha(OUT / 'PRIOR-AUDIT.json')}))


if __name__ == '__main__':
    main()
