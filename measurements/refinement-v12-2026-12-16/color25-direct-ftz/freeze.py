#!/usr/bin/env python3
"""Freeze the arithmetic successor before adoption and every actual render."""
import json
from pathlib import Path
import prepare as p


def main():
    assert not (p.OUT/'FROZEN-BEFORE.json').exists()
    assert not (p.OUT/'renders').exists()
    assert not (p.PRIOR/'renders/h2-arm64').exists()
    assert not (p.PRIOR/'renders/reference').exists()
    assert p.sha(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp') == p.RAW_SHA
    prior_lock = p.read(p.PRIOR/'FROZEN-BEFORE.json')
    p.verify(prior_lock['files'])
    original = p.read(p.PRIOR/'NATIVE-PREDICTIONS-FROZEN.json')
    p.verify(original['files'])
    assert original['outputs'] == 24 and original['gates']['all_pass'] is False
    assert sum(not value for value in original['gates']['passes'].values()) == 1
    files = p.inventory(p.OUT) | prior_lock['files'] | original['files']
    # Include every immutable predecessor source/receipt needed by the adapter.
    for name in ['prepare.py', 'predicates.py', 'driver.py', 'FROZEN-BEFORE.json',
                 'NATIVE-PREDICTIONS-FROZEN.json', 'NATIVE-FAILURE.json']:
        files[str(p.PRIOR/name)] = p.sha(p.PRIOR/name)
    math_lock = p.read(p.FTZ/'FROZEN-BEFORE-MATH.json')
    p.verify(math_lock['files'])
    files.update(math_lock['files'])
    assert p.read(p.FTZ/'SYNTHETIC-RESULTS.json')['all_declared_math_tests_pass']
    known = p.read(p.FTZ/'KNOWN-NATIVE-FEASIBILITY.json')
    assert known['ONE_global_model_exists']
    assert 'fz_before_rne' in known['global_surviving_models']
    independent = p.FTZ.parent/'color25-ftz-review/INDEPENDENT-RESULTS.json'
    assert independent.is_file()
    files[str(independent)] = p.sha(independent)
    for path in p.FTZ.rglob('*'):
        if path.is_file() and '__pycache__' not in path.parts:
            assert path.suffix not in ['.wav', '.dylib', '.npz', '.npy']
            files[str(path)] = p.sha(path)
    assert (p.FTZ/'ftz_math.py').is_file()
    assert (p.FTZ/'FROZEN-BEFORE-MATH.json').is_file()
    artifact = p.read(p.OUT/'ARTIFACT-LOCK.json')
    p.verify(artifact['pins'])
    assert len(p.records()) == 24
    assert p.read(p.OUT/'PROTOCOL.json') == p.protocol()
    p.dump(p.OUT/'FROZEN-BEFORE.json', {
        'status': 'KNOWN_NATIVE_ARITHMETIC_SUCCESSOR_BEFORE_ADOPTION_AND_ALL_ACTUAL_OUTPUT',
        'conditions_per_role': 24, 'raw_source_sha256': p.RAW_SHA,
        'bindings': artifact['bindings'], 'public_parameter_ids': artifact['public_parameter_ids'],
        'files': files,
        'old_failed_gate_unchanged': True,
        'native_predictions_known_and_reused_unchanged': True,
        'new_actual_H2_or_reference_absent': True,
        'all_tail_words_and_arithmetic_ambiguities_retained': True,
        'global_model_rule': 'ONE common arithmetic model across all main points, never per-point mode choice.',
        'root_GO_required': 'ROOT-GO.json binding thisSHA and adopt-native/h2-arm64/reference stages, independent audit/math review first.',
        'no_coefficient_extraction_or_runtime_Git_UI_device_change': True})
    print(p.sha(p.OUT/'FROZEN-BEFORE.json'))


if __name__ == '__main__':
    main()
