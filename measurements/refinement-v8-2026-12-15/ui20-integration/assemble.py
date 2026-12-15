#!/usr/bin/env python3
"""Assemble contained UI20 source; no native build, test, Git write or device."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import subprocess

OUT=Path(__file__).resolve().parent
PROJECT=OUT/'project'
ROOT=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
UI=Path('/Users/cnolet/Documents/New project 2/FATSTACK-release-v0219-20261215')
RAW=ROOT/'measurements/refinement-v8-2026-12-15/unity-candidate/project'
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk')
ROOT_COMMIT='4d2bcb28d8d6a8e59811488e58a554bc6bcf1a39'
UI_COMMIT='3ae67c084f2f8125f668c0824359324d420dbfbc'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def gitfile(repo,commit,path):return subprocess.check_output(['git','show',commit+':'+path],cwd=repo,env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'))

def main():
 assert not PROJECT.exists()
 PROJECT.mkdir(parents=True)
 copied=[]
 def put(rel,data,origin):
  target=PROJECT/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
  copied.append({'path':rel,'origin':origin,'source_sha256':hashlib.sha256(data).hexdigest()})
 for p in RAW.rglob('*'):
  if p.is_file():put(str(p.relative_to(RAW)),p.read_bytes(),str(p))
 exact=['plugins/Fatstack/src/Fatstack.cpp','plugins/Fatstack/plugin.json','desktop/PluginProcessor.cpp','desktop/CMakeLists.txt']
 for rel in exact:assert (PROJECT/rel).read_bytes()==gitfile(ROOT,ROOT_COMMIT,rel),rel
 for rel in ['README.md','desktop/README.md','docs/BUILD.md','docs/COMPARISON.md','docs/MODEL-V2.md','docs/REFERENCE-MATCHING-POLICY.md','docs/STATIC-CONTROLS.md','mpc-skin/sync_core.py','mpc-skin/CORE-SHARING.md']:
  put(rel,gitfile(ROOT,ROOT_COMMIT,rel),'root '+ROOT_COMMIT)
 for rel in ['mpc-skin/build_skin.py','mpc-skin/plugins/Fatstack/src/Fatstack.cpp','mpc-skin/plugins/Fatstack/plugin.json','mpc-skin/plugins/Fatstack/README.md','mpc-skin/README.md','mpc-skin/UI-LAYOUT.md','docs/USER_GUIDE.md']:
  data=gitfile(UI,UI_COMMIT,rel);put(rel,data,'UI19 '+UI_COMMIT)
 for folder in ['mpc-skin/plugins/Fatstack/skins','mpc-skin/artwork-input/freqheads','mpc-skin/tests']:
  names=subprocess.check_output(['git','ls-tree','-r','--name-only',UI_COMMIT,'--',folder],cwd=UI,text=True,env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')).splitlines()
  for rel in names:put(rel,gitfile(UI,UI_COMMIT,rel),'UI19 '+UI_COMMIT)
 # Core generation only; no compiler, audio renderer, image generator or check.
 spec=importlib.util.spec_from_file_location('ui20_core_sync',PROJECT/'mpc-skin/sync_core.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 for rel,data in module.expected_outputs(PROJECT).items():put('mpc-skin/'+rel,data,'generated from exact committed raw208 via unchanged root generator')
 wrapper=PROJECT/'mpc-skin/plugins/Fatstack/src/Fatstack.cpp';s=wrapper.read_text();assert s.count('info.version = 219;')==1;wrapper.write_text(s.replace('info.version = 219;','info.version = 220;'))
 metadata=PROJECT/'mpc-skin/plugins/Fatstack/plugin.json';m=json.loads(metadata.read_text());assert m['version']=='0.2.19';m['version']='0.2.20';dump(metadata,m)
 # Contained diagnostic baselines: same-new-core audio controls and immutable legacy state/negative controls.
 for name,rel in [('pre-popup-new-core','mpc-skin/plugins/Fatstack/src/Fatstack.cpp'),('meter-wake-new-core','mpc-skin/integration-v0213/output12-audio-control/src/Fatstack.cpp')]:
  folder=PROJECT/'baselines'/name/'src';folder.mkdir(parents=True)
  (folder/'Fatstack.cpp').write_bytes(gitfile(ROOT,ROOT_COMMIT,rel))
  for file in ['FatstackCore.h','FastApproxMath.h']:(folder/file).write_bytes((PROJECT/'mpc-skin/plugins/Fatstack/src'/file).read_bytes())
  (folder/'LICENSE').write_bytes((PROJECT/'LICENSE').read_bytes())
 legacy_source=PROJECT/'baselines/legacy-v0213/src';legacy_source.mkdir(parents=True)
 for file in ['Fatstack.cpp','FatstackCore.h','FastApproxMath.h']:(legacy_source/file).write_bytes(gitfile(ROOT,'af923df','mpc-skin/plugins/Fatstack/src/'+file))
 (legacy_source/'LICENSE').write_bytes((PROJECT/'LICENSE').read_bytes())
 binaries={}
 for version in ['0.2.13','0.2.15','0.2.16']:
  p=UI/'mpc-skin/plugins/Fatstack/build/native'/('fatstack-v'+version+'.dylib');dest=PROJECT/'baselines/legacy-binaries'/p.name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes());binaries[str(dest.relative_to(PROJECT))]={'source':str(p),'sha256':sha(p)}
 old=Path('/Users/cnolet/Documents/New project 2/FATSTACK-skin-commit-20261215/mpc-skin/plugins/Fatstack/build/native')
 for version in ['0.2.3','0.2.4','0.2.10']:
  p=old/('fatstack-v'+version+'.dylib');dest=PROJECT/'baselines/legacy-binaries'/p.name;dest.write_bytes(p.read_bytes());binaries[str(dest.relative_to(PROJECT))]={'source':str(p),'sha256':sha(p)}
 dump(OUT/'ASSEMBLY-INPUTS.json',{'root_commit':ROOT_COMMIT,'ui_commit':UI_COMMIT,'raw_snapshot':str(RAW),'raw_four_exact':{rel:sha(PROJECT/rel) for rel in exact},'copied':copied,'legacy_binaries':binaries,'source_only_no_native_build_test_or_render':True})
 print('Assembled contained raw208 + UI19 sources/assets/tests, generated core and diagnostic baseline sources. No build/test/render.')

if __name__=='__main__':main()
