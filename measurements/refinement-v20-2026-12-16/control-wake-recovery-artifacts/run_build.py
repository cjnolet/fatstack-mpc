#!/usr/bin/env python3
"""Root-gated configure/compile only; never hosts or renders a plugin."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess

ROOT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(name):
    return json.loads((ROOT / name).read_text())


def verify_sources():
    lock = read('SOURCE-LOCK.json')
    for path, digest in lock['files'].items():
        assert sha(path) == digest, path
    for item in read('SNAPSHOT.json')['files']:
        assert sha(item['destination']) == item['sha256'], item['destination']
        assert sha(item['origin']) == item['origin_sha256'], item['origin']
    for path, digest in read('PRESERVED-RUNTIME.json')['files'].items():
        assert sha(path) == digest, path
    dependencies = read('DEPENDENCIES.json')
    for field in ['JUCE_files_hashed_not_copied', 'toolchain_files_hashed_no_execution']:
        for path, digest in dependencies[field].items():
            assert sha(path) == digest, path
    for path, digest in read('ACCEPTED-BUILD-METADATA.json')['metadata_files'].items():
        assert sha(path) == digest, path


def check_configured_flags():
    expected = read('ACCEPTED-BUILD-METADATA.json')['accepted_generated_compile_flags']
    actual = {}
    path = ROOT / 'build-mac/CMakeFiles/FATSTACK.dir/flags.make'
    for line in path.read_text().splitlines():
        if line.startswith(('CXX_FLAGS =', 'C_FLAGS =')):
            key, value = line.split(' = ', 1)
            actual[key] = value
    assert actual == expected, {'actual': actual, 'expected': expected}


def main(stage):
    freeze = read('SOURCE-FROZEN.json')
    assert freeze['source_lock_sha256'] == sha(ROOT / 'SOURCE-LOCK.json')
    assert freeze['independent_source_review_passed'] is True
    go_name = 'ROOT-GO-' + stage + '.json'
    go = read(go_name)
    assert go['stage'] == stage
    assert go['source_freeze_sha256'] == sha(ROOT / 'SOURCE-FROZEN.json')
    assert go['build_commands_sha256'] == sha(ROOT / 'BUILD-COMMANDS.json')
    assert go['no_plugin_load_render_or_reference_execution_authorized'] is True
    assert go['build_tool_helpers_authorized'] is True
    verify_sources()
    commands = read('BUILD-COMMANDS.json')
    command = commands['commands'][stage]
    if stage == 'configure':
        assert not (ROOT / 'build-mac').exists()
    elif stage == 'vst3':
        configure = read('RECEIPT-configure.json')
        assert configure['returncode'] == 0 and configure['all_source_pins_unchanged'] is True
        assert not (Path(commands['expected_VST3_bundle']) / 'Contents/MacOS/Fatstack').exists()
        check_configured_flags()
    else:
        assert stage == 'native' and not Path(commands['expected_native_library']).exists()
    log_path = ROOT / ('build-' + stage + '.log')
    receipt_path = ROOT / ('RECEIPT-' + stage + '.json')
    assert not receipt_path.exists()
    with log_path.open('x') as stream:
        result = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
    verify_sources()
    if result.returncode == 0 and stage in ['configure', 'vst3']:
        check_configured_flags()
    artifacts = {}
    if stage == 'vst3':
        bundle = Path(commands['expected_VST3_bundle'])
        artifacts = {str(p): sha(p) for p in sorted(bundle.rglob('*')) if p.is_file()}
    elif stage == 'native':
        library = Path(commands['expected_native_library'])
        if library.exists():
            artifacts[str(library)] = sha(library)
    receipt = dict(stage=stage, source_freeze_sha256=sha(ROOT / 'SOURCE-FROZEN.json'),
                   root_GO_sha256=sha(ROOT / go_name), command=command,
                   returncode=result.returncode, log_path=str(log_path),
                   log_sha256=sha(log_path), artifact_files=artifacts,
                   all_source_pins_unchanged=True,
                   no_plugin_load_render_or_reference_execution=True)
    with receipt_path.open('x') as stream:
        json.dump(receipt, stream, indent=2, sort_keys=True)
        stream.write('\n')
    assert result.returncode == 0, 'Failure retained; no retry or alternate source authorized.'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['configure', 'vst3', 'native'])
    main(parser.parse_args().stage)
