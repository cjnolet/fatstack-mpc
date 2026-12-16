#!/usr/bin/env python3
"""Prepare final artifact binding/freeze only after root approves the criteria."""
import subprocess
import sys
from pathlib import Path
import driver as d


def main():
    out = d.OUT
    assert not (out / 'FROZEN-BEFORE.json').exists() and not (out / 'renders').exists()
    assert (out / 'ROOT-CRITERIA-APPROVAL.json').exists(), 'Hold freeze until root reviews driver/criteria.'
    approval = d.read(out / 'ROOT-CRITERIA-APPROVAL.json')
    d.verify_files(approval['files'])
    assert approval['criteria_before_sha256'] == d.sha(out / 'CRITERIA-BEFORE.json')
    root = out.parents[2]
    v8 = root / 'measurements/refinement-v8-2026-12-15'
    h1root, h2root = out.parent / 'gain-range-candidate', out.parent / 'gain-parameter-candidate'
    bindings = {
        'host': str(root / 'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'),
        'reference_bundle': '/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3',
        'h1_bundle': str(h1root / 'project/build-mac/FATSTACK_artefacts/Release/VST3/Fatstack.vst3'),
        'h2_bundle': str(h2root / 'project/build-mac/FATSTACK_artefacts/Release/VST3/Fatstack.vst3'),
        'native_h1': str(h1root / 'native209-build/render.dylib'),
        'native_h2': str(h2root / 'native209-build/render.dylib')}
    pins = {
        bindings['host']: '245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341',
        str(Path(bindings['reference_bundle']) / 'Contents/MacOS/SausageFattener'): '0d71d09dc70f47df0932d73c9d23a4ca288f9b08789ffede5262801e6dadc93f',
        str(Path(bindings['h1_bundle']) / 'Contents/MacOS/Fatstack'): 'c26ab51002dd778a214003dc5a8d845ebe8e715b4fab93e15d2c877992fa953c',
        str(Path(bindings['h2_bundle']) / 'Contents/MacOS/Fatstack'): '60dca9648164b7601dc1b03803ab8b590214eafc6c70cbbbcbbd2c8afd071eaa',
        bindings['native_h1']: '965f0f399e36c6ad15b4e6feb9eb5eb7fc14920bee74bca0af7774bed2f9d1b7',
        bindings['native_h2']: '4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc',
        str(h2root / 'ARTIFACT-LOCK.json'): '3bccc5455fb0e5addfdfce7b0977a25779e6578ad952fe6056abbfca93542d00',
        str(h2root / 'SOURCE-FROZEN-BEFORE-BUILD.json'): '7a81585f83d796c61267168172b2b60fe9ef67eefdceb3008765d3d5ecc86af0'}
    for filename in [h1root / 'native209-build/model.cpp', h2root / 'native209-build/model.cpp',
                     h1root / 'project/plugins/Fatstack/src/Fatstack.cpp', h2root / 'project/plugins/Fatstack/src/Fatstack.cpp']:
        pins[str(filename)] = '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
    pins[str(h2root / 'native209-build/FloatGainMapping.h')] = '04ab6e7f012c8677919fbc17dac1b23def030954ed98313dda9c5cd18d37a54c'
    pins[str(h2root / 'project/desktop/PluginProcessor.cpp')] = '6cf6cec2f32e39aac59e4e125699416a0bbf02c18512730a2cf57688b92ad5c0'
    d.verify_files(pins)
    d.records()
    known = out.parent / 'gain-inverse-known64'
    assert d.read(known / 'RESULTS.json')['all_gates_pass'] is True
    assert d.sha(known / 'RESULTS.json') == 'c7d1643edf6eb5df04fafb74623ad2a411f5a9a5602341cf7a18a8d64cc84cb4'
    files = d.inventory(out) | pins | approval['files']
    for filename in [known / name for name in ['FROZEN-BEFORE.json', 'RESULTS.json',
                     'PREDICTIONS-FROZEN.json', 'CHECKPOINT-MANIFEST.json']]:
        files[str(filename)] = d.sha(filename)
    for folder in [Path(bindings[k]) for k in ['reference_bundle', 'h1_bundle', 'h2_bundle']]:
        files |= d.inventory(folder)
    for folder in [h1root / 'native209-build', h2root / 'native209-build',
                   h1root / 'project/desktop', h2root / 'project/desktop']:
        files |= d.inventory(folder)
    for filename in [h1root / 'SOURCE-FROZEN-BEFORE-BUILD.json',
                     h1root / 'NATIVE-BUILD.json', h2root / 'NATIVE-BUILD.json',
                     root / 'desktop/OfflineRender.cpp']:
        if filename.exists():
            files[str(filename)] = d.sha(filename)
    compiler = Path(subprocess.check_output(['/usr/bin/xcrun', '--find', 'clang++'], text=True).strip()).resolve()
    python = Path(sys.executable).resolve()
    for filename in [compiler, python]:
        files[str(filename)] = d.sha(filename)
    d.dump_new(out / 'FROZEN-BEFORE.json', {
        'status': 'STOP_FOR_ROOT_FINAL_REVIEW_BEFORE_ANY_FRESH_NATIVE_OR_ACTUAL_AUDIO',
        'bindings': bindings, 'files': files, 'actual_outputs': 168, 'native_outputs': 84,
        'raw_h1_h2_source_sha256': '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b',
        'h2_helper_sha256': '04ab6e7f012c8677919fbc17dac1b23def030954ed98313dda9c5cd18d37a54c',
        'h2_adapter_sha256': '6cf6cec2f32e39aac59e4e125699416a0bbf02c18512730a2cf57688b92ad5c0',
        'compiler': str(compiler), 'compiler_sha256': d.sha(compiler),
        'python': str(python), 'python_sha256': d.sha(python),
        'selection_receipt_sha256': d.sha(out / 'PARAMETER-SELECTION.json'),
        'no_fresh_audio_outputs_yet': True, 'closed64_unchanged_and_separate': True})
    print('Fresh freeze:', d.sha(out / 'FROZEN-BEFORE.json'), 'files:', len(files))


if __name__ == '__main__':
    main()
