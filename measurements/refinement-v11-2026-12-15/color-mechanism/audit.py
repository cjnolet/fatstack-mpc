#!/usr/bin/env python3
"""Read saved source/reports only; no model, compiler, renderer, or DSP execution."""
from pathlib import Path
import hashlib
import json

ACTIVE = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
OUT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(relative):
    return json.loads((ACTIVE / relative).read_text())


def config(row):
    keys = ('calc', 'amplitude', 'reciprocal', 'bandwidth', 'interpolation',
            'activation', 'mode', 'schedule', 'label', 'noise_absolute_loss')
    return {k: row[k] for k in keys if k in row}


def main():
    paths = [
        'docs/REFERENCE-MATCHING-POLICY.md',
        'plugins/Fatstack/src/Fatstack.cpp',
        'plugins/Fatstack/src/FastApproxMath.h',
        'tools/research_sample_linear.py',
        'tools/research_sample_linear_v3.py',
        'tools/research_color_v4.py',
        'tools/trial_color_ramp_v6.py',
        'tools/trial_color_target_delta_v6.py',
        'tools/trial_color_precision_v6.py',
        'measurements/sample-accuracy-2026-12-14/linear/control_float_helpers/helper.c',
        'measurements/sample-accuracy-2026-12-15/linear-v3/helper-coefficient-search.cpp',
        'measurements/sample-accuracy-2026-12-15/linear-v3/helper-activation.cpp',
        'measurements/sample-accuracy-2026-12-15/linear-v3/helper-schedule16.cpp',
        'measurements/sample-accuracy-2026-12-15/linear-v3/coefficient-update-search.json',
        'measurements/sample-accuracy-2026-12-15/linear-v3/coefficient-activation-search.json',
        'measurements/sample-accuracy-2026-12-15/linear-v3/schedule16-results.json',
        'measurements/refinement-v6-2026-12-15/color-isolation/float-kernel/SUPPORTED-C1.json',
        'measurements/refinement-v6-2026-12-15/color-target-constraints/FINDINGS.md',
        'measurements/refinement-v6-2026-12-15/color-target-constraints/trajectory-control/RESULTS.json',
        'measurements/refinement-v6-2026-12-15/color-closed-loop/README.md',
        'measurements/refinement-v7-2026-12-15/color-first-active-clock/README.md',
        'measurements/refinement-v7-2026-12-15/static-color/RESULTS.json',
        'measurements/refinement-v8-2026-12-15/static-color-id/README.md',
        'measurements/refinement-v8-2026-12-15/static-color-id/arithmetic-comparison/H1.patch',
        'measurements/refinement-v8-2026-12-15/color-target-float-state/REPORT.md',
        'measurements/refinement-v8-2026-12-15/color-target-float-state/H2.patch',
        'measurements/refinement-v8-2026-12-15/dense-lf/RESULTS-NARRATIVE.md',
        'measurements/refinement-v8-2026-12-15/high-color-silent-first/REPORT.md',
        'measurements/refinement-v8-2026-12-15/coefficient-history-feasibility/TEST-PROPOSAL.md',
        'measurements/refinement-v8-2026-12-15/coefficient-history-feasibility/REFERENCE-OPERANDS.json',
        'measurements/refinement-v10-2026-12-15/color-planning/README.md',
    ]
    hashes = {relative: sha(ACTIVE / relative) for relative in paths}
    # This proposal exists only in writable staging, outside the active checkout.
    staging_zero = OUT.parents[1] / 'refinement-v8-2026-12-15/color-zero-gain-decoupling-proposal/PROPOSAL.md'
    assert staging_zero.is_file(), staging_zero
    hashes[str(staging_zero)] = sha(staging_zero)
    update = load('measurements/sample-accuracy-2026-12-15/linear-v3/coefficient-update-search.json')
    activation = load('measurements/sample-accuracy-2026-12-15/linear-v3/coefficient-activation-search.json')
    schedule = load('measurements/sample-accuracy-2026-12-15/linear-v3/schedule16-results.json')
    same = lambda r: all(r.get(k) == value for k, value in {
        'calc': 0, 'amplitude': 0, 'reciprocal': 1,
        'bandwidth': 1.893, 'interpolation': 1}.items())
    matching_anchor = [r for r in update['all_anchor_candidates'] if same(r)]
    assert len(matching_anchor) == 1
    update_executed = [config(r) for r in update['candidates']
                       if r['calc'] == 0 and r['interpolation'] == 1]
    activation_executed = [config(r) for r in activation['candidates']
                           if r['calc'] == 0 and r['interpolation'] == 1]
    schedule_executed = [config(r) for r in schedule['candidates']
                         if r['calc'] == 0 and r['mode'] == 1]
    assert len(update_executed) == 2 and len(activation_executed) == 12
    assert len(schedule_executed) == 4
    source = (ACTIVE / 'tools/research_sample_linear_v3.py').read_text()
    literal_checks = {
        'double_formula_available': 'Coeff coefficient(double rate,double fc,double db' in source,
        'target_rounded_before_delta': 'target[k]=float(end[k]);delta[k]=(target[k]-state[k])*(1.f/32.f);' in source,
        'float_current_repeated_addition': 'if(mode==1)state[k]+=delta[k];' in source,
        'double_audio_memory': 'double memory[2][4]={{0}};' in source,
        'audio_old_non_explicit_FMA': 'double y=current[0]*x+current[1]*s[0]+current[2]*s[1]-current[3]*s[2]-current[4]*s[3];' in source,
    }
    assert all(literal_checks.values())
    saved = load('measurements/refinement-v7-2026-12-15/static-color/RESULTS.json')
    endpoint = saved['C1_target_vs_endpoint']
    differences = endpoint['c6_target_minus_held_in_held_float_ulps']
    # Read the prior result verbatim; do not evaluate a candidate or target.
    assert len(differences) == 5
    report = {
        'scope': 'Read-only source/result audit. No compilation, model output, reference recording, production/UI/device/Git mutation.',
        'active_root': str(ACTIVE),
        'files_sha256': hashes,
        'v3_literal_checks': literal_checks,
        'v3_exact_old_rounded_double_formula_anchor': matching_anchor[0],
        'v3_executed_double_formula_float_current_double_audio_update_configs': update_executed,
        'v3_executed_activation_configs': activation_executed,
        'v3_executed_schedule_configs': schedule_executed,
        'double_target_double_delta_float_current': {
            'exact_prior_source_found': False,
            'audit_limit': 'Manual semantic inspection of named sources plus bounded text search over tools and sample/v4-v10 source snapshots. No proof against all equivalent source programs.',
            'proposed_recurrence_only': 'At unchanged global phase0: T=canonical_double_colorFilter(...); D=(T-double(C))/32; emit double(C); after sample C=float(double(C)+D). First raw-activation snaps C=float(T), D=0; all controls/target/phase/idle/audio clocks retain raw209 source order.',
            'is_wholly_new_family': False,
            'reason': 'Storage/rounding interaction is untested, but self-correcting target-current delta32 family already has multiple failed trials.',
        },
        'saved_conditional_C1_constraint': {
            'target': endpoint['c6_current_setting_target'],
            'supported_float_kernel_held_vector': endpoint['held_coefficients'],
            'target_minus_held_ULP': differences,
            'continuous_self_correcting_same_binade_stall_radius_ULP': 16,
            'coordinates_outside_radius': [name for name, difference in zip(('b0','b1','b2','a1','a2'), differences) if abs(difference) > 16],
            'conclusion': 'The literal unchanged-target/current-correcting graph cannot hold this supported coefficient vector at settled controls. This is conditional coefficient feasibility, not a proof excluding every double-audio approximation to public float words.',
        },
        'recommendation': 'Do not replay rounded-double-target accumulation or execute the distinct retained-double target/delta graph as a newly supported mechanism. Parent should freeze a genuinely discriminating causal identification plan, or one complete independently motivated graph, before outputs.',
    }
    (OUT / 'AUDIT.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'old_double_formula_float_accumulator_history_configs': len(update_executed),
                      'activation_configs': len(activation_executed),
                      'schedule_configs': len(schedule_executed),
                      'conditional_C1_outside16ULP': report['saved_conditional_C1_constraint']['coordinates_outside_radius'],
                      'files_hashed': len(hashes)}, indent=2))


if __name__ == '__main__':
    main()
