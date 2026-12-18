#!/usr/bin/env python3
"""Audit Fatstack's built MPC payload and release archives without a device."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]

def sha(data):
    return hashlib.sha256(data).hexdigest()

def audit(build, archives, catalog_tools, validation):
    project = ROOT / 'mpc-skin/plugins/Fatstack'
    source_metadata = json.loads((project / 'plugin.json').read_text())
    metadata = json.loads((build / 'plugin.json').read_text())
    assert metadata == source_metadata, 'Built metadata differs from source'
    assert (metadata['name'], metadata['manufacturer'], metadata['uid'], metadata['version']) == ('Fatstack', 'FreqHeads', 'CnFs', '1.0.0')
    params = json.loads((build.parent / 'params.json').read_text())
    assert params['version'] == 1000 and len(params['params']) == 17 and params['numPrograms'] == 7
    core = json.loads((validation / 'core-checks/results.json').read_text())
    hosts = json.loads((validation / 'host-checks-matched/results.json').read_text())
    assert core['status'] == hosts['status'] == 'PASS'
    assert not core['source_changed_during_checks']
    for name, digest in core['source_files_sha256'].items():
        assert sha((ROOT / name).read_bytes()) == digest, name
    assert len(hosts['checks']) == 20 and all(c['returncode'] == 0 for c in hosts['checks'])
    required = {p.relative_to(project / 'skins').as_posix(): p.read_bytes() for p in (project / 'skins').rglob('*') if p.is_file()}
    assert required == {p.relative_to(build / 'Plugin Skins').as_posix(): p.read_bytes() for p in (build / 'Plugin Skins').rglob('*') if p.is_file()}
    dimensions = {}
    for name, data in required.items():
        if name.endswith('.png'):
            assert data.startswith(b'\x89PNG\r\n\x1a\n')
            width, height = struct.unpack('>II', data[16:24])
            assert max(width, height) < 16384, name
            dimensions[name] = [width, height]
    notices = {p.name: p.read_bytes() for p in (project / 'Content').iterdir() if p.is_file()}
    assert notices['LICENSE.txt'] == (ROOT / 'LICENSE').read_bytes()
    assert 'MIT License' in notices['LICENSE.txt'].decode()
    packages = {}
    for archive in sorted(archives):
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None
            names = [n for n in z.namelist() if not n.endswith('/')]
            assert all(not n.startswith('/') and '..' not in n.split('/') for n in names)
            for folder, files in [('Plugin Skins', required), ('Content', notices)]:
                for name, data in files.items():
                    matches = [n for n in names if n.endswith('/' + folder + '/' + name)]
                    assert len(matches) == 1 and z.read(matches[0]) == data, (archive.name, name)
            arches = ['arm32'] if archive.name.endswith('armv7.zip') else ['arm64'] if archive.name.endswith('aarch64.zip') else ['arm32', 'arm64']
            for arch in arches:
                suffix = '/VST/fatstack-' + arch + '.so'
                matches = [n for n in names if n.endswith(suffix)]
                assert len(matches) == 1 and z.read(matches[0]) == (build / suffix[1:]).read_bytes()
        checker = None
        if archive.name.endswith(('armv7.zip', 'aarch64.zip')):
            command = [sys.executable, str(catalog_tools / 'catalog_check.py'), str(archive), '--catalog', '--require-portable', '--expect-id', 'fatstack', '--expect-repo', 'cjnolet/fatstack-mpc']
            checked = subprocess.run(command, capture_output=True, text=True, check=True)
            checker = (checked.stdout + checked.stderr).strip()
            assert checker == 'OK: fatstack 1.0.0 (0 warnings)', checker
        packages[archive.name] = {'sha256': sha(archive.read_bytes()), 'bytes': archive.stat().st_size, 'catalog_check': checker}
    assert len(packages) == 4
    source_files = ['CMakeLists.txt', 'desktop/CMakeLists.txt', 'plugins/Fatstack/plugin.json', 'plugins/Fatstack/src/Fatstack.cpp', 'mpc-skin/CORE-SYNC.json', 'mpc-skin/build_skin.py', 'mpc-skin/tests/skin_regressions.py', 'mpc-skin/tests/preset_host.cpp', 'mpc-skin/plugins/Fatstack/plugin.json', 'mpc-skin/skin-preview.png', 'tested.json', 'tools/verify_release_candidate.py']
    source_files += [str(p.relative_to(ROOT)) for p in sorted((project / 'src').iterdir()) if p.is_file()]
    source_files += [str(p.relative_to(ROOT)) for p in sorted((project / 'skins').iterdir()) if p.is_file()]
    return {'status': 'PASS', 'version': '1.0.0', 'plugin': 'Fatstack', 'manufacturer': 'FreqHeads', 'uid': 'CnFs', 'parameter_count': 17, 'factory_program_count': 7, 'default_oversampling': '1x', 'factory_oversampling': '1x for all seven', 'source_files_sha256': {name: sha((ROOT / name).read_bytes()) for name in source_files}, 'skin_dimensions': dimensions, 'packages': packages, 'core_checks': [c['test'] for c in core['checks']], 'host_checks': [c['name'] for c in hosts['checks']], 'compiler_comparison': 'Initial SDK-Zig versus strict-Clang exact-audio comparison failed; matched strict-Clang current/main and sanitizer comparisons passed. Cross-compiler bitwise equality is not claimed.', 'hardware': {'status': 'Gen2 verified: user-reported functional test', 'record': json.loads((ROOT / 'tested.json').read_text())[0], 'scope': 'UI fit, 1x defaults, audio/controls, presets, both popups, Q-Links, save/reload; exact installed package read-back verified'}, 'publication': 'Stable 1.0.0 publication authorized; Gen1 unverified.'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, required=True)
    parser.add_argument('--archives', type=Path, nargs='+', required=True)
    parser.add_argument('--catalog-tools', type=Path, required=True)
    parser.add_argument('--validation', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.build, args.archives, args.catalog_tools, args.validation)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS: four archive payloads, source fingerprints, build metadata, textures and catalog checks')

if __name__ == '__main__':
    main()
