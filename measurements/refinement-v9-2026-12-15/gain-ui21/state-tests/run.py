#!/usr/bin/env python3
"""Frozen UI21 parameter/state/UI-callback checks; never processes audio."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
DEFAULT_NEW = HERE.parent / 'project/mpc-skin'
DEFAULT_OLD = PROJECT / 'measurements/refinement-v8-2026-12-15/ui20-integration/project/mpc-skin'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', type=Path, default=PROJECT.parent / 'mpc-plugin-builder-sdk')
    parser.add_argument('--new-skin', type=Path, default=DEFAULT_NEW)
    parser.add_argument('--old-native', type=Path, default=DEFAULT_OLD / 'plugins/Fatstack/build/native/fatstack.dylib')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--execute-reviewed', action='store_true', help='Parent review of this source and frozen UI21 is required before builds.')
    parser.add_argument('--sanitize', action='store_true', help='Also compile unchanged UI21 privately with ASan/UBSan; no audio.')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    sdk, skin = args.sdk.resolve(), args.new_skin.resolve()
    source = skin / 'plugins/Fatstack/src'
    native = skin / 'plugins/Fatstack/build/native/fatstack.dylib'
    pinned = [HERE / 'state_host.cpp', Path(__file__), sdk / 'framework/mpc_plugin.h', sdk / 'framework/mpc_vst2_abi.h', args.old_native.resolve(), native]
    pinned += [source / n for n in ('Fatstack.cpp', 'FatstackCore.h', 'FastApproxMath.h', 'FloatGainMapping.h')]
    missing = [str(p) for p in pinned if not p.is_file()]
    if missing:
        raise RuntimeError('Missing frozen dependencies: ' + repr(missing))
    frozen = {str(p): digest(p) for p in pinned}
    common = ['clang++', '-std=c++17', '-O2', '-ffp-contract=off', '-fno-fast-math', '-fno-omit-frame-pointer',
              '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
              '-I' + str(sdk / 'framework'), '-I' + str(source)]
    commands = [common + [str(HERE / 'state_host.cpp'), '-o', str(args.output / 'state_host')],
                [str(args.output / 'state_host'), str(args.old_native.resolve()), str(native), str(args.output / 'native-results.json')]]
    if args.sanitize:
        san = ['-fsanitize=address,undefined,float-cast-overflow']
        commands += [common + san + ['-shared', '-dynamiclib', str(source / 'Fatstack.cpp'), '-o', str(args.output / 'ui21-sanitized.dylib')],
                     common + san + [str(HERE / 'state_host.cpp'), '-o', str(args.output / 'state_host_sanitized')],
                     [str(args.output / 'state_host_sanitized'), str(args.old_native.resolve()), str(args.output / 'ui21-sanitized.dylib'), str(args.output / 'sanitized-results.json')]]
    declaration = {'time_ns': time.time_ns(), 'scope': 'Own actual UI20/UI21 state and host callback checks only. No process/prepare/resume/audio/reference/device/Git calls.',
                   'gates': ['17 IDs/order stable; native version221; defaults4x/AutoGainOff/Mix100/popupsclosed',
                             'actualUI20 v1/v2 Gain recalls max2e-5dB; exact differences retained',
                             'every deterministic sampled newv2 normalized word exact',
                             'duplicate lastGain cancels previousrepair even if invalid/nonfinite',
                             'malformed safe bounded SDK partial application retained; no extra repair on strict-parser failure',
                             'all seven final controls including correctedGain published before single display refresh',
                             'seven factory programs and reselection Gain0 preserveOutput and closepopups'],
                   'sample_plan': 'Pinned state_host.cpp words(): boundaries, oldnearzero/endpoints/offgrid, deterministic xorshift bit patterns and linear samples; no data-dependent selection.',
                   'unsafe_exclusions': 'Negative size and null pointer tested on owned parser only; no such input passed to SDK. Bounded truncation cases intentionally permit partial mutation.',
                   'files': frozen, 'commands': commands, 'execution_reviewed': args.execute_reviewed}
    (args.output / 'FROZEN-BEFORE.json').write_text(json.dumps(declaration, indent=2) + '\n')
    if not args.execute_reviewed:
        print('Prepared review freeze; no builds or tests executed.')
        return
    env = os.environ.copy()
    env['ASAN_OPTIONS'] = 'detect_leaks=0'
    records = []
    for index, command in enumerate(commands):
        start = time.monotonic()
        with (args.output / f'command-{index}.log').open('w') as stream:
            result = subprocess.run(command, cwd=HERE, stdout=stream, stderr=subprocess.STDOUT, env=env)
        records.append({'command': command, 'exit_code': result.returncode, 'seconds': time.monotonic() - start})
        if result.returncode:
            break
    unchanged = all(digest(Path(p)) == h for p, h in frozen.items())
    summary = {'status': 'PASS' if len(records) == len(commands) and all(r['exit_code'] == 0 for r in records) and unchanged else 'FAIL',
               'frozen_inputs_unchanged': unchanged, 'commands': records}
    (args.output / 'RESULTS.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))
    raise SystemExit(summary['status'] != 'PASS')


if __name__ == '__main__':
    main()
