#!/usr/bin/env python3
"""Select and verify completed iteration-8 source/text evidence.

The developing dense-LF study is intentionally outside this immutable snapshot.
Copying requires an explicit destination and an unchanged clean repository head.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
BASE = '1bbdbae741e03052dc3ce1b82994fe270de816ac'
BRANCH = 'codex/fatstack-reconciled-dsp'
PREFIX = 'measurements/refinement-v8-2026-12-15/'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check_text(p):
    assert p.is_file() and not p.is_symlink(), p
    data = p.read_bytes()
    text = data.decode('utf-8')
    assert '\0' not in text and '__pycache__' not in str(p), p
    assert not re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{30,}|ghp_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}', text), p
    assert p.suffix.lower() not in {'.f32', '.wav', '.npy', '.npz', '.bin', '.dylib', '.so', '.o', '.a', '.png'}, p


def prepare():
    assert not (OUT / 'CHECKPOINT-MANIFEST.json').exists()
    paths = set()
    s = OUT / 'stage-rounding/MANIFEST.json'
    for r in json.loads(s.read_text())['files']:
        p = ROOT / r['path']
        assert sha(p) == r['sha256'], p
        paths.add(p)
    paths.update([s, OUT / 'stage-rounding/FINAL-HASH-AUDIT.json'])
    d = OUT / 'dynamics-isolation/CHECKPOINT-MANIFEST.json'
    for name, info in json.loads(d.read_text())['files'].items():
        p = ROOT / name
        assert sha(p) == info['sha256'], p
        paths.add(p)
    paths.add(d)
    c = OUT / 'static-color-id/SELECTED-TEXT-MANIFEST.json'
    for name, info in json.loads(c.read_text())['files'].items():
        p = c.parent / name
        assert sha(p) == info['sha256'], p
        paths.add(p)
    paths.update([c, c.with_suffix('.sha256')])
    l = OUT / 'limiter-transcendental/MANIFEST.json'
    for name, expected in json.loads(l.read_text())['files'].items():
        p = l.parent / name
        assert sha(p) == expected, p
        paths.add(p)
    paths.add(l)
    paths.update([OUT / 'README.md', OUT / 'NEXT.md', Path(__file__),
                  OUT / 'candidate/SOURCE-FROZEN-BEFORE-BUILD.json', OUT / 'candidate/REJECTED-BUILD.json'])
    files = {}
    for p in sorted(paths):
        check_text(p)
        name = p.relative_to(ROOT).as_posix()
        assert name.startswith(PREFIX), name
        files[name] = {'sha256': sha(p), 'bytes': p.stat().st_size}
    result = {'scope': 'Completed v8 research only; no promoted DSP or developing dense-LF files.',
              'original_clean_head': BASE, 'branch': BRANCH, 'files': files,
              'files_count': len(files), 'bytes': sum(r['bytes'] for r in files.values()),
              'product_source_unchanged': {
                  name: sha(ROOT / name) for name in ('plugins/Fatstack/src/Fatstack.cpp',
                      'desktop/PluginProcessor.cpp', 'plugins/Fatstack/src/FastApproxMath.h',
                      'mpc-skin/plugins/Fatstack/src/FatstackCore.h', 'mpc-skin/plugins/Fatstack/src/Fatstack.cpp')},
              'no_audio_binaries_symlinks_caches_credentials_selected': True}
    (OUT / 'CHECKPOINT-MANIFEST.json').write_text(json.dumps(result, indent=2) + '\n')
    print('Prepared', len(files), 'source/text files,', result['bytes'], 'bytes; no DSP promotion.')


def verify(root):
    lock = json.loads((OUT / 'CHECKPOINT-MANIFEST.json').read_text())
    for name, info in lock['files'].items():
        p = root / name
        check_text(p)
        assert sha(p) == info['sha256'], p
    for name, expected in lock['product_source_unchanged'].items():
        assert sha(root / name) == expected, name
    return lock


def copy(target):
    verify(ROOT)
    target = Path(target).resolve()
    def git(*args):
        return subprocess.check_output(['git', '-C', str(target), *args], text=True).strip()
    assert git('rev-parse', 'HEAD') == BASE
    assert git('branch', '--show-current') == BRANCH
    assert not git('status', '--porcelain=v1')
    lock = json.loads((OUT / 'CHECKPOINT-MANIFEST.json').read_text())
    names = sorted(lock['files']) + [PREFIX + 'CHECKPOINT-MANIFEST.json']
    for name in names:
        dst = target / name
        assert not dst.exists(), dst
    for name in names:
        dst = target / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dst)
    verify(target)
    assert sha(target / PREFIX / 'CHECKPOINT-MANIFEST.json') == sha(OUT / 'CHECKPOINT-MANIFEST.json')
    Path('/private/tmp/fatstack-v8-checkpoint-paths.nul').write_bytes(b''.join(n.encode() + b'\0' for n in sorted(names)))
    print('Copied and read-back verified', len(names), 'new paths; product source unchanged.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('prepare', 'verify', 'copy'))
    parser.add_argument('--target')
    args = parser.parse_args()
    if args.mode == 'prepare':
        prepare()
    elif args.mode == 'verify':
        lock = verify(Path(args.target).resolve() if args.target else ROOT)
        print('Verified', lock['files_count'], 'selected files and protected product hashes.')
    else:
        assert args.target
        copy(args.target)
