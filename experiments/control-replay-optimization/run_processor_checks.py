#!/usr/bin/env python3
"""Compare complete processors on synthetic wake histories; no reference plugin."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
ORIGINAL_SHA = '6992c4cf69319d091e82a9c26aaf1653ecc0df0eb93c41a1ebe97da2522765b2'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sdk', type=Path, required=True, help='MPC plugin SDK root containing framework/mpc_plugin.h')
    p.add_argument('--compiler', default='clang++')
    p.add_argument('--build-dir', type=Path, default=ROOT / 'build/processors')
    p.add_argument('--sanitizers', action='store_true')
    args = p.parse_args()
    sdk = args.sdk.resolve()
    if not (sdk / 'framework/mpc_plugin.h').is_file():
        p.error('--sdk must contain framework/mpc_plugin.h')
    build = args.build_dir.resolve()
    original = build / 'original'
    original.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / 'model.cpp', original / 'model.cpp')
    shutil.copyfile(ROOT / 'bridge.cpp', original / 'bridge.cpp')
    subprocess.run(['patch', '-R', '-f', '-p1', '-d', str(original), '-i',
                    str(ROOT / 'H3-CPU-OPTIMIZATION.patch')], check=True)
    assert hashlib.sha256((original / 'model.cpp').read_bytes()).hexdigest() == ORIGINAL_SHA
    flags = ['-std=c++17', '-O1' if args.sanitizers else '-O2', '-fno-fast-math',
             '-ffp-contract=off', '-fno-associative-math', '-I' + str(ROOT),
             '-I' + str(sdk / 'framework')]
    if sys.platform == 'darwin':
        system_sdk = Path(subprocess.check_output(['xcrun', '--show-sdk-path'], text=True).strip())
        flags += ['-nostdinc++', '-isysroot', str(system_sdk), '-isystem',
                  str(system_sdk / 'usr/include/c++/v1')]
    env = os.environ.copy()
    if args.sanitizers:
        flags += ['-g', '-fsanitize=address,undefined', '-fno-omit-frame-pointer']
        if sys.platform == 'darwin':
            env['ASAN_OPTIONS'] = 'detect_leaks=0:halt_on_error=1'
        env['UBSAN_OPTIONS'] = 'halt_on_error=1'
    commands = [
        [args.compiler, *flags, '-DFatstack=OriginalReplayFatstack',
         '-Drender_schedule=render_original', '-c', str(original / 'bridge.cpp'), '-o', str(build / 'original.o')],
        [args.compiler, *flags, '-DFatstack=OptimizedReplayFatstack', '-c',
         str(ROOT / 'bridge.cpp'), '-o', str(build / 'optimized.o')],
        [args.compiler, *flags, str(ROOT / 'sanitized_paths.cpp'), str(build / 'original.o'),
         str(build / 'optimized.o'), '-o', str(build / 'processor_checks')],
    ]
    for command in commands:
        subprocess.run(command, check=True, env=env)
    result = subprocess.run([str(build / 'processor_checks')], check=True,
                            capture_output=True, text=True, env=env)
    print(result.stdout, end='')
    report = {'all_pass': True, 'sanitizers': args.sanitizers,
              'original_source_sha256': ORIGINAL_SHA,
              'optimized_source_sha256': hashlib.sha256((ROOT / 'model.cpp').read_bytes()).hexdigest(),
              'commands': commands, 'stdout': result.stdout,
              'scope': 'Synthetic full-processor equivalence; not CPU timing or Sausage Fattener identity.'}
    (build / 'PROCESSOR-RESULTS.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
