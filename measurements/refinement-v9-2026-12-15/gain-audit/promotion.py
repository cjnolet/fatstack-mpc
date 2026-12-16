#!/usr/bin/env python3
"""Pre-output acceptance criteria for the preselected range-only candidate."""
import json
from pathlib import Path
import driver

OUT = Path(__file__).resolve().parent
lock = driver.read(OUT/'PROMOTION-CRITERIA-BEFORE.json')
assert driver.sha(OUT/'FROZEN-BEFORE.json') == lock['original_freeze_sha256']
driver.verify_files(lock['files'])
driver.check()
results = driver.read(OUT/'RESULTS.json')
rows = results['records']
mapping = [row for row in results['fixed_mapping_diagnostics']
           if row['role'] in ('reference', 'candidate-arm64', 'candidate-x86_64')]
assert len(rows) == 16 and len(mapping) == 30
noncenter = [row for row in rows if row['family'] == 'static' and row['case'] != 'G2']
assert len(noncenter) == 8
gates = {
    'architecture_and_center': results['all_architecture_and_center_gates_pass'],
    'all_reference_and_candidate_static_mapping_guards': all(row['all_mapping_guards_pass'] for row in mapping),
    'fixed72_dB_span_within_point005_dB': all(abs(error) <= .005 for row in mapping
        for error in row['observed_minus_fixed_hypothesis_db']['72'].values()),
    'all8_noncenter_static_complete_RMS_improves': all(
        row['candidate_arm64_vs_reference']['rmse'] < row['fatstack_vs_reference']['rmse'] for row in noncenter),
    'each_rate_family_mean_complete_RMS_improves': all(
        value['candidate_arm64_vs_reference']['mean_recording_rmse'] < value['fatstack_vs_reference']['mean_recording_rmse']
        for name, value in results['raw_summary'].items() if name != 'all16'),
    'no_individual_maximum_increase_above_1e_minus6_FS': all(
        row['candidate_arm64_vs_reference']['max_abs_error'] <= row['fatstack_vs_reference']['max_abs_error'] + 1e-6 for row in rows),
    'no_lost_raw_1e_minus6_pass': not any(row['candidate_minus_raw208_reference_regression']['lost_tolerance_pass'] for row in rows),
}
driver.dump_new(OUT/'PROMOTION-RESULTS.json', {
    'criteria_lock_sha256': driver.sha(OUT/'PROMOTION-CRITERIA-BEFORE.json'),
    'results_sha256': driver.sha(OUT/'RESULTS.json'), 'gates': gates,
    'all_promotion_gates_pass': all(gates.values()),
    'scope': 'Range-only functional correction; passing does not establish Gain or whole-plugin sample identity.'})
print(json.dumps({'gates': gates, 'all_pass': all(gates.values())}, indent=2))
