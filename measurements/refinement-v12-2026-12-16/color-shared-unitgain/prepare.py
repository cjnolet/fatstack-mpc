#!/usr/bin/env python3
"""Prior audit + one extra graph freeze; never execute new scalar arithmetic."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import sys

OUT = Path(__file__).resolve().parent
PRIOR = OUT.parent / 'color-state-law'
REPO = OUT.parents[2]
ACTIVE = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
def create(name, value):
    with (OUT / name).open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    assert not (OUT / 'FROZEN-BEFORE-CONTROLS.json').exists()
    assert not (OUT / 'FACTOR-RESULTS.json').exists() and not (OUT / 'ROOT-REVIEW.json').exists()
    prior_lock = read(PRIOR / 'FROZEN-BEFORE-CONTROLS.json')
    for path, expected in prior_lock['files'].items():
        assert sha(path) == expected, path
    sources = read(PRIOR / 'PRIOR-AUDIT.json')['bounded_color_source_scan']['files']
    relevant = [REPO / name for name in ('tools/research_sample_linear_v3.py', 'tools/research_color_v5.py',
        'tools/analyze_color_joint_bounds_v6.py', 'tools/trial_color_ramp_v6.py',
        'tools/trial_color_target_delta_v6.py',
        'measurements/refinement-v4-2026-12-15/prototypes/normalization.cpp',
        'measurements/refinement-v8-2026-12-15/static-color-id/arithmetic-comparison/H1.patch')]
    occurrences = []
    for name, digest in sources.items():
        path = Path(name)
        assert sha(path) == digest
        source = path.read_text()
        if ('A*A-1' in source or 'a2-K' in source or 'a2 - K' in source or 'gain_difference' in source):
            occurrences.append({'path': name, 'sha256': digest})
    audit = {'scope': 'Source/prior audit only; no new scalar, target, control, coefficient, audio or model output.',
        'same_algebra_with_retained_double_previous_target_found': False,
        'bounded_scan_source_count': len(sources), 'literal_nearby_occurrences': occurrences,
        'manual_prior_distinctions': [
            'v3 normalization grids form raw1+alpha*A /1-alpha*A numerators then divide/multiply; double formula is rounded to float target/delta before accumulation.',
            'v6 joint bounds use C=A*A-1 and real identities b0=1+C*(1-a2)/2 for interval constraints, then evaluate the legacy target. They do not execute this sharedK operation graph or a retained-double previous-target runtime.',
            'v3/v5 conditioned effective coefficient fits have independent boost and numerator residue. These are fitted identification parameters, not K derived from alpha/A and amplitude in one target generator.',
            'Closed V12 previous-double trial uses original independent normalized numerators; its C1b0 loop walk remains a failed result.'],
        'limits': 'Bounded token scan plus semantic review of named generators does not prove absence of all equivalent programs.',
        'prior_study_and_all_failures_unchanged': True}
    create('PRIOR-AUDIT.json', audit)
    base = read(PRIOR / 'DECLARATION.json')
    guard_points = [{'rate': p['rate'], 'frequency': next(row['target_frequency'] for row in read(PRIOR / 'POSITIVE-CONTROLS.json')['targets']
        if row['rate'] == p['rate'] and row['color'] == p['color']),
        'gain': next(row['target_gain'] for row in read(PRIOR / 'POSITIVE-CONTROLS.json')['targets']
        if row['rate'] == p['rate'] and row['color'] == p['color'])}
        for p in base['saved_target_positive_controls']]
    guard_points += [{'rate': rate, 'frequency': 40., 'gain': 0.} for rate in (44100, 48000, 96000)]
    declaration = {'status': 'ONE_EXTRA_COEFFICIENT_GRAPH_FROZEN_STOP_FOR_ROOT_REVIEW',
        'base_program_freeze_sha256': sha(PRIOR / 'FROZEN-BEFORE-CONTROLS.json'),
        'base_closed_result_sha256': sha(PRIOR / 'CONTROL-RESULTS.json'),
        'graphs': ['double_target_minus_double_previous_with_one_shared_unitgain_target_algebra'],
        'unchanged': ['canonical amplitude/stdmath/BW1.893', 'doubleT/P/D,floatC',
            'global32epoch/FMAcontrols/stagnationsnap', 'firstrawsnapT=P=calc,C=float(T),D0',
            'emitbeforeadd,float(double(C)+D)', 'no32endpointsnap', 'all11histories/inspectionframes',
            'fixed_state_skipproof/boundaries'],
        'single_binary64_suffix_order': ['u=alpha/A', 'scale=1/(1+u)', 'a2=(1-u)*scale',
            'gain_product=A*A', 'gain_difference=gain_product-1', 'first_product=gain_difference*u',
            'K=first_product*scale', 'b0=1+K', 'a1=(-2*cosine)*scale', 'b1=a1', 'b2=a2-K'],
        'target_contraction': 'No FMA or implicit contraction in the alternative suffix. Canonical prefix and FMA controls remain unchanged.',
        'baseline_guard': 'Run the original canonical calculator/control positive controls EXACT before rebinding the single whole target function. Alternative target words are intentionally not required equal to canonical.',
        'independent_algebra_guards': ['Exact Fraction rational identity with legacy normalized RBJ using the rounded A/alpha/cosine as real operands.',
            'Exact rational b0+b2=1+a2 andb1=a1.',
            'Independent Fraction integer arithmetic with RNEbinary64 after each named operation must reproduce every alternative double word.',
            'Gain0 exact IEEE target identity b0=1,b1=a1,b2=a2.',
            'Finite and strict Jury stability at the seven named guard points; no fitted tolerance.'],
        'shared_algebra_guard_points': guard_points,
        'identity_limit': 'Real algebra preserves unit DC gain. Finite binary64 and accumulatedfloat sums can retain a residual; measure it, never force it to zero.',
        'necessary_old_C1_constraints': ['Allfour directb0words exact under their existing causal evidence.',
            'No unobserved b0walk across immediatezero/one/fourloops.',
            'All frozen inspection vectors finite and strictlystable.'],
        'conditional_five_word_comparison': 'Retain oldC1conditionalvector andloop equationcenter status; directb0necessarygate does not turn other centers into exact words.',
        'histories': base['histories'],
        'retention': 'Every result and bothcanonical/alternativeDoubletarget vectors/deltas retained. No operationorder/BW/phase/parameter/percoefficient variant or endpoint correction.',
        'new_C25_and_silent_C1_predictions_not_measured_targets': True,
        'V11_failed_gate_no_extraction': True,
        'no_new_output_math_before_root_review': True}
    create('DECLARATION.json', declaration)
    for name in ('THIRD_PARTY_NOTICES.txt', 'LICENSE'):
        shutil.copy2(PRIOR / name, OUT / name)
    pins = dict(prior_lock['files'])
    for path in [PRIOR / 'FROZEN-BEFORE-CONTROLS.json', PRIOR / 'DECLARATION.json', PRIOR / 'POSITIVE-CONTROLS.json',
        PRIOR / 'CONTROL-RESULTS.json', PRIOR / 'FINAL-AUDIT.json', OUT / 'PRIOR-AUDIT.json',
        OUT / 'DECLARATION.json', OUT / 'factor_controls.py', OUT / 'PROPOSAL.md',
        OUT / 'THIRD_PARTY_NOTICES.txt', OUT / 'LICENSE', Path(__file__), Path(sys.executable).resolve(), *relevant]:
        pins[str(path)] = sha(path)
    for path in (OUT / 'factor_controls.py', Path(__file__)):
        ast.parse(path.read_text(), filename=str(path))
    create('FROZEN-BEFORE-CONTROLS.json', {'status': 'BEFORE_ALL_SHARED_ALGEBRA_SCALAR_OR_COEFFICIENT_OUTPUTS',
        'files': pins, 'graphs': 1, 'histories': len(base['histories']),
        'root_review_schema': {'frozen_before_sha256': 'SHA256ofthisfile', 'one_shared_algebra_coefficient_graph_allowed': True},
        'no_new_scalar_control_coefficient_audio_or_model_output': True})
    print(json.dumps({'graphs': 1, 'histories': len(base['histories']), 'math_executed': False,
                      'freeze_sha256': sha(OUT / 'FROZEN-BEFORE-CONTROLS.json')}))


if __name__ == '__main__':
    main()
