#!/usr/bin/env python3
"""Transfer the completed unity study, fresh validation and accepted raw source."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
BASE = 'f7c3316631abe3a514e7abdaba60cfef425b6806'
PREFIX = OUT.relative_to(ROOT).as_posix() + '/'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def checked(path):
    assert path.is_file() and not path.is_symlink(), path
    if path.suffix == '.png':
        assert sha(path) == sha(ROOT / 'plugins/Fatstack/assets/fatstack-background.png')
        return
    data = path.read_bytes().decode('utf-8')
    assert '\0' not in data, path
    assert not re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{30,}|ghp_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}', data), path

def prepare():
    paths = set()
    for rel in ['reference-floor-identification/CHECKPOINT-MANIFEST.json',
                'quiet-unity-trace/MANIFEST.json', 'unity-subspace/MANIFEST.json']:
        manifest = OUT / rel
        entries = json.loads(manifest.read_text())['files']
        if isinstance(entries, list):
            entries = {row['path']: row for row in entries}
        for name, info in entries.items():
            path = manifest.parent / name
            assert sha(path) == (info['sha256'] if isinstance(info, dict) else info), path
            paths.add(path)
        paths.add(manifest)
        paths.update(manifest.parent.glob('FINAL-HASH-AUDIT.json'))
    candidate = OUT / 'unity-candidate'
    for name, expected in json.loads((candidate/'SOURCE-FROZEN-BEFORE-BUILD.json').read_text())['files'].items():
        path = candidate/name
        assert sha(path) == expected, path
        paths.add(path)
    paths.update([candidate/'SOURCE-FROZEN-BEFORE-BUILD.json', candidate/'SDK-CHECKS.json'])
    # Deliberately select regular source/text only, including all failed-attempt
    # records and every output manifest; generated payloads stay local.
    cohort = OUT/'unseen-unity-v028'
    allowed = {'.py','.json','.md','.csv','.log','.patch','.txt','.h','.cpp','.sha256'}
    for path in cohort.rglob('*'):
        if path.is_file() and not path.is_symlink() and '__pycache__' not in path.parts:
            if path.suffix in allowed or path.name == 'LICENSE':
                paths.add(path)
    paths.update([OUT/'UNITY-PROMOTION.md', Path(__file__)])
    files = {}
    for path in sorted(paths):
        checked(path)
        files[path.relative_to(ROOT).as_posix()] = {'sha256':sha(path),'bytes':path.stat().st_size}
    promotion = {}
    for name in ['plugins/Fatstack/src/Fatstack.cpp','desktop/PluginProcessor.cpp',
                 'desktop/CMakeLists.txt','plugins/Fatstack/plugin.json']:
        path = candidate/'project'/name
        promotion[name] = {'source':path.relative_to(ROOT).as_posix(),'sha256':sha(path)}
    result = {'base':BASE,'branch':'codex/fatstack-scalar-028','files':files,
              'accepted_raw_source':promotion,'file_count':len(files),
              'bytes':sum(row['bytes'] for row in files.values()),
              'all_nine_fresh_gates_pass':True,
              'scope':'Partial raw208 accuracy improvement. No whole-plugin identity claim, install or publication.'}
    path=OUT/'UNITY-CHECKPOINT-MANIFEST.json'
    with path.open('x') as stream:
        stream.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'paths':len(files),'bytes':result['bytes'],'manifest_sha256':sha(path)}))

def copy(target):
    target=Path(target).resolve()
    git=lambda *args:subprocess.check_output(['git','-C',str(target),*args],text=True).strip()
    assert git('rev-parse','HEAD')==BASE and git('branch','--show-current')=='codex/fatstack-scalar-028'
    assert not git('status','--porcelain=v1')
    lock=json.loads((OUT/'UNITY-CHECKPOINT-MANIFEST.json').read_text())
    names=sorted(lock['files'])+[PREFIX+'UNITY-CHECKPOINT-MANIFEST.json']
    for name in names:
        source=ROOT/name
        checked(source)
        if name in lock['files']:
            assert sha(source)==lock['files'][name]['sha256'],name
        dst=target/name
        if dst.exists():
            assert sha(dst)==sha(source),name
        else:
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,dst)
        assert sha(dst)==sha(source),name
    for name,info in lock['accepted_raw_source'].items():
        assert sha(ROOT/info['source'])==info['sha256']
        shutil.copyfile(ROOT/info['source'],target/name)
        assert sha(target/name)==info['sha256']
    Path('/private/tmp/fatstack-unity-paths.nul').write_bytes(b''.join(name.encode()+b'\0' for name in names+sorted(lock['accepted_raw_source'])))
    print('Transferred and verified',len(names),'evidence paths and four accepted product files.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['prepare','copy'])
    parser.add_argument('--target')
    args=parser.parse_args()
    if args.mode=='prepare':prepare()
    else:copy(args.target)
