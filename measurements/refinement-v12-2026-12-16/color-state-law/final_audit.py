#!/usr/bin/env python3
"""Close the coefficient-only calculation; no math model or audio execution."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())


def main():
    freeze = read(OUT / 'FROZEN-BEFORE-CONTROLS.json')
    for path, expected in freeze['files'].items():
        assert sha(path) == expected, path
    result, controls = read(OUT / 'CONTROL-RESULTS.json'), read(OUT / 'POSITIVE-CONTROLS.json')
    assert controls['all_pass'] and len(controls['targets']) == 4 and len(controls['controls']) == 8
    assert result['positive_controls_all_exact'] and len(result['results']) == 22
    assert all(row['exact_saved_target_reproduction'] for row in controls['targets'])
    assert all(row['exact_saved_control_reproduction'] for row in controls['controls'])
    previous = {row['history']: row for row in result['results'] if row['graph'] == 'double_target_minus_double_previous'}
    b0 = {name: row['records'][-1]['current_used']['float_bits'][0] for name, row in previous.items()}
    assert b0['C1_immediate_one_loop'] - b0['C1_immediate_no_loop'] == 256
    assert b0['C1_immediate_four_loops'] - b0['C1_immediate_no_loop'] == 1024
    observations = {row['history']: row['old_coefficient_comparison']['observed_bits'][0]
                    for row in previous.values() if 'old_coefficient_comparison' in row}
    assert len({observations[name] for name in ('C1_immediate_no_loop', 'C1_immediate_one_loop', 'C1_immediate_four_loops')}) == 1
    files = {path.name: {'bytes': path.stat().st_size, 'sha256': sha(path)}
             for path in sorted(OUT.iterdir()) if path.is_file() and path.name != 'FINAL-AUDIT.json'}
    audit = {'status': 'COEFFICIENT_ONLY_PROGRAMS_CLOSED_NO_FULL_MODEL_TRIAL_SUPPORTED',
        'all_frozen_files_unchanged': True, 'frozen_dependency_count': len(freeze['files']),
        'positive_controls': {'saved_double_targets_exact': 4, 'saved_float_control_timings_exact': 8},
        'histories': 11, 'graphs': 2, 'outcomes_retained': 22,
        'previous_target_predicted_b0_walk': {'one_loop': 256, 'four_loops': 1024},
        'observed_direct_b0_walk': {'one_loop': 0, 'four_loops': 0},
        'known_C1_direct_feedthrough_counterexample_preserved': True,
        'V11_silent_first_failed_gate_unchanged_and_no_extraction': True,
        'no_new_audio_build_plugin_native_DSP_candidate_fit_product_Git_UI_device_operation': True,
        'files': files, 'self_excluded_from_own_hashes': True}
    with (OUT / 'FINAL-AUDIT.json').open('x') as stream:
        stream.write(json.dumps(audit, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'outcomes': 22, 'no_full_model_trial_supported': True,
                      'report_sha256': sha(OUT / 'REPORT.md'), 'audit_sha256': sha(OUT / 'FINAL-AUDIT.json')}))


if __name__ == '__main__':
    main()
