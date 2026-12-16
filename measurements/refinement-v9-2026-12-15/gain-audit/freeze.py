#!/usr/bin/env python3
"""Freeze sources, control hypotheses, inputs and instruments; generate no outputs."""
import json
from pathlib import Path
import subprocess
import sys
from driver import OUT, dump_new, inventory, jobs, records, sha


def main():
    assert not (OUT / 'FROZEN-BEFORE.json').exists() and not (OUT / 'renders').exists()
    root = OUT.parents[2]
    prior = root / 'measurements/refinement-v8-2026-12-15'
    old = json.loads((prior / 'high-color-silent-first/FROZEN-BEFORE.json').read_text())
    host = Path(old['host'])
    native = Path(old['native_predictor'])
    baseline = Path(old['baseline_bundle'])
    reference = Path(old['reference_bundle'])
    candidate_root = OUT.parent / 'gain-range-candidate'
    candidate = candidate_root / 'project/build-mac/FATSTACK_artefacts/Release/VST3/Fatstack.vst3'
    native209 = candidate_root / 'native209-build/render.dylib'
    assert sha(host) == '245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341'
    assert sha(native) == 'b509783af4af610e743fcaec09a0bff2bc991b5742fcf1757f3063668de4e68d'
    assert sha(baseline / 'Contents/MacOS/Fatstack') == 'df6f508434886dcbaa11a92db2eac346a37654fafc90c882f152806a084d8c56'
    assert sha(reference / 'Contents/MacOS/SausageFattener') == '0d71d09dc70f47df0932d73c9d23a4ca288f9b08789ffede5262801e6dadc93f'
    native_source = native.parent / 'model.cpp'
    assert sha(native_source) == '3f53c1836f6db809ad06b54a6d879a044a6ec0235cca815382773bee091ae3e1'
    assert sha(candidate / 'Contents/MacOS/Fatstack') == 'c26ab51002dd778a214003dc5a8d845ebe8e715b4fab93e15d2c877992fa953c'
    assert sha(native209) == '965f0f399e36c6ad15b4e6feb9eb5eb7fc14920bee74bca0af7774bed2f9d1b7'
    assert sha(native209.parent / 'model.cpp') == '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
    records()
    paths = [p for p in OUT.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    files = {str(p): sha(p) for p in sorted(paths)}
    files.update(inventory(baseline))
    files.update(inventory(reference))
    files.update(inventory(candidate))
    for folder in [native.parent, prior / 'unity-candidate/project/desktop',
                   native209.parent, candidate_root / 'project/desktop']:
        files.update(inventory(folder))
    for filename in [host, prior / 'unity-candidate/project/plugins/Fatstack/src/Fatstack.cpp',
                     prior / 'high-color-silent-first/driver.py',
                     prior / 'unseen-unity-v028/driver.py', prior / 'unseen-unity-v028/native-bridge.cpp',
                     prior / 'unseen-unity-v028/ENVIRONMENT.json']:
        files[str(filename)] = sha(filename)
    for filename in [candidate_root / name for name in ['SOURCE-FROZEN-BEFORE-BUILD.json',
                     'NATIVE-BUILD-FROZEN-BEFORE.json', 'NATIVE-BUILD.json', 'BUILD-CHECKS.json', 'H1.patch']]:
        files[str(filename)] = sha(filename)
    compiler = Path(subprocess.check_output(['/usr/bin/xcrun', '--find', 'clang++'], text=True).strip()).resolve()
    python = Path(sys.executable).resolve()
    for filename in [compiler, python]:
        files[str(filename)] = sha(filename)
    dump_new(OUT / 'FROZEN-BEFORE.json', {
        'status': 'STOP_FOR_ROOT_REVIEW_BEFORE_ANY_NATIVE_OR_ACTUAL_OUTPUT',
        'host': str(host), 'reference_bundle': str(reference), 'baseline_bundle': str(baseline),
        'native_predictor': str(native), 'baseline_binary_sha256': old['baseline_binary_sha256'],
        'candidate_bundle': str(candidate), 'candidate_binary_sha256': sha(candidate / 'Contents/MacOS/Fatstack'),
        'native209_predictor': str(native209), 'native209_predictor_sha256': sha(native209),
        'raw209_source_sha256': sha(native209.parent / 'model.cpp'),
        'native_predictor_sha256': old['native_predictor_sha256'],
        'raw208_source_sha256': sha(native_source), 'expected_metadata': old['expected_metadata'] | {
            role: {'plugin_name': 'Fatstack', 'plugin_version': '0.2.9'}
            for role in ['candidate-arm64', 'candidate-x86_64']},
        'actual_outputs': 64, 'native_outputs': 32, 'files': files,
        'current_compiler': str(compiler), 'current_compiler_sha256': sha(compiler),
        'python_executable': str(python), 'python_executable_sha256': sha(python),
        'no_model_or_plugin_audio_yet': True,
        'driver_lineage': 'v8high-color-silent-first and unseen-unity-v028:9argumentintstatus nativeABI, exactpublichost-cache parameter words, exactfloat32peakmetadata.'})
    print('Freeze:', sha(OUT / 'FROZEN-BEFORE.json'))
    print('Frozen files:', len(files), 'jobs:', len(jobs()), 'conditions per role:', len(records()))
    print('No native or plugin output generated. Stop for review.')


if __name__ == '__main__':
    main()
