#!/usr/bin/env python3
"""Copy only completed follow-up evidence into an isolated clean checkout."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
BASE='7ecabcd0a5b4655325e2c8c90b25dbb2afd41a73'
BRANCH='codex/fatstack-scalar-028'
PREFIX='measurements/refinement-v8-2026-12-15/'
SELECTIONS=[
    'dense-lf/SELECTED-TEXT-MANIFEST.json',
    'silent-first-wake/SELECTED-TEXT-MANIFEST.json',
    'silent-first-wake-proposal/SELECTED-TEXT-MANIFEST.json',
    'coefficient-history-feasibility/MANIFEST.json',
    'color-target-float-state/MANIFEST.json',
    'scalar-audio-graph/MANIFEST.json',
    'precision-witness/CHECKPOINT-MANIFEST.json',
    'public-hyperbolic-check/MANIFEST.json',
    'unseen-scalar-v028/CHECKPOINT-MANIFEST.json',
]

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def checked_text(p):
    assert p.is_file() and not p.is_symlink(),p
    if p.suffix=='.png':
        assert sha(p)==sha(ROOT/'plugins/Fatstack/assets/fatstack-background.png'),p
        return
    data=p.read_bytes().decode('utf-8')
    assert '\0' not in data and '__pycache__' not in str(p),p
    assert p.suffix.lower() not in {'.wav','.f32','.npy','.npz','.bin','.dylib','.so','.o','.a'},p
    assert not re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{30,}|ghp_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}',data),p

def prepare():
    assert not (OUT/'FOLLOWUP-MANIFEST.json').exists()
    paths=set()
    for rel in SELECTIONS:
        manifest=OUT/rel
        entries=json.loads(manifest.read_text())['files']
        if isinstance(entries,list):
            entries={r['path']:r for r in entries}
        for name,info in entries.items():
            p=ROOT/name if name.startswith(('measurements/','docs/')) else manifest.parent/name
            expected=info['sha256'] if isinstance(info,dict) else info
            assert sha(p)==expected,p
            paths.add(p)
        paths.add(manifest)
        digest=manifest.with_suffix('.sha256')
        if digest.exists(): paths.add(digest)
    for rel in ['color-target-float-state/FINAL-HASH-AUDIT.json','scalar-audio-graph/FINAL-HASH-AUDIT.json']:
        paths.add(OUT/rel)
    candidate=OUT/'scalar-candidate'
    source_lock=json.loads((candidate/'SOURCE-FROZEN-BEFORE-BUILD.json').read_text())
    for rel,expected in source_lock['files'].items():
        p=candidate/rel
        assert sha(p)==expected,p
        paths.add(p)
    paths.update([candidate/'SOURCE-FROZEN-BEFORE-BUILD.json',candidate/'SDK-CHECKS.json',candidate/'README.md',
                  ROOT/'docs/REFERENCE-MATCHING-POLICY.md',OUT/'FOLLOWUP-REPORT.md',Path(__file__)])
    files={}
    for p in sorted(paths):
        checked_text(p)
        name=p.relative_to(ROOT).as_posix()
        assert name.startswith(PREFIX) or name=='docs/REFERENCE-MATCHING-POLICY.md',name
        files[name]={'sha256':sha(p),'bytes':p.stat().st_size}
    protected={name:sha(ROOT/name) for name in ['plugins/Fatstack/src/Fatstack.cpp','desktop/PluginProcessor.cpp',
        'plugins/Fatstack/src/FastApproxMath.h','mpc-skin/plugins/Fatstack/src/FatstackCore.h','mpc-skin/plugins/Fatstack/src/Fatstack.cpp']}
    result={'scope':'Completed follow-up research, historical policy update and private candidate; no release promotion.',
            'base':BASE,'branch':BRANCH,'files':files,'file_count':len(files),
            'bytes':sum(r['bytes'] for r in files.values()),'protected_baseline_hashes':protected,
            'existing_background_asset_copied_byte_identically':True,
            'no_generated_audio_arrays_libraries_symlinks_or_caches_selected':True}
    (OUT/'FOLLOWUP-MANIFEST.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Prepared',len(files),'source/evidence paths;',result['bytes'],'bytes; no promotion.')

def verify(root):
    lock=json.loads((OUT/'FOLLOWUP-MANIFEST.json').read_text())
    for name,info in lock['files'].items():
        p=root/name
        checked_text(p)
        assert sha(p)==info['sha256'],p
    for name,expected in lock['protected_baseline_hashes'].items(): assert sha(root/name)==expected,name
    return lock

def copy(target):
    verify(ROOT)
    target=Path(target).resolve()
    git=lambda *a:subprocess.check_output(['git','-C',str(target),*a],text=True).strip()
    assert git('rev-parse','HEAD')==BASE and git('branch','--show-current')==BRANCH
    assert not git('status','--porcelain=v1')
    lock=json.loads((OUT/'FOLLOWUP-MANIFEST.json').read_text())
    names=sorted(lock['files'])+[PREFIX+'FOLLOWUP-MANIFEST.json']
    assert all(not (target/n).exists() for n in names)
    for name in names:
        dst=target/name
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/name,dst)
    verify(target)
    Path('/private/tmp/fatstack-v8-followup-paths.nul').write_bytes(b''.join(n.encode()+b'\0' for n in sorted(names)))
    print('Copied and read-back verified',len(names),'new paths; product baseline unchanged.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['prepare','verify','copy'])
    parser.add_argument('--target')
    args=parser.parse_args()
    if args.mode=='prepare':prepare()
    elif args.mode=='verify':
        lock=verify(Path(args.target).resolve() if args.target else ROOT)
        print('Verified',lock['file_count'],'selected paths and baseline source hashes.')
    else:
        assert args.target
        copy(args.target)
