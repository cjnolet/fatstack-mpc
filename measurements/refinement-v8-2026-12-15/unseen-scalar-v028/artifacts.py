#!/usr/bin/env python3
"""Finalize candidate signing after JUCE metadata, without processing audio."""
import hashlib
import json
from pathlib import Path
import plistlib
import re
import subprocess

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PROJECT = OUT.parent / 'scalar-candidate/project'
BUNDLE = PROJECT / 'build-mac/FATSTACK_artefacts/Release/VST3/FATSTACK.vst3'
OLD = ROOT / 'dist/0.2.7/FATSTACK.vst3'
SOURCE = PROJECT / 'plugins/Fatstack/src/Fatstack.cpp'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def files(folder):
    return {str(p.relative_to(folder)): sha(p) for p in sorted(folder.rglob('*')) if p.is_file()}


def main():
    assert not (OUT / 'ARTIFACT-LOCK.json').exists()
    assert sha(SOURCE) == '6bd2c88957a42fce6d155fd3069ef574a9cfae05f980886b9f2de4dbe5c138cd'
    source_text = SOURCE.read_text()
    assert source_text.count('info.version = 208;') == 1
    selected = source_text.replace('info.version = 208;', 'info.version = 207;')
    assert hashlib.sha256(selected.encode()).hexdigest() == '85e1f00f6324dedfb102a526fba66e20ba0af4d209dd8bc8e95a0043002b3408'
    parent = json.loads((PROJECT.parent / 'SOURCE-FROZEN-BEFORE-BUILD.json').read_text())
    assert all(sha(PROJECT.parent / p) == h for p, h in parent['files'].items())
    info = plistlib.loads((BUNDLE / 'Contents/Info.plist').read_bytes())
    assert info['CFBundleShortVersionString'] == info['CFBundleVersion'] == '0.2.8'
    module_path = BUNDLE / 'Contents/Resources/moduleinfo.json'
    raw_module = module_path.read_text()
    # JUCE's generated module metadata permits trailing commas. Normalize only
    # this read-only parse; keep its on-disk bytes exactly as generated.
    module = json.loads(re.sub(r',\s*([}\]])', r'\1', raw_module))
    assert module['Name'] == 'FATSTACK' and module['Version'] == '0.2.8'
    assert len(module['Classes']) == 2 and all(x['Version'] == '0.2.8' for x in module['Classes'])
    before = files(BUNDLE)
    verify_before = subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', '--verbose=2', str(BUNDLE)], text=True, capture_output=True)
    dump(OUT / 'ARTIFACT-PRE-SIGN.json', {
        'scope': 'Before authorized ad-hoc re-sign after final JUCE moduleinfo; no audio processing.',
        'candidate_source_sha256': sha(SOURCE), 'selected_source_metadata_only_verified': True,
        'moduleinfo_sha256': sha(module_path), 'bundle_files': before,
        'initial_signature_check': {'returncode': verify_before.returncode, 'stdout': verify_before.stdout, 'stderr': verify_before.stderr},
        'metadata_parse_note': 'JUCE trailing commas normalized for read-only JSON parsing only.'})
    command = ['/usr/bin/codesign', '--force', '--deep', '--sign', '-', str(BUNDLE)]
    signed = subprocess.run(command, text=True, capture_output=True)
    (OUT / 'codesign.log').write_text(signed.stdout + signed.stderr)
    signed.check_returncode()
    commands = [
        ['/usr/bin/codesign', '--verify', '--deep', '--strict', '--verbose=2', str(BUNDLE)],
        ['/usr/bin/codesign', '-d', '--verbose=4', str(BUNDLE)],
        ['/usr/bin/lipo', '-archs', str(BUNDLE / 'Contents/MacOS/FATSTACK')],
        ['/usr/bin/codesign', '--verify', '--deep', '--strict', '--verbose=2', str(OLD)],
    ]
    checks = []
    for cmd in commands:
        result = subprocess.run(cmd, text=True, capture_output=True)
        checks.append({'command': cmd, 'returncode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
        result.check_returncode()
    after = files(BUNDLE)
    changed = [name for name in sorted(set(before) | set(after)) if before.get(name) != after.get(name)]
    assert set(changed) <= {'Contents/MacOS/FATSTACK', 'Contents/_CodeSignature/CodeResources'}
    assert sha(module_path) == before['Contents/Resources/moduleinfo.json']
    assert set(checks[2]['stdout'].split()) == {'arm64', 'x86_64'}
    assert sha(OLD / 'Contents/MacOS/FATSTACK') == '56b19f3d84766a15e8809a541e651f0acbbf3c98674226fd660adcd4adb6ad12'
    dump(OUT / 'ARTIFACT-LOCK.json', {
        'status': 'FINAL_METADATA_THEN_SIGNED_BEFORE_ANY_AUDIO', 'new_bundle': str(BUNDLE), 'old_bundle': str(OLD),
        'new_binary_sha256': sha(BUNDLE / 'Contents/MacOS/FATSTACK'), 'old_binary_sha256': sha(OLD / 'Contents/MacOS/FATSTACK'),
        'candidate_source_sha256': sha(SOURCE), 'selected_metadata_only_delta': True,
        'candidate_bundle_files': after, 'old_bundle_files': files(OLD), 'signed_changed_paths_only': changed,
        'moduleinfo_sha256': sha(module_path), 'signature_and_architecture_checks': checks,
        'sign_command': command, 'no_source_changes_or_audio_outputs': True})
    print(json.dumps({'status': 'SIGNED_AND_VERIFIED', 'new_binary_sha256': sha(BUNDLE / 'Contents/MacOS/FATSTACK'),
                      'changed_only_signature_paths': changed}, indent=2))


if __name__ == '__main__':
    main()
