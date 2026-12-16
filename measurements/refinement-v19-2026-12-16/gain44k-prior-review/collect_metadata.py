#!/usr/bin/env python3
"""Copy closed score rows and pin sources; never load audio or run a model."""
import csv
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
CANONICAL = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_new(name, data):
    encoded = json.dumps(data, indent=2, allow_nan=False) + '\n'
    with (OUT / name).open('x') as stream:
        stream.write(encoded)


def main():
    raw = CANONICAL / 'plugins/Fatstack/src/Fatstack.cpp'
    assert sha(raw) == '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
    gain = ROOT / 'measurements/sample-accuracy-2026-12-14/gain/gain-topology-validation.json'
    gain_data = json.loads(gain.read_text())
    rows = [r for r in gain_data['rows'] if r['probe'] == 'quiet_noise.wav'
            and r['model'] in ['double_input_gain', 'float_input_gain', 'float_fast_input_gain']]
    assert len(rows) == 18
    write_new('EVIDENCE.json', {
        'kind': 'source_and_closed_metadata_only_review',
        'source_report': str(gain), 'source_sha256': sha(gain),
        'rows_copied_verbatim_no_metric_recomputation': rows,
        'actual_bit_exact_quiet_gain_automation_rates_in_V9': [48000, 96000],
        'direct_reference_baseline_gain_transition_rates_in_older_study': [44100, 96000],
        'older_gain_study_linear_amplitude_state_alternative_present': False,
        'older_gain_study_independent_gain_decay_alternatives_present': False,
        'older_gain_study_independent_callback_or_dormancy_comparison_present': False,
        'older_gain_study_primary_scope': 'three point2second transition windows per probe; not full raw recordings',
        '44k_control_decay_origin': 'separate Fatness-makeup study; then used unchanged in direct Gain reconstruction',
        'interpretation': 'direct strong conditional Gain compatibility at44k; not uniquely identified private law or universal identity',
        'new_input_prediction_model_build_audio_or_fit': False,
        'current_sleep_target_snap_outputs_opened': False,
        'dormancy_proposal_created_or_acquired': False,
        'production_git_ui_device_edits': False,
    })

    static = ROOT / 'measurements/refinement-v19-2026-12-16/static-localization'
    def same_static(row):
        return (row['Fatness_normalized'], row['Color_normalized'], row['Gain_normalized']) == ('0.5', '0.25', '0.5')
    with (static / 'STATIC-GRID-150.csv').open() as stream:
        full = [r for r in csv.DictReader(stream) if same_static(r)]
    with (static / 'STATIC-WINDOWS-450.csv').open() as stream:
        late44 = [r for r in csv.DictReader(stream) if same_static(r)
                  and r['rate'] == '44100' and r['window'] == 'post100ms']
    assert len(full) == 6 and len(late44) == 2
    write_new('CLOSED-STATIC-LOOKUP.json', {
        'scope': 'separate Root-requested F50C25G0 fixed-controls lookup; not Gain-automation evidence',
        'source_paths': [str(static / name) for name in ['STATIC-GRID-150.csv', 'STATIC-WINDOWS-450.csv']],
        'source_sha256': {name: sha(static / name) for name in ['STATIC-GRID-150.csv', 'STATIC-WINDOWS-450.csv']},
        'complete_raw_rows_copied_as_original_csv_strings': full,
        '44k_post100ms_rows_copied_as_original_csv_strings': late44,
        'pcm_read_or_reduced': False,
        'limits': [
            'fixed controls do not mean a stationary input or settled stationary response',
            'post100ms still contains changing test material',
            'the source table stores only prefix first100ms post100ms; no later held-tone window',
            'complete chain error does not uniquely attribute private stage ownership',
            'this lookup makes no MPC wrapper oversampling or hardware1x measurement claim',
        ],
    })

    relative_sources = [
        'tools/research_sample_gain.py', 'tools/sample_automation.py',
        'desktop/OfflineRender.cpp',
        'measurements/sample-accuracy-2026-12-14/gain/README.md',
        'measurements/sample-accuracy-2026-12-14/gain/gain-topology-validation.json',
        'measurements/sample-accuracy-2026-12-14/gain/baseline-44100/F0_C50_G0/manifest.json',
        'measurements/sample-accuracy-2026-12-14/automation/suite/plan-reference-44100.json',
        'measurements/sample-accuracy-2026-12-14/automation/suite/reference-44100/gain/manifest.json',
        'measurements/sample-accuracy-2026-12-14/dynamics/README.md',
        'measurements/sample-accuracy-2026-12-14/dynamics/fastapprox_helpers/recover_makeup_decay.py',
        'measurements/refinement-v9-2026-12-15/gain-audit/REPORT.md',
        'measurements/refinement-v9-2026-12-15/gain-audit/driver.py',
        'measurements/refinement-v9-2026-12-15/gain-audit/prepare.py',
        'measurements/refinement-v9-2026-12-15/gain-audit/JOBS.json',
        'measurements/refinement-v9-2026-12-15/gain-audit/FROZEN-BEFORE.json',
        'measurements/refinement-v9-2026-12-15/gain-audit/plan-quiet-events-reference-48000.json',
        'measurements/refinement-v9-2026-12-15/gain-audit/plan-quiet-events-reference-96000.json',
        'measurements/refinement-v9-2026-12-15/gain-inverse-known64/REPORT.md',
        'measurements/refinement-v9-2026-12-15/gain-automation-actual/REPORT.md',
        'measurements/refinement-v9-2026-12-15/gain-automation-actual/driver.py',
        'measurements/refinement-v9-2026-12-15/gain-inverse-confirmation/REPORT.md',
        'measurements/refinement-v9-2026-12-15/gain-inverse-confirmation/README.md',
        'measurements/refinement-v9-2026-12-15/gain-range-candidate/project/desktop/OfflineRender.cpp',
        'measurements/refinement-v9-2026-12-15/gain-range-candidate/project/plugins/Fatstack/src/Fatstack.cpp',
        'measurements/refinement-v19-2026-12-16/static-localization/STATIC-GRID-150.csv',
        'measurements/refinement-v19-2026-12-16/static-localization/STATIC-WINDOWS-450.csv',
    ]
    sources = [raw, CANONICAL / 'docs/MODEL-V2.md'] + [ROOT / name for name in relative_sources]
    write_new('SOURCES.json', {
        'canonical_raw209_sha256_verified': sha(raw),
        'files': {str(path): sha(path) for path in sources},
        'review_sources': {str(path): sha(path) for path in [Path(__file__), OUT / 'README.md']},
        'historical_44k_gain_host_source_binary_freeze_not_found_in_bounded_review': True,
        'this_manifest_does_not_upgrade_historical_provenance': True,
    })
    write_new('FINAL-RECEIPT.json', {
        'status': 'BOUNDED_REVIEW_COMPLETE_NO_NEW_AUDIO_OR_MODEL',
        'files': {p.name: sha(p) for p in sorted(OUT.iterdir()) if p.is_file()},
        'new_predictions_audio_models_or_production_changes': False,
        'authorization_boundary': 'Root owns any later design/freeze/prediction/reference GO',
    })
    print('Closed-score metadata copied and source hashes pinned; no audio/model invoked.')


if __name__ == '__main__':
    main()
