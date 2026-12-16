#!/usr/bin/env python3
"""Freeze the authorized reused-cohort H2 check before its first model output."""
import driver as d


def main():
    out, old = d.OUT, d.OLD
    assert not (out / 'FROZEN-BEFORE.json').exists() and not (out / 'renders').exists()
    candidate = out.parent / 'gain-parameter-candidate'
    predictor = candidate / 'native209-build/render.dylib'
    assert d.sha(candidate / 'ARTIFACT-LOCK.json') == '3bccc5455fb0e5addfdfce7b0977a25779e6578ad952fe6056abbfca93542d00'
    assert d.sha(predictor) == '4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'
    d.old.check()
    d.old.verify_native()
    for role in ['candidate-arm64', 'reference']:
        d.old.verify_role(role)
    files = d.inventory(out) | d.inventory(predictor.parent)
    files |= d.old.read(old / 'FROZEN-BEFORE.json')['files']
    for role in ['candidate-arm64', 'reference']:
        files |= d.old.read(old / f'RENDER-{role}.json')['files']
    for filename in [old / 'FROZEN-BEFORE.json', old / 'NATIVE-PREDICTIONS-FROZEN.json', old / 'RESULTS.json',
        old / 'RENDER-candidate-arm64.json', old / 'RENDER-reference.json', candidate / 'ARTIFACT-LOCK.json',
        candidate / 'SOURCE-FROZEN-BEFORE-BUILD.json']:
        files[str(filename)] = d.sha(filename)
    d.dump(out / 'FROZEN-BEFORE.json', {
        'status': 'ROOT_AUTHORIZED_KNOWN64_H2_NATIVE_STUDY_FROZEN_BEFORE_OUTPUTS',
        'predictor': str(predictor), 'predictor_sha256': d.sha(predictor), 'files': files,
        'conditions': 16, 'actual_outputs': 0, 'new_reference_outputs': 0,
        'criteria': {'anchor_outputs_byte_identical_H1': 10, 'quiet_offgrid_complete_RMS_strict_improvement_each_rate': True,
            'per_record_maximum_increase_limit_fs': 1e-6, 'no_lost_1e_minus6_pass': True,
            'hot_mean_RMS_increase_limit_fs_each_rate': 1e-8},
        'scoring': 'Completeoriginalpositionrawstereowords;startup/transitions/events/tailsretained.Noalignment/fittedscalar/trim.',
        'no_audio_outputs_yet': True, 'known_selection_not_fresh_confirmation': True})
    print('Knownstudyfreeze:', d.sha(out / 'FROZEN-BEFORE.json'), 'files:', len(files))


if __name__ == '__main__':
    main()
