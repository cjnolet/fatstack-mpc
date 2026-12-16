#!/usr/bin/env python3
"""Root-approved fresh Gain-encoding criteria; freeze before fresh audio."""
import argparse
import json
import driver as d

CRITERIA = {
    'status': 'ROOT_APPROVED_BEFORE_FRESH_FREEZE_OR_AUDIO',
    'architecture': 'Each42ARMoutputsbitwiseexactitsnativepredictor;Intelall42within1e-6FSARM;metadata/finitechecksrequired.',
    'anchors_and_lower_probe': 'All30anchorand6lowerdiscriminatorH2ARMoutputsbyteidenticalH1ARM.',
    'observable_upper_probe': 'All6upperdiscriminatorcompleteuntrimmedANDdeclaredheldwindowRMSerrorsstrictlyimproveversusH1.',
    'no_per_record_RMS_regression': True,
    'per_record_maximum_increase_limit_fs': 1e-6,
    'no_lost_complete_1e_minus6_pass': True,
    'H2_all42_complete_1e_minus6_counts_and_failures': 'Prominentreportedlimitation,notagatingcriterionforthisparameterencodingcorrection;knownnongain44.1kHPstartup/F0residualsremaininprimary.',
    'matched_history_guards': 'All63H2ARM/Intel/referenceGainpairsandtheircenteranchorspassheldfullvs2halfwaveform2e-7FS,headroom.4FS,activity1.25*idle,andfixed2xlevel.005dB.',
    'fixed72_level_error_limit_abs_db': .005,
    'within_record_periodicity_is_observational_only': True,
    'whole_raw_prefix_wake_live_tail_always_retained': True,
    'no_whole_plugin_or_reference_math_graph_identity_claim': True}


def evaluate():
    d.check()
    results = d.read(d.OUT / 'RESULTS.json')
    rows = results['records']
    controls = [r for r in rows if r['kind'] != 'observable_inverse_discriminator']
    observable = [r for r in rows if r['kind'] == 'observable_inverse_discriminator']
    mapping = [r for r in results['fixed72_mapping_diagnostics'] if r['role'] in ['h2-arm64', 'h2-x86_64', 'reference']]
    assert len(rows) == 42 and len(controls) == 36 and len(observable) == 6 and len(mapping) == 63
    gates = {
        'architecture_and_metadata': all(r['architecture']['h1_ARM_vs_native']['audio_bytes_equal']
            and r['architecture']['h2_ARM_vs_native']['audio_bytes_equal']
            and r['architecture']['h2_Intel_vs_ARM']['passes_1e_minus6'] for r in rows),
        'all36_anchors_lower_probe_byte_identical_H1': all(r['architecture']['h2_ARM_vs_h1_ARM']['audio_bytes_equal'] for r in controls),
        'all6_observable_upper_complete_RMS_strictly_improves': all(r['reference_accuracy']['h2-arm64']['rmse'] < r['reference_accuracy']['h1-arm64']['rmse'] for r in observable),
        'all6_observable_upper_held_RMS_strictly_improves': all(r['window_reference_accuracy']['held']['h2-arm64']['rmse'] < r['window_reference_accuracy']['held']['h1-arm64']['rmse'] for r in observable),
        'no_complete_RMS_regression': all(r['reference_accuracy']['h2-arm64']['rmse'] <= r['reference_accuracy']['h1-arm64']['rmse'] for r in rows),
        'no_maximum_increase_above_1e_minus6': all(r['reference_accuracy']['h2-arm64']['max_abs_error'] <= r['reference_accuracy']['h1-arm64']['max_abs_error'] + 1e-6 for r in rows),
        'no_lost_complete_1e_minus6_pass': not any(r['regression']['lost_tolerance_pass'] for r in rows),
        'all63_matched_history_mapping_and_center_guards': all(r['all_own_and_center_pair_guards_pass'] for r in mapping),
        'all63_fixed72_dB_span_within_point005_dB': all(r['fixed72_within_point005_db'] for r in mapping)}
    unresolved = [{'key': r['key'], 'rate': r['rate'], 'case': r['case'], 'probe': r['probe'],
        'complete_raw_metric': r['reference_accuracy']['h2-arm64'],
        'window_reference_accuracy': r['window_reference_accuracy']} for r in rows if not r['reference_accuracy']['h2-arm64']['passes_1e_minus6']]
    d.dump_new(d.OUT / 'PROMOTION-RESULTS.json', {'original_freeze_sha256': d.sha(d.OUT / 'FROZEN-BEFORE.json'),
        'results_sha256': d.sha(d.OUT / 'RESULTS.json'), 'criteria': CRITERIA,
        'gates': gates, 'all_gates_pass': all(gates.values()),
        'H2_complete_1e_minus6_passes': 42 - len(unresolved), 'H2_complete_1e_minus6_conditions': 42,
        'unresolved_complete_raw_accuracy_failures': unresolved,
        'scope': 'FinitefreshGain-onlyinverseconfirmation;doesnotpromoteproductorclaimwholeplugin/referencegraphidentity.'})
    print(json.dumps({'gates': gates, 'all_pass': all(gates.values())}, indent=2))
    print('H2complete1e-6passes:', 42 - len(unresolved), '/42;allfailedcasesretained.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['describe', 'evaluate'])
    args = parser.parse_args()
    if args.stage == 'describe':
        print(json.dumps(CRITERIA, indent=2))
    else:
        evaluate()
