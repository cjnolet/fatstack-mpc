#!/usr/bin/env python3
"""Read-only release checks; write only this integration's final result record."""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import zipfile

HERE = Path(__file__).resolve().parent
SKIN = HERE.parent
REPO = SKIN.parent
PROJECT = SKIN / 'plugins/Fatstack'
BUILT = PROJECT / 'build/Corey Nolet - VST - FATSTACK'
CANONICAL_SHA = 'ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def obj(path):
    return json.loads(path.read_text())


def main():
    frozen = obj(HERE / 'FROZEN-BEFORE.json')
    for name, expected in frozen['immutable_UI_tests_and_generator_sha256'].items():
        assert sha(REPO / name) == expected, name
    wrapper = (PROJECT / 'src/Fatstack.cpp').read_bytes()
    baseline = (HERE / 'baseline-v0213/Fatstack.cpp').read_bytes()
    assert hashlib.sha256(baseline).hexdigest() == frozen['baseline_wrapper_sha256']
    assert wrapper.count(b'info.version = 214;') == 1
    assert wrapper.replace(b'info.version = 214;', b'info.version = 213;') == baseline
    assert sha(REPO / 'plugins/Fatstack/src/Fatstack.cpp') == CANONICAL_SHA
    sync = obj(SKIN / 'CORE-SYNC.json')
    assert sync['canonical_info_version'] == 207 and sync['canonical_source_sha256'] == CANONICAL_SHA
    for name, expected in sync['generated_files_sha256'].items():
        assert sha(SKIN / name) == expected, name
    spec = importlib.util.spec_from_file_location('verify_ui14_sync', SKIN / 'sync_core.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.synchronize(check=True)

    reports = {name: obj(HERE / name / 'results.json') for name in ('core-checks', 'plugin-hosts')}
    for name, report in reports.items():
        assert report['status'] == 'PASS' and not report['source_changed_during_checks'], name
        base = REPO if name == 'core-checks' else SKIN
        assert all(sha(base / p) == value for p, value in report['source_files_sha256'].items()), name
    assert len(reports['core-checks']['checks']) == 6
    assert len(reports['plugin-hosts']['checks']) == 17
    native = PROJECT / 'build/native/fatstack.dylib'
    assert sha(native) == reports['plugin-hosts']['built_native_sha256']
    for name in ('meter-idle-host-and-exact-audio', 'meter-idle-host-sanitized'):
        text = (HERE / 'plugin-hosts' / (name + '.log')).read_text()
        assert '54 long-silence/stopped-process/resume recoveries' in text
        assert '11624580 exact frozen-baseline audio samples' in text
    assert '19 passed, 0 warnings, 0 failures' in (HERE / 'plugin-hosts/meter-aware-host.log').read_text()
    assert '84 factory/reselection changes preserve Output at six levels (-24..+12 dB)' in (HERE / 'plugin-hosts/preset-host-native.log').read_text()
    assert 'PASS 42 ' in (HERE / 'core-checks/meter_clipping.log').read_text()
    assert 'PASS 54 Auto Gain bypass comparisons' in (HERE / 'core-checks/autogain.log').read_text()

    control = obj(HERE / 'output12-audio-control/CONTROL.json')
    control_dir = HERE / 'output12-audio-control/src'
    assert control['parent_wrapper_sha256'] == '7f8097d2d1dbfc59e19ba2b83fdebfc4aaa6ee2587701489cbab3abf49bb4bc0'
    assert all(sha(control_dir / p) == expected for p, expected in control['sources_sha256'].items())
    assert sha(HERE / 'output12-audio-control/fatstack-v0210-core207.dylib') == control['binary_sha256']
    assert reports['plugin-hosts']['audio_baseline_sha256'] == control['binary_sha256']
    assert reports['plugin-hosts']['legacy_binary_sha256']['meter_baseline'] == '1ed9f661eda645599a1402d09b31a029b245a01ef64b33ebed6e6120c68b163e'

    source_assets = {p.name: sha(p) for p in (PROJECT / 'skins').iterdir() if p.is_file()}
    built_assets = {p.name: sha(p) for p in (BUILT / 'Plugin Skins').iterdir() if p.is_file()}
    assert source_assets == built_assets and len(source_assets) == 16
    notices = ('LICENSE.txt', 'THIRD_PARTY_NOTICES.txt', 'MPC-SDK-LICENSE.txt', 'OPENMPC-TOOLS-LICENSE.txt')
    assert (PROJECT / 'Content/LICENSE.txt').read_bytes() == (REPO / 'LICENSE').read_bytes()
    assert 'MIT License' in (REPO / 'LICENSE').read_text()
    for name in notices:
        assert (BUILT / 'Content' / name).read_bytes() == (PROJECT / 'Content' / name).read_bytes()
    for arch, machine, elf_class in (('arm32', 40, 1), ('arm64', 183, 2)):
        binary = (BUILT / 'VST' / ('fatstack-' + arch + '.so')).read_bytes()
        assert binary[:4] == b'\x7fELF' and binary[4] == elf_class and binary[5] == 1
        assert struct.unpack_from('<H', binary, 18)[0] == machine
    for name in ('name', 'manufacturer', 'uid'):
        assert obj(BUILT / 'plugin.json')[name] == obj(PROJECT / 'plugin.json')[name]
    assert obj(PROJECT / 'plugin.json')['version'] == obj(BUILT / 'plugin.json')['version'] == '0.2.14'

    packages = {}
    paths = [SKIN / 'dist/fatstack-0.2.14-mpc.zip', *sorted((SKIN / 'dist/openmpc-0.2.14').glob('*.zip'))]
    assert len(paths) == 4
    for path in paths:
        with zipfile.ZipFile(path) as archive:
            assert archive.testzip() is None, path
            names = archive.namelist()
            assert len(names) == len(set(names))
            def one(suffix):
                matches = [n for n in names if n == suffix or n.endswith('/' + suffix)]
                assert len(matches) == 1, (path.name, suffix, matches)
                return matches[0]
            for name, expected in source_assets.items():
                assert hashlib.sha256(archive.read(one('Plugin Skins/' + name))).hexdigest() == expected
            for name in notices:
                assert archive.read(one('Content/' + name)) == (PROJECT / 'Content' / name).read_bytes()
            arches = ('arm32', 'arm64') if path.name.endswith(('mpc-sdk.zip', '0.2.14-mpc.zip')) else (('arm32',) if 'armv7' in path.name else ('arm64',))
            for arch in arches:
                matches = [n for n in names if n.endswith('/VST/fatstack-' + arch + '.so')]
                if not matches:
                    matches = [n for n in names if n == 'plugin.so' or n.endswith('/plugin.so')]
                assert len(matches) == 1, (path.name, arch)
                assert archive.read(matches[0]) == (BUILT / 'VST' / ('fatstack-' + arch + '.so')).read_bytes()
            plugin_meta = json.loads(archive.read(one('plugin.json')))
            assert plugin_meta['version'] == '0.2.14'
            expected_uid = '0x436e4673' if 'openmpc' in str(path) else 'CnFs'
            assert plugin_meta['uid'] == expected_uid
            if 'openmpc' in str(path):
                release_paths = [n for n in names if n == 'mpc-plugin.json' or n.endswith('/mpc-plugin.json')]
                assert len(release_paths) == (1 if path.name.endswith('mpc-sdk.zip') else 2)
                release_metas = [json.loads(archive.read(n)) for n in release_paths]
                release_meta = release_metas[0]
                assert all(meta == release_meta for meta in release_metas)
                assert release_meta['version'] == '0.2.14' and release_meta['license'] == 'MIT'
                assert release_meta['source_repo'] == 'cjnolet/fatstack-mpc'
                assert release_meta['uid'] == '436e4673'
                assert release_meta['requires'] == 'MPC OS 3.10.1 or later'
            packages[str(path.relative_to(SKIN))] = {
                'sha256': sha(path), 'bytes': path.stat().st_size, 'entries': len(names), 'zip_crc_pass': True,
                'all_UI_ELF_and_legal_notice_bytes_match': True,
            }
    expected_warnings = {'main-bi.png', 'main-uni.png', 'meter-clip.png', 'meter-live.png', 'output-live.png'}
    for cpu in ('armv7', 'aarch64'):
        lines = (HERE / ('catalog-check-' + cpu + '.log')).read_text().splitlines()
        assert 'OK: fatstack 0.2.14 (5 warnings)' in lines
        warnings = [line for line in lines if line.startswith('warning:')]
        assert len(warnings) == 5
        assert {line.split('Plugin Skins/')[1].split(' ')[0] for line in warnings} == expected_warnings
    preserved = {}
    for name, record in frozen['existing_archives'].items():
        assert sha(REPO / name) == record['sha256'], name
        if 'source' in record:
            assert sha(Path(record['source'])) == record['sha256']
        preserved[name] = record['sha256']

    report = {
        'status': 'PASS', 'version': '0.2.14', 'canonical_raw_version': '0.2.7',
        'canonical_source_sha256': CANONICAL_SHA,
        'generated_core_sha256': sha(PROJECT / 'src/FatstackCore.h'),
        'wrapper_sha256': sha(PROJECT / 'src/Fatstack.cpp'), 'wrapper_version_only_vs_0469c9d': True,
        'built_native_sha256': sha(native), 'parameter_count': 15, 'output_range_db': [-24, 12],
        'meter_range_dbfs': [-60, 6], 'output_tick_spacing_pixels': 27,
        'fader_marks': 'Unnumbered guides share OUT meter rows; no extra OUTPUT heading',
        'immutable_UI_generator_and_tests_unchanged': True,
        'packages': packages, 'preserved_prior_archives_sha256': preserved,
        'skin_files_sha256': source_assets,
        'source_and_preview_sha256': {name: digest for name, digest in frozen['immutable_UI_tests_and_generator_sha256'].items()
                                      if '/tests/' not in name},
        'checks': ['core-checks/results.json', 'plugin-hosts/results.json', 'build-all.json', 'package.json',
                   'openmpc-commands.json', 'catalog-check-armv7.log', 'catalog-check-aarch64.log'],
        'positive_audio_control': {'binary_sha256': control['binary_sha256'], 'same_core': 207,
                                   'same_output_range_db': [-24, 12], 'historical_meter_baseline_remains_negative': True},
        'recovery_audio': {'native_and_sanitized_each': {'exact_channel_samples': 11624580, 'recoveries': 54}},
        'openmpc_warnings': 'Five retained127-frame filmstrips exceed suggested16384px height; no checker errors. Hardware rendering unconfirmed.',
        'hardware_status': 'Built locally only; no device installation/restart. User paused device operations for OS update.',
        'audio_scope': 'Exact internal FATSTACK parity/recovery regression; no universal architecture or commercial-reference identity claim.',
        'prior_attempts': 'Initial baseline precheck included a generated untracked host source; initial60-second core command timed out after4passes. Both records retained; complete unchanged suites pass.',
    }
    (HERE / 'RESULTS.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'packages': packages}, indent=2))


if __name__ == '__main__':
    main()
