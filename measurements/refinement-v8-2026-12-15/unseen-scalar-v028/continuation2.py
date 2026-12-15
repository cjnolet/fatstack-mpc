#!/usr/bin/env python3
"""Second additive correction: public VST3 read-back is the host float cache.

Preserve both previous frozen drivers and all existing audio. Keep the first
peak verifier correction, and compare actual_parameters.normalized with the
requested public normalized float32 word. No DSP/mapping/scoring change.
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

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
JUCE = ROOT.parent / 'JUCE'
FIRST_SHA = 'f97aedfe7a439cf1280b341085ecb7d812e595e9128d5e8341d5ad703e2f531f'
FIRST_LOCK_SHA = 'b19b7596804523c42220746249ee095a20e47f332f48a886e72dc496e5c98aa5'
OLD_EXPRESSION = "expected = (np.float32(normalized) if role == 'reference' else\n                    expected_public_normalized(normalized, NAMES.index(name)))"
NEW_EXPRESSION = 'expected = np.float32(normalized)'
PROTECTED = ['native', 'render', 'analyze', 'metric', 'summarize', 'records',
             'verify_native', 'verify_role', 'same_mapping', 'verify_manifest', 'expected_public_normalized']
sys.dont_write_bytecode = True


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def dump_new(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def first_adapter():
    path = OUT / 'continuation.py'
    assert sha(path) == FIRST_SHA
    assert sha(OUT / 'CONTINUATION-FROZEN-BEFORE.json') == FIRST_LOCK_SHA
    spec = importlib.util.spec_from_file_location('unchanged_first_adapter', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def driver():
    module = first_adapter().check()
    text = (OUT / 'driver.py').read_text()
    nodes = {node.name: node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef)}
    original = ast.get_source_segment(text, nodes['validate_public_parameters'])
    assert original.count(OLD_EXPRESSION) == 1 and NEW_EXPRESSION not in original
    adapted = original.replace(OLD_EXPRESSION, NEW_EXPRESSION)
    protected = {name: getattr(module, name) for name in PROTECTED}
    exec(compile(adapted, str(OUT / 'host-cache-metadata-only-in-memory.py'), 'exec'), module.__dict__)
    assert all(getattr(module, name) is value for name, value in protected.items())
    return module


def check():
    module = driver()
    lock = read(OUT / 'CONTINUATION2-FROZEN-BEFORE.json')
    assert lock['adapter_sha256'] == sha(Path(__file__))
    assert lock['first_adapter_sha256'] == FIRST_SHA and lock['first_lock_sha256'] == FIRST_LOCK_SHA
    module.verify_files(lock['files'])
    return module


def freeze():
    module = driver()
    module.verify_native()
    module.verify_role('reference')
    assert not (OUT / 'RENDER-old-arm64.json').exists()
    assert not (OUT / 'renders/new-arm64').exists() and not (OUT / 'renders/new-x86_64').exists()
    runs = read(OUT / 'RENDER-old-arm64-ATTEMPT.json')['runs']
    assert len(runs) == 9 and all(run['returncode'] == 0 for run in runs)
    assert {run['job'] for run in runs} == {job['name'] for job in module.jobs()}
    for run in runs:
        assert sha(run['log']) == run['log_sha256']
    diagnostics, failures = [], []
    for record in module.records():
        path = module.output_path('old-arm64', record)
        audio = module.load_audio(path, record['rate'])
        metadata = read(path.parent / 'manifest.json')
        plan = read(OUT / f'plan-{record["suite"]}-fatstack-{record["rate"]}.json')
        case = [item for item in plan['cases'] if item['name'] == record['case']][0]
        values = []
        for name, normalized in case['parameters'].items():
            matches = [item for item in metadata['actual_parameters'] if item['name'] == name]
            assert len(matches) == 1
            actual = matches[0]['normalized']
            old_prediction = module.expected_public_normalized(normalized, module.NAMES.index(name))
            assert module.bits(actual) == module.bits(normalized), (record, name, actual, normalized)
            value = {'name': name, 'requested_bits': module.bits(normalized), 'actual_bits': module.bits(actual),
                     'original_internal_roundtrip_prediction_bits': module.bits(old_prediction),
                     'original_prediction_pass': module.bits(actual) == module.bits(old_prediction)}
            values.append(value)
            if not value['original_prediction_pass']:
                failures.append({'key': module.record_key(record)} | value)
        diagnostics.append({'key': module.record_key(record), 'public_values': values,
                            'file_sha256': sha(path), 'raw_audio_sha256': module.raw_sha(audio)})
    assert len(diagnostics) == 102 and len(failures) == 12
    dump_new(OUT / 'SECOND-VERIFIER-FAILURE.json', {
        'status': 'BOTH_PRIOR_FROZEN_DRIVERS_AND_SECOND_VERIFIER_FAILURE_RETAINED',
        'observed_exception': "AssertionError in unchanged driver.py validate_public_parameters: old-arm64 Color actual0.082999996840954 versus predicted0.08299998939037323.",
        'prior_adapter_sha256': FIRST_SHA, 'prior_lock_sha256': FIRST_LOCK_SHA,
        'successful_old_host_jobs': 9, 'existing_old_outputs': 102,
        'all408_public_parameter_words_match_requested': True,
        'original_internal_roundtrip_prediction_failures_by_output': failures,
        'unique_manifest_failures': 3, 'all_record_public_parameter_audits': diagnostics,
        'cause': 'Public JUCE VST3 host getValue() reads cachedParamValues; setValue() stores requested newValue directly. This is not a measurement of core SDK normalized state.',
        'authorization': 'Root authorized a second additive metadata-only correction after all public requested words and public cache source semantics were verified. No reference/old rerender, native DSP mapping or raw scoring/gate change.'})
    original = (OUT / 'driver.py').read_text()
    assert original.count(OLD_EXPRESSION) == 1
    updated = original.replace(OLD_EXPRESSION, NEW_EXPRESSION)
    patch = ''.join(difflib.unified_diff(original.splitlines(keepends=True), updated.splitlines(keepends=True),
                                      fromfile='frozen-driver.py', tofile='host-cache-metadata-only-in-memory-driver.py'))
    with (OUT / 'host-cache-metadata-serialization.patch').open('x') as stream:
        stream.write(patch)
    source = JUCE / 'modules/juce_audio_processors_headless/format_types/juce_VST3PluginFormatImpl.h'
    text = source.read_text()
    assert 'return pluginInstance.cachedParamValues.get (vstParamIndex);' in text
    assert 'pluginInstance.cachedParamValues.set (vstParamIndex, newValue);' in text
    snapshot = OUT / 'public-juce-host-cache'
    snapshot.mkdir()
    copies = [(source, snapshot / source.name),
              (JUCE / 'LICENSE.md', snapshot / 'LICENSE.md'),
              (JUCE / 'LICENSE.md', OUT / 'public-juce-formatter/LICENSE.md')]
    for source_path, destination in copies:
        with destination.open('xb') as stream:
            stream.write(source_path.read_bytes())
    dump_new(OUT / 'PUBLIC-JUCE-HOST-CACHE-PROVENANCE.json', {
        'scope': 'Public JUCE8.0.12 VST3 host source with copyright headers and original JUCE license retained.',
        'source': str(source), 'source_sha256': sha(source),
        'snapshot': str(snapshot / source.name),
        'semantics': {'getValue': 'return pluginInstance.cachedParamValues.get(vstParamIndex)',
                      'setValue': 'cachedParamValues.set(vstParamIndex,newValue), then parameterDispatcher.push'},
        'coordinate': 'Host/controller requested normalized float32 read-back, not core SDK parameter roundtrip.',
        'validation': 'Compare every public actual_parameters normalized word with requested float32 word for every role; actual ARM/native byte equality independently validates the DSP mapping.',
        'unchanged': ['native bridge JUCE FMA+SDK roundtrip', 'all audio', 'source/bundles/plans', 'raw metrics', 'acceptance gates']})
    dump_new(OUT / 'CONTINUATION2-CHRONOLOGY-BEFORE.json', {
        'prepared_utc': datetime.now(timezone.utc).isoformat(),
        'ordered_events': ['First metadata-only peak continuation frozen and original102 reference outputs adopted without rerender.',
                           'All9old-arm64 host jobs returned0 and102outputs saved.',
                           'Original public-parameter verifier stopped before old receipt; incorrect SDK roundtrip prediction of host cache at Color.083.',
                           'Read-only audit found all408publicword observations match requested; public JUCE cache source confirms semantics.',
                           'Root authorized this separately frozen public-metadata correction, preserving both failures and every existing output.',
                           'Second adapter/provenance/diff/old outputs pinned before any new-arm64/new-x86_64 output.'],
        'no_reference_or_old_rerender': True, 'no_DSP_or_scoring_or_acceptance_gate_change': True})
    paths = [Path(__file__), OUT / 'SECOND-VERIFIER-FAILURE.json',
             OUT / 'host-cache-metadata-serialization.patch', OUT / 'PUBLIC-JUCE-HOST-CACHE-PROVENANCE.json',
             OUT / 'CONTINUATION2-CHRONOLOGY-BEFORE.json', OUT / 'RENDER-old-arm64-ATTEMPT.json',
             OUT / 'RENDER-reference.json', OUT / 'PRIMARY-DRIVER-FAILURE.json', source, JUCE / 'LICENSE.md']
    paths += [destination for _, destination in copies]
    paths += [Path(run['log']) for run in runs]
    paths += [path for path in sorted((OUT / 'renders/old-arm64').rglob('*')) if path.is_file()]
    dump_new(OUT / 'CONTINUATION2-FROZEN-BEFORE.json', {
        'status': 'SECOND_METADATA_ONLY_ADAPTER_FROZEN_BEFORE_ANY_NEW_PRODUCT_ACTUAL_AUDIO',
        'adapter_sha256': sha(Path(__file__)), 'first_adapter_sha256': FIRST_SHA, 'first_lock_sha256': FIRST_LOCK_SHA,
        'single_additional_runtime_change': {'old': OLD_EXPRESSION, 'new': NEW_EXPRESSION},
        'preserves_first_peak_metadata_word_correction': True,
        'all_previous_sources_locks_failures_and_existing_audio_preserved': True,
        'no_DSP_parameter_or_scoring_or_acceptance_change': True,
        'files': {str(path): sha(path) for path in paths}})
    check()
    print(json.dumps({'second_continuation_lock_sha256': sha(OUT / 'CONTINUATION2-FROZEN-BEFORE.json'),
                      'adapter_sha256': sha(Path(__file__)), 'old_outputs_reused': 102, 'additional_audio_generated': False}), flush=True)


def adopt_old():
    module = check()
    frozen = module.check_driver()
    module.verify_native()
    module.verify_role('reference')
    assert not (OUT / 'RENDER-old-arm64.json').exists()
    assert not (OUT / 'renders/new-arm64').exists() and not (OUT / 'renders/new-x86_64').exists()
    runs = read(OUT / 'RENDER-old-arm64-ATTEMPT.json')['runs']
    metadata = []
    for job in module.jobs():
        for case in read(job['fatstack_plan'])['cases']:
            metadata.append(module.verify_manifest('old-arm64', job, case, frozen))
    assert len(metadata) == 30
    destination = OUT / 'renders/old-arm64'
    files = {str(path): sha(path) for path in sorted(destination.rglob('*')) if path.is_file()}
    files.update({run['log']: run['log_sha256'] for run in runs})
    module.dump_new(OUT / 'RENDER-old-arm64.json', {
        'status': 'EXISTING102_OLD_OUTPUTS_ADOPTED_AFTER_PUBLIC_HOST_CACHE_METADATA_CORRECTION',
        'role': 'old-arm64', 'outputs': 102, 'original_freeze_sha256': module.FROZEN_SHA,
        'driver_lock_sha256': first_adapter().DRIVER_LOCK_SHA,
        'native_predictions_lock_sha256': first_adapter().NATIVE_LOCK_SHA,
        'runs': runs, 'metadata_checks': metadata, 'files': files,
        'reconstructed_from_existing_successful_jobs_no_rerender': True,
        'second_verifier_failure_sha256': sha(OUT / 'SECOND-VERIFIER-FAILURE.json'),
        'second_continuation_lock_sha256': sha(OUT / 'CONTINUATION2-FROZEN-BEFORE.json'),
        'metadata_only_change': {'old': OLD_EXPRESSION, 'new': NEW_EXPRESSION}})
    module.verify_role('old-arm64')
    check()
    print(json.dumps({'adopted_old_outputs': 102, 'old_receipt_sha256': sha(OUT / 'RENDER-old-arm64.json'),
                      'additional_audio_generated': False}), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['freeze', 'adopt-old', 'render', 'analyze'])
    parser.add_argument('--role', choices=['new-arm64', 'new-x86_64'])
    arguments = parser.parse_args()
    if arguments.stage == 'freeze':
        assert arguments.role is None
        freeze()
    elif arguments.stage == 'adopt-old':
        assert arguments.role is None
        adopt_old()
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
        paths = [OUT / name for name in ['DRIVER-FROZEN-BEFORE.json', 'CONTINUATION-FROZEN-BEFORE.json',
                 'CONTINUATION2-FROZEN-BEFORE.json', 'PRIMARY-DRIVER-FAILURE.json', 'SECOND-VERIFIER-FAILURE.json',
                 'RENDER-reference.json', 'RENDER-old-arm64.json', 'RENDER-new-arm64.json', 'RENDER-new-x86_64.json',
                 'RESULTS.json', 'FROZEN-AFTER.json']]
        dump_new(OUT / 'CONTINUATION2-AFTER.json', {
            'all_original_dependencies_and_existing_reference_old_outputs_unchanged': True,
            'both_original_frozen_verifier_failures_retained': True,
            'only_runtime_changes': ['Exact float32 peak metadata word check', 'Exact requested public host cache normalized word check'],
            'all_DSP_audio_parameters_raw_scoring_and_acceptance_gates_unchanged': True,
            'files': {str(path): sha(path) for path in paths}})


if __name__ == '__main__':
    main()
