#!/usr/bin/env python3
"""Authorized metadata-only continuation; the original frozen driver is intact.

Replace only its over-precise double peak consistency assertion in memory
with exact float32 word equality. Audio, parameters, plans, metrics and all
acceptance gates remain the original frozen functions and constants.
"""
import argparse
import ast
from datetime import datetime, timezone
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
JUCE = ROOT.parent / 'JUCE'
DRIVER_SHA = '81bff041466163743020df3484e6059e5972906dab784ea6b6f72427bb96b42e'
DRIVER_LOCK_SHA = 'ff677e326220cf5263a8ee1e291e3520e0d94d2cf9f87f076241ec173c329ec7'
NATIVE_LOCK_SHA = 'fe3d4b7eba0320bcb38449479c33d49eeab6d1d89e32bbdb09a97887b0fbd1e0'
OLD_LINE = "assert np.isclose(row['peak'], peak, rtol=1e-12, atol=1e-18)"
NEW_LINE = "assert bits(row['peak']) == bits(peak), (row['peak'], peak)"
PROTECTED = ['native', 'render', 'analyze', 'metric', 'summarize', 'records',
             'verify_native', 'verify_role', 'same_mapping', 'validate_public_parameters']
sys.dont_write_bytecode = True


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def dump_new(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def driver():
    path = OUT / 'driver.py'
    assert sha(path) == DRIVER_SHA
    assert sha(OUT / 'DRIVER-FROZEN-BEFORE.json') == DRIVER_LOCK_SHA
    assert sha(OUT / 'NATIVE-PREDICTIONS-FROZEN.json') == NATIVE_LOCK_SHA
    spec = importlib.util.spec_from_file_location('unchanged_frozen_driver', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.check_driver()
    text = path.read_text()
    assert text.count(OLD_LINE) == 1 and NEW_LINE not in text
    nodes = {node.name: node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef)}
    protected_before = {name: getattr(module, name) for name in PROTECTED}
    original_function = ast.get_source_segment(text, nodes['verify_manifest'])
    assert original_function.count(OLD_LINE) == 1
    adapted_function = original_function.replace(OLD_LINE, NEW_LINE)
    exec(compile(adapted_function, str(OUT / 'peak-metadata-only-in-memory.py'), 'exec'), module.__dict__)
    assert all(getattr(module, name) is value for name, value in protected_before.items())
    module.METADATA_ONLY_CONTINUATION = True
    return module


def check():
    module = driver()
    lock = read(OUT / 'CONTINUATION-FROZEN-BEFORE.json')
    assert lock['driver_sha256'] == DRIVER_SHA and lock['driver_lock_sha256'] == DRIVER_LOCK_SHA
    assert lock['native_lock_sha256'] == NATIVE_LOCK_SHA
    assert lock['adapter_sha256'] == sha(Path(__file__))
    module.verify_files(lock['files'])
    return module


def freeze():
    module = driver()
    module.verify_native()
    assert not (OUT / 'RENDER-reference.json').exists()
    assert all(not (OUT / 'renders' / role).exists() for role in module.OWN_ROLES)
    attempts = read(OUT / 'RENDER-reference-ATTEMPT.json')['runs']
    assert len(attempts) == 9 and all(run['returncode'] == 0 for run in attempts)
    assert {run['job'] for run in attempts} == {job['name'] for job in module.jobs()}
    for run in attempts:
        assert sha(run['log']) == run['log_sha256']
    diagnostics, primary_failures = [], []
    for record in module.records():
        path = module.output_path('reference', record)
        rate, audio = wavfile.read(path)
        assert rate == record['rate'] and audio.dtype == np.float32
        assert audio.shape == (round(2.65 * rate) + 29, 2) and np.isfinite(audio).all()
        metadata_path = path.parent / 'manifest.json'
        metadata = read(metadata_path)
        matching = [row for row in metadata['files'] if row['file'] == record['probe']]
        assert len(matching) == 1
        row = matching[0]
        peak = float(np.max(np.abs(audio)))
        primary_pass = bool(np.isclose(row['peak'], peak, rtol=1e-12, atol=1e-18))
        assert module.bits(row['peak']) == module.bits(peak), (path, row['peak'], peak)
        item = {'key': module.record_key(record), 'file': str(path),
                'metadata_peak': row['peak'], 'exact_widened_float32_peak': peak,
                'difference': peak - row['peak'], 'metadata_float32_bits': module.bits(row['peak']),
                'WAV_peak_float32_bits': module.bits(peak), 'original_peak_assertion_pass': primary_pass,
                'tiny_scientific_value': 0 < abs(row['peak']) < 1e-5,
                'sha256': sha(path), 'raw_audio_sha256': module.raw_sha(audio)}
        diagnostics.append(item)
        if not primary_pass:
            primary_failures.append(item)
    assert len(diagnostics) == 102 and len(primary_failures) == 4
    assert any(item['tiny_scientific_value'] for item in diagnostics)
    dump_new(OUT / 'PRIMARY-DRIVER-FAILURE.json', {
        'status': 'ORIGINAL_FROZEN_DRIVER_FAILURE_RETAINED_WITHOUT_OVERWRITE',
        'observed_exception': 'AssertionError in driver.py line196 verify_manifest during reference post-render validation.',
        'original_assertion': OLD_LINE, 'driver_sha256': DRIVER_SHA, 'driver_lock_sha256': DRIVER_LOCK_SHA,
        'reference_attempt_sha256': sha(OUT / 'RENDER-reference-ATTEMPT.json'),
        'successful_host_jobs': 9, 'saved_reference_outputs': 102,
        'original_peak_assertion_failures_in_saved_data': primary_failures,
        'all102_reference_peak_float32_words_exact': True,
        'tiny_scientific_values_checked': sum(item['tiny_scientific_value'] for item in diagnostics),
        'full_peak_serialization_audit': diagnostics,
        'authorization': 'Root authorized additive separately frozen verifier precision correction, preserving original driver, lock, failure and all102 reference outputs. No audio/model/parameter/scoring adjustment or reference rerender.'})
    text = (OUT / 'driver.py').read_text()
    adapted = text.replace(OLD_LINE, NEW_LINE)
    patch = ''.join(difflib.unified_diff(text.splitlines(keepends=True), adapted.splitlines(keepends=True),
                                      fromfile='frozen-driver.py', tofile='metadata-only-in-memory-driver.py'))
    with (OUT / 'peak-metadata-serialization.patch').open('x') as stream:
        stream.write(patch)
    source_paths = [JUCE / 'modules/juce_core/json/juce_JSON.h',
                    JUCE / 'modules/juce_core/json/juce_JSON.cpp',
                    JUCE / 'modules/juce_core/text/juce_String.cpp',
                    JUCE / 'modules/juce_core/system/juce_StandardHeader.h']
    snapshots = OUT / 'public-juce-formatter'
    snapshots.mkdir()
    provenance = []
    for source in source_paths:
        snapshot = snapshots / source.name
        with snapshot.open('xb') as stream:
            stream.write(source.read_bytes())
        provenance.append({'public_source': str(source), 'snapshot': str(snapshot), 'sha256': sha(source)})
    dump_new(OUT / 'PUBLIC-JUCE-FORMATTER-PROVENANCE.json', {
        'scope': 'Public JUCE8.0.12 source matching host declared version; no proprietary plugin internals inspected.',
        'sources': provenance,
        'host_call': 'OfflineRender.cpp uses JSON::toString(manifest) with default FormatOptions maxDecimalPlaces15.',
        'formatter_path': 'JSON.h default15 -> JSON.cpp double serialiseDouble(d,opt.getMaxDecimalPlaces()) -> String.cpp serialiseDouble.',
        'interpretation': 'Host peak is the maximum absolute output float sample widened to double. Serialized JSON may differ in double decimal places but all102 saved reference peak float32 words are exact, including tiny scientific values.',
        'correction': 'Require exact float32 word equality; do not change RMS, parameters, events, waveforms, model, raw comparison functions or acceptance gates.'})
    chronology = {
        'status': 'PREPARED_BEFORE_ANY_OLD_OR_NEW_ACTUAL_AUDIO',
        'prepared_utc': datetime.now(timezone.utc).isoformat(),
        'ordered_events': [
            'Original inputs/source/bundles/nativepredictor frozen8dd4f491… before any audio.',
            'Original driver frozenff677e32… before any audio.',
            'All102 native208 predictions frozenfe3d4b7e… before any actual reference.',
            'All9 reference host jobs succeeded and102 outputs saved.',
            'Original post-render metadata validation stopped at driver.py196 peak precision assertion; no reference receipt published.',
            'Read-only audit found4 tiny double serialization discrepancies; all102 peak float32words exact.',
            'Root explicitly authorized minimal metadata-only continuation preserving original failure and outputs.',
            'This adapter and public formatter provenance are frozen before adoption/reference receipt and remaining3roles.'
        ],
        'preserved_reference_files': {str(path): sha(path) for path in sorted((OUT / 'renders/reference').rglob('*')) if path.is_file()},
        'no_reference_rerender': True, 'no_scoring_change': True,
    }
    dump_new(OUT / 'CONTINUATION-CHRONOLOGY-BEFORE.json', chronology)
    files = [Path(__file__), OUT / 'PRIMARY-DRIVER-FAILURE.json', OUT / 'peak-metadata-serialization.patch',
             OUT / 'PUBLIC-JUCE-FORMATTER-PROVENANCE.json', OUT / 'CONTINUATION-CHRONOLOGY-BEFORE.json',
             OUT / 'RENDER-reference-ATTEMPT.json']
    files += source_paths + sorted(snapshots.glob('*'))
    files += [Path(run['log']) for run in attempts]
    files += [Path(name) for name in chronology['preserved_reference_files']]
    dump_new(OUT / 'CONTINUATION-FROZEN-BEFORE.json', {
        'status': 'METADATA_ONLY_ADAPTER_AND_ALL102_EXISTING_REFERENCE_OUTPUTS_FROZEN_BEFORE_REMAINING_ACTUAL_AUDIO',
        'adapter_sha256': sha(Path(__file__)), 'driver_sha256': DRIVER_SHA,
        'driver_lock_sha256': DRIVER_LOCK_SHA, 'native_lock_sha256': NATIVE_LOCK_SHA,
        'single_runtime_change': {'old': OLD_LINE, 'new': NEW_LINE},
        'no_original_file_or_audio_overwritten': True, 'no_model_parameter_or_scoring_change': True,
        'files': {str(path): sha(path) for path in files}})
    check()
    print(json.dumps({'continuation_lock_sha256': sha(OUT / 'CONTINUATION-FROZEN-BEFORE.json'),
                      'adapter_sha256': sha(Path(__file__)), 'reference_outputs_reused': 102,
                      'additional_audio_generated': False}), flush=True)


def adopt_reference():
    module = check()
    frozen = module.check_driver()
    module.verify_native()
    assert not (OUT / 'RENDER-reference.json').exists()
    assert all(not (OUT / 'renders' / role).exists() for role in module.OWN_ROLES)
    runs = read(OUT / 'RENDER-reference-ATTEMPT.json')['runs']
    metadata = []
    for job in module.jobs():
        for case in read(job['reference_plan'])['cases']:
            metadata.append(module.verify_manifest('reference', job, case, frozen))
    assert len(metadata) == 30
    destination = OUT / 'renders/reference'
    files = {str(path): sha(path) for path in sorted(destination.rglob('*')) if path.is_file()}
    files.update({run['log']: run['log_sha256'] for run in runs})
    module.dump_new(OUT / 'RENDER-reference.json', {
        'status': 'EXISTING102_REFERENCE_OUTPUTS_ADOPTED_AFTER_METADATA_ONLY_VERIFIER_CORRECTION',
        'role': 'reference', 'outputs': 102,
        'original_freeze_sha256': module.FROZEN_SHA,
        'driver_lock_sha256': DRIVER_LOCK_SHA,
        'native_predictions_lock_sha256': NATIVE_LOCK_SHA,
        'runs': runs, 'metadata_checks': metadata, 'files': files,
        'reconstructed_from_existing_successful_jobs_no_rerender': True,
        'original_failure_sha256': sha(OUT / 'PRIMARY-DRIVER-FAILURE.json'),
        'continuation_lock_sha256': sha(OUT / 'CONTINUATION-FROZEN-BEFORE.json'),
        'metadata_only_change': {'old': OLD_LINE, 'new': NEW_LINE}})
    module.verify_role('reference')
    check()
    print(json.dumps({'adopted_reference_outputs': 102, 'reference_receipt_sha256': sha(OUT / 'RENDER-reference.json'),
                      'additional_audio_generated': False}), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['freeze', 'adopt-reference', 'render', 'analyze'])
    parser.add_argument('--role', choices=['old-arm64', 'new-arm64', 'new-x86_64'])
    arguments = parser.parse_args()
    if arguments.stage == 'freeze':
        assert arguments.role is None
        freeze()
    elif arguments.stage == 'adopt-reference':
        assert arguments.role is None
        adopt_reference()
    elif arguments.stage == 'render':
        assert arguments.role is not None
        module = check()
        module.render(arguments.role)
        check()
    else:
        assert arguments.role is None
        module = check()
        module.analyze()
        check()
        evidence = [OUT / 'CONTINUATION-FROZEN-BEFORE.json', OUT / 'PRIMARY-DRIVER-FAILURE.json',
                    OUT / 'RENDER-reference.json', OUT / 'RESULTS.json', OUT / 'FROZEN-AFTER.json']
        dump_new(OUT / 'CONTINUATION-AFTER.json', {
            'all_original_dependencies_and_existing_reference_outputs_unchanged': True,
            'original_driver_and_lock_unchanged': True, 'original_failure_retained': True,
            'only_runtime_change': {'old': OLD_LINE, 'new': NEW_LINE},
            'all_audio_scoring_and_acceptance_functions_unchanged': True,
            'files': {str(path): sha(path) for path in evidence}})


if __name__ == '__main__':
    main()
