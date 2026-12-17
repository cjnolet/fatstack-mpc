#!/usr/bin/env python3
"""Check the exact-replay experiment without loading a plugin or reference."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--compiler', default='clang++')
    p.add_argument('--build-dir', type=Path, default=ROOT / 'build')
    p.add_argument('--cases', type=int, default=20000)
    p.add_argument('--sanitizers', action='store_true')
    args = p.parse_args()
    if args.cases < 1:
        p.error('--cases must be positive')
    build = args.build_dir.resolve()
    build.mkdir(parents=True, exist_ok=True)
    model = (ROOT / 'model.cpp').read_text()
    first = model.index('float smoothFloat(')
    last = model.index('// Exact replay batching implementation;')
    assert (ROOT / 'certificate-functions.h').read_text().endswith(model[first:last])
    first = model.index('struct ReplayHistory')
    last = model.index('\n};', first) + 4
    assert (ROOT / 'history-functions.h').read_text().endswith(model[first:last])
    first = model.index('struct ReplayPair')
    marker = '    return {a,b};\n}\n'
    last = model.index(marker, first) + len(marker)
    assert (ROOT / 'PairReplay.h').read_text().endswith(model[first:last])
    for name in ['BatchReplay.h', 'DistanceReplay.h', 'IntegerReplay.h', 'BundleReplay.h', 'StereoBiquad.h']:
        body = '\n'.join(line for line in (ROOT / name).read_text().splitlines()
                         if not line.startswith('#include') and line != '#pragma once') + '\n'
        assert body in model, name + ' differs from the processor source'
    scalar = model[model.index('struct Coefficients'):model.index('// Each lane keeps the original scalar expression')]
    assert scalar in (ROOT / 'check_stereo.cpp').read_text(), 'Scalar filter oracle differs from model'
    flags = ['-std=c++17', '-O2', '-fno-fast-math', '-ffp-contract=off',
             '-fno-associative-math']
    if sys.platform == 'darwin':
        sdk = subprocess.check_output(['xcrun', '--show-sdk-path'], text=True).strip()
        flags += ['-nostdinc++', '-isysroot', sdk, '-isystem',
                  str(Path(sdk) / 'usr/include/c++/v1')]
    env = os.environ.copy()
    if args.sanitizers:
        flags += ['-g', '-fsanitize=address,undefined', '-fno-omit-frame-pointer']
        if sys.platform == 'darwin':
            env['ASAN_OPTIONS'] = 'detect_leaks=0:halt_on_error=1'
        env['UBSAN_OPTIONS'] = 'halt_on_error=1'
    records = []
    for name, extra in [('check_certificate', [str(args.cases)]), ('check_history', []), ('check_pair', []), ('check_batch', [str(args.cases)]), ('check_distance', [str(args.cases)]), ('check_integer', [str(args.cases)]), ('check_bundle', [str(args.cases)]), ('check_stereo', [str(args.cases)])]:
        exe = build / name
        command = [args.compiler, *flags, str(ROOT / (name + '.cpp')), '-o', str(exe)]
        subprocess.run(command, check=True, env=env)
        result = subprocess.run([str(exe), *extra], check=True, capture_output=True,
                                text=True, env=env)
        print(result.stdout, end='')
        records.append({'command': command, 'stdout': result.stdout, 'exit_code': result.returncode})
    report = {'all_pass': True, 'sanitizers': args.sanitizers,
              'model_sha256': hashlib.sha256((ROOT / 'model.cpp').read_bytes()).hexdigest(),
              'checks': records,
              'scope': 'Construction/provenance checks, not audio or real-time acceptance.'}
    (build / 'CHECK-RESULTS.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
