#!/usr/bin/env python3
"""Algebra on saved measurements/scalar nodes; never execute DSP or compile."""
from pathlib import Path
import hashlib
import json
import math

ACTIVE = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
OUT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def create(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    paths = {
        'cold_C1_supported': ACTIVE / 'measurements/refinement-v6-2026-12-15/color-isolation/float-kernel/SUPPORTED-C1.json',
        'saved_public_nodes': ACTIVE / 'measurements/refinement-v8-2026-12-15/posthoc-high-color-public-nodes/RESULTS.json',
        'saved_v6_constraints': ACTIVE / 'measurements/refinement-v6-2026-12-15/color-target-constraints/RESULTS.json',
        'v8_silent_first_declaration': ACTIVE / 'measurements/refinement-v8-2026-12-15/high-color-silent-first/DECLARATION.json',
        'source': Path(__file__).resolve(),
    }
    before = {name: {'path': str(path), 'sha256': sha(path)} for name, path in paths.items()}
    create(OUT / 'PARAMETER-DECLARATION.json', {
        'scope': 'Predeclared algebra-only comparison requested by parent. All measurements and scalar calls were already observed; this is not unseen evidence.',
        'files': before,
        'comparison_nodes': ['saved standard_double_pow10', 'saved adapted_FMA_pow10', 'saved upstream_strict_pow10', 'saved adapted_db_half_gain'],
        'calculations': ['A_eff=sqrt(1+2*(b0-1)/(1-a2)) from known cold C1 vector, conditional on normalized RBJ identities.',
                         '40*log10(A_eff); saved_node_A-A_eff; same fixed node differences against saved reference C1 cold/silent free-fit projections.',
                         'Read prior sqrt_public_db_full_gain amplitude only as historical context, not a newly added tested function.'],
        'stop_rule': 'Do not select target math, recover new coefficient words, generate target coefficients, change bandwidth or execute a graph. Cold endpoint is not target. No fit, audio read/write, compiler, library load, native/reference render, product or device action.',
    })
    data = {name: json.loads(path.read_text()) for name, path in paths.items() if name != 'source'}
    coefficient = data['cold_C1_supported']['model']['coefficients']
    b0, _, _, _, a2 = coefficient
    amplitude = math.sqrt(1 + 2 * (b0 - 1) / (1 - a2))
    node = next(row for row in data['saved_public_nodes']['scalar_nodes']['colors'] if row['color'] == 1)
    names = ('standard_double_pow10', 'adapted_FMA_pow10', 'upstream_strict_pow10', 'adapted_db_half_gain')
    comparisons = [{'node': name, 'saved_amplitude': node[name],
                    'saved_amplitude_minus_cold_RBJ_projection': node[name] - amplitude}
                   for name in names]
    saved_fits = []
    for row in data['saved_public_nodes']['projected_fit_rows']:
        if row['color'] == 1 and row['product'] == 'reference':
            saved_fits.append({
                'suite': row['suite'], 'rate': row['rate'],
                'saved_conditional_RBJ_amplitude': row['conditional_RBJ_amplitude'],
                'saved_conditional_gain_db': row['conditional_gain_db'],
                'saved_n0_minus1': row['fitted_n0_minus1'],
                'saved_n2_minus1': row['fitted_n2_minus1'],
                'node_minus_fit_amplitude': {name: node[name] - row['conditional_RBJ_amplitude'] for name in names},
            })
    sqrt_row = next(row for row in data['saved_v6_constraints']['amplitude_tests']
                    if row['formula'] == 'sqrt_public_db_full_gain')
    assert all(sha(paths[name]) == value['sha256'] for name, value in before.items())
    create(OUT / 'PARAMETER-COMPARISON.json', {
        'scope': 'Algebraic projections and copied saved scalar nodes only, not an intended target or new DSP prediction.',
        'declaration_sha256': sha(OUT / 'PARAMETER-DECLARATION.json'),
        'known_cold_C1_coefficients': coefficient,
        'cold_conditional_RBJ_amplitude': amplitude,
        'cold_conditional_RBJ_gain_db': 40 * math.log10(amplitude),
        'requested_comparisons': comparisons,
        'saved_reference_fit_comparisons': saved_fits,
        'historical_sqrt_public_db_at_gain8': sqrt_row['A_at_gain8'],
        'identifiability': {
            'C1_adapted_and_upstream_strict_nodes_identical': node['adapted_FMA_pow10'] == node['upstream_strict_pow10'],
            'C075_saved_strict_minus_adapted': next(row for row in data['saved_public_nodes']['scalar_nodes']['colors'] if row['color'] == .75)['upstream_strict_pow10'] - next(row for row in data['saved_public_nodes']['scalar_nodes']['colors'] if row['color'] == .75)['adapted_FMA_pow10'],
            'cold_A_is_target': False,
            'new_silent_first_impulse_endpoint_would_be_target_without_runtime_proof': False,
            'selection': 'No function selected. New C1 isolation can discriminate endpoint/kernel behavior, but cannot distinguish adapted from upstream strict power at C1. A later predeclared C.75 intervention is useful only after C1 passes gates.',
        },
        'all_inputs_unchanged': True,
    })
    print(json.dumps({'cold_conditional_A': amplitude, 'requested_comparisons': comparisons,
                      'no_function_selected': True}, indent=2))


if __name__ == '__main__':
    main()
