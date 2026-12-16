#!/usr/bin/env python3
"""Read and close one shared-algebra result; no model/math/audio execution."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
PRIOR = OUT.parent / 'color-state-law'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
def create(name, value):
    with (OUT / name).open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    lock = read(OUT / 'FROZEN-BEFORE-CONTROLS.json')
    for path, expected in lock['files'].items():
        assert sha(path) == expected, path
    result = read(OUT / 'FACTOR-RESULTS.json')
    original = read(PRIOR / 'CONTROL-RESULTS.json')
    baseline = read(OUT / 'BASELINE-POSITIVE-CONTROLS.json')
    guards = read(OUT / 'SHARED-ALGEBRA-GUARDS.json')
    assert baseline['all_pass'] and len(baseline['targets']) == 4 and len(baseline['controls']) == 8
    assert guards['all_pass'] and len(guards['rows']) == 7
    assert not result['necessary_constraints_all_pass']
    assert result['necessary_old_C1_constraints'] == {
        'all4_old_direct_C1_b0_words_exact': False,
        'no_unobserved_b0_walk_across_declared_loops': False,
        'all_frozen_inspection_vectors_finite_and_stable': True}
    old = {row['history']: row for row in original['results'] if row['graph'] == 'double_target_minus_double_previous'}
    comparison = []
    for row in result['rows']:
        before = old[row['history']]
        assert len(before['records']) == len(row['records'])
        for a, b in zip(before['records'], row['records']):
            assert a['frame'] == b['frame']
            comparison.append({'history': row['history'], 'frame': a['frame'],
                'old_current_bits': a['current_used']['float_bits'],
                'new_current_bits': b['current_used']['float_bits'],
                'all_current_used_float_bits_equal': a['current_used']['float_bits'] == b['current_used']['float_bits'],
                'both_double_targets_and_deltas': next(item for item in row['both_double_targets_and_deltas'] if item['frame'] == a['frame'])})
    create('COMPARISON-TO-PRIOR.json', {'scope': 'Comparison only at frozen inspection frames, not every intermediate coefficient or audio sample.',
        'prior_result_sha256': sha(PRIOR / 'CONTROL-RESULTS.json'),
        'shared_result_sha256': sha(OUT / 'FACTOR-RESULTS.json'),
        'inspection_vectors': len(comparison),
        'equal_current_float_vectors': sum(item['all_current_used_float_bits_equal'] for item in comparison),
        'rows': comparison})
    files = {path.name: {'bytes': path.stat().st_size, 'sha256': sha(path)}
             for path in sorted(OUT.iterdir()) if path.is_file() and path.name != 'FINAL-AUDIT.json'}
    create('FINAL-AUDIT.json', {'status': 'SHARED_ALGEBRA_GRAPH_CLOSED_NECESSARY_C1_GATES_FAILED',
        'all_frozen_dependencies_unchanged': True, 'frozen_dependencies': len(lock['files']),
        'canonical_positive_controls': {'double_targets_exact': 4, 'control_timings_exact': 8},
        'independent_shared_algebra_guard_points_pass': 7,
        'histories': 11, 'graphs': 1, 'necessary_constraints': result['necessary_old_C1_constraints'],
        'all_inspection_current_float_vectors_equal_prior_graph': all(item['all_current_used_float_bits_equal'] for item in comparison),
        'inspection_vectors': len(comparison),
        'no_retune_variant_audio_build_DSP_candidate_extraction_endpoint_correction_product_Git_UI_device_action': True,
        'old_studies_and_failures_unchanged': True, 'files': files, 'self_excluded_from_own_hashes': True})
    print(json.dumps({'inspection_vectors': len(comparison),
        'equal_vectors': sum(item['all_current_used_float_bits_equal'] for item in comparison),
        'final_audit_sha256': sha(OUT / 'FINAL-AUDIT.json')}))


if __name__ == '__main__':
    main()
