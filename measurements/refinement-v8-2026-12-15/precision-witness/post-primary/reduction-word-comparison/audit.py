#!/usr/bin/env python3
"""Read-back of native byte guards, conditional words and all fixed predictions."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
PRIMARY = OUT.parents[1]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def gain(word):
    return float(np.asarray(word, np.uint32).view(np.float32))


def main():
    destination = OUT / 'FINAL-AUDIT.json'
    assert not destination.exists()
    before = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    assert all(sha(name) == expected for name, expected in before['files'].items())
    result = json.loads((OUT / 'RESULTS.json').read_text())
    assert sha(OUT / 'trace.dylib') == result['binary_sha256']
    stock = (OUT / 'model-frozen.cpp').read_bytes()
    assert hashlib.sha256(stock).hexdigest() == before['source_sha256']
    insertion = b'''
                if(traceReduction && traceIndex<traceCapacity){
                    traceReduction[traceIndex]=static_cast<float>(reduction);
                    traceEnvelope[traceIndex]=envelope;traceLevel[traceIndex]=level;
                    traceThreshold[traceIndex]=p[n].threshold;++traceIndex;
                }'''
    traced = (OUT / 'model-traced.cpp').read_bytes()
    assert traced.count(insertion) == 1 and traced.replace(insertion, b'') == stock
    local = OUT / 'generated-local'
    models, traces, complete_samples = {}, {}, 0
    common_E = None
    for case in ('F0', 'F100', 'F0_to100'):
        prediction = np.load(local / (case + '-eight-predictions.npy'))
        assert prediction.dtype == np.float32 and prediction.shape == (96017, 8) and np.isfinite(prediction).all()
        models[case] = prediction
        for probe in ('w9', 'w11', 'w13'):
            output = np.load(local / (case + '-' + probe + '-output.npy'))
            _, actual = wavfile.read(PRIMARY / 'renders/fatstack' / case / (probe + '.wav'))
            assert np.array_equal(output.view(np.uint32), actual.view(np.uint32))
            complete_samples += actual.size
            R = np.load(local / (case + '-' + probe + '-R.npy'))
            E = np.load(local / (case + '-' + probe + '-E.npy'))
            threshold = np.load(local / (case + '-' + probe + '-threshold.npy'))
            assert np.array_equal(R.view(np.uint32), prediction[:, 0].copy().view(np.uint32))
            if common_E is None:common_E = E
            assert np.array_equal(E.view(np.uint64), common_E.view(np.uint64))
            traces[case, probe] = R, E, threshold
    assert complete_samples == result['literal_audio_channel_samples'] == 1728306
    h4 = json.loads((PRIMARY / 'post-primary/reduction-first/CONSTRAINTS.json').read_text())['rows']
    h4 = {(r['case'], r['frame']): r for r in h4 if r['role'] == 'reference'}
    own = json.loads((PRIMARY / 'CONSTRAINTS.json').read_text())['rows']
    own = {(r['case'], r['frame']): r for r in own if r['role'] == 'fatstack' and r['model_id'] == 0}
    comparison = json.loads((OUT / 'COMPARISONS.json').read_text())
    assert sha(OUT / 'COMPARISONS.json') == result['comparisons_sha256']
    metadata = json.loads((PRIMARY / 'PUBLIC-MAKEUP-PREDICTIONS.json').read_text())
    db_words = {(case, p['frame']): p['db_state_word'] for case, points in metadata.items() for p in points}
    def lattice(row):
        values = [w for lo, hi in row['common_ranges'] for w in range(lo, hi + 1)
                  if 0x3b800000 <= w <= 0x3f800000 and w % 64 == 0]
        assert len(values) == 1
        return values[0]
    target = int(np.asarray(10. ** (-34. / 20), np.float32).view(np.uint32))
    forty = int(np.float32(40).view(np.uint32))
    expanded = []
    for row in comparison['rows']:
        case, frame = row['case'], row['frame']
        assert row['conditional_reference_H4_lattice_word'] == lattice(h4[case, frame])
        R, E, threshold = traces[case, 'w9']
        assert row['current_source_predicted_R_word'] == int(R[frame].view(np.uint32)) == lattice(own[case, frame])
        assert row['current_envelope_hex'] == float(E[frame]).hex()
        assert row['current_threshold_word'] == int(threshold[frame].view(np.uint32))
        assert row['eight_prediction_words'] == models[case][frame].view(np.uint32).tolist()
        if case == 'F0':cohort = 'F0_calibration'
        elif case == 'F0_to100' and frame < 24000:cohort = 'F0_before_event'
        elif row['current_threshold_word'] == target and db_words[case, frame] == forty:cohort = 'F100_current_controls_settled'
        else:cohort = 'F100_current_controls_transition'
        expanded.append({**row, 'own_current_control_cohort': cohort})
    for summary in result['summaries']:
        index = [':'.join(name) for name in before['formula_names']].index(summary['formula'])
        selected = [r for r in expanded if r['cohort'] == summary['cohort']]
        distance = [abs(r['eight_prediction_words'][index] - r['conditional_reference_H4_lattice_word']) for r in selected]
        delta = [abs(gain(r['eight_prediction_words'][index]) - gain(r['conditional_reference_H4_lattice_word'])) for r in selected]
        assert len(selected) == summary['points'] and sum(d == 0 for d in distance) == summary['exact_R_words']
        assert max(distance) == summary['maximum_absolute_word_distance'] and max(delta) == summary['maximum_absolute_gain_difference']
    cohorts = []
    for index, name in enumerate(before['formula_names']):
        for cohort in ('F0_calibration', 'F0_before_event', 'F100_current_controls_transition', 'F100_current_controls_settled'):
            selected = [r for r in expanded if r['own_current_control_cohort'] == cohort]
            distances = [abs(r['eight_prediction_words'][index] - r['conditional_reference_H4_lattice_word']) for r in selected]
            cohorts.append({'formula': ':'.join(name), 'own_current_control_cohort': cohort, 'points': len(selected),
                            'equal_R_words': sum(d == 0 for d in distances), 'different_R_words': sum(d != 0 for d in distances),
                            'maximum_word_distance': max(distances) if distances else None})
    (OUT / 'CONTROL-COHORTS.json').write_text(json.dumps({
        'scope': 'Additional read-back classification, not new scoring/selection: current own-model target/state only. Reference state remains unobserved.',
        'definition': 'Separate F-step pre-eventF0 points. F100settled requires both public makeupstate40 and logged current threshold at its known standard−34dB target. Primary makeup-only cohorts remain unchanged.',
        'summaries': cohorts}, indent=2) + '\n')
    assert all(sha(name) == expected for name, expected in before['files'].items())
    value = {'status': 'PASS', 'auditor_sha256': sha(__file__),
             'recording_only_patch_verified_against_frozen_source': True,
             'literal_complete_native_actual_audio_channel_samples': complete_samples,
             'current_formula_logged_R_equal_on_every_frame': True,
             'all_native_envelope_words_identical': True,
             'H4_and_actual_FAT_positive_control_word_constraints_rechecked': len(expanded),
             'all_eight_word_comparison_summaries_independently_recomputed': True,
             'local_array_sha256': {p.name: sha(p) for p in sorted(local.glob('*.npy'))},
             'results_sha256': sha(OUT / 'RESULTS.json'),
             'control_cohorts_sha256': sha(OUT / 'CONTROL-COHORTS.json'),
             'all_frozen_files_unchanged': True, 'no_fit_or_audio_correction': True}
    destination.write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps({'status': 'PASS', 'guarded_audio_samples': complete_samples,
                      'constraint_points': len(expanded), 'current_control_cohorts': cohorts[:4]}, indent=2))


if __name__ == '__main__':
    main()
