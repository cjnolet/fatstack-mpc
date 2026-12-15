#!/usr/bin/env python3
"""Contained source lock and local UI20 build/check orchestration."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess

OUT=Path(__file__).resolve().parent
PROJECT=OUT/'project'
SKIN=PROJECT/'mpc-skin'
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk')
PYTHON=SDK/'.sdk-tools/zigenv/bin/python'
SDK_INCLUDE=SDK/'framework'
BASE=PROJECT/'baselines'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')

def commands():
 common=['clang++','-std=c++17','-O2','-ffp-contract=off','-shared','-dynamiclib','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK_INCLUDE)]
 builds=OUT/'build-baselines'
 items=[('sdk-all',[PYTHON,SDK/'tools/build.py',SKIN/'plugins/Fatstack','--target','all']),
        ('sdk-validator',[PYTHON,SDK/'tools/validate.py',SKIN/'plugins/Fatstack'])]
 for name in ['pre-popup-new-core','meter-wake-new-core','legacy-v0213']:
  items.append(('compile-'+name,[*common,BASE/name/'src/Fatstack.cpp','-o',builds/(name+'.dylib')]))
 items.extend([
  ('core-checks',[PYTHON,SKIN/'tests/run_core_checks.py','--sdk',SDK,'--output',OUT/'core-checks','--tests','core_sync','core_parity','features','autogain','meter_clipping','skin']),
  ('plugin-hosts',[PYTHON,SKIN/'tests/run_plugin_hosts.py','--sdk',SDK,'--python',PYTHON,
    '--old-v023',BASE/'legacy-binaries/fatstack-v0.2.3.dylib','--old-v024',BASE/'legacy-binaries/fatstack-v0.2.4.dylib',
    '--old-meter-baseline',BASE/'legacy-binaries/fatstack-v0.2.10.dylib',
    '--audio-baseline',builds/'meter-wake-new-core.dylib','--audio-baseline-source',BASE/'meter-wake-new-core/src','--output',OUT/'plugin-hosts']),
  ('menu-checks',[PYTHON,SKIN/'tests/run_menu_checks.py','--sdk',SDK,
    '--baseline',BASE/'legacy-binaries/fatstack-v0.2.13.dylib','--baseline-source',BASE/'legacy-v0213/src',
    '--prior-baseline',BASE/'legacy-binaries/fatstack-v0.2.15.dylib','--failed-baseline',BASE/'legacy-binaries/fatstack-v0.2.16.dylib',
    '--audio-baseline',builds/'pre-popup-new-core.dylib','--audio-baseline-source',BASE/'pre-popup-new-core/src','--output',OUT/'menu-checks'])])
 return [(name,[str(v) for v in cmd]) for name,cmd in items]

def freeze():
 assert not (OUT/'CONTAINMENT-SNAPSHOT.json').exists()
 code={};docs={}
 for p in PROJECT.rglob('*'):
  if not p.is_file() or p.is_symlink() or '__pycache__' in p.parts:continue
  rel=str(p.relative_to(PROJECT));(docs if p.suffix=='.md' else code)[rel]=sha(p)
 for p in [Path(__file__),OUT/'assemble.py',OUT/'ASSEMBLY-INPUTS.json']:code[str(p)]=sha(p)
 wrapper=(SKIN/'plugins/Fatstack/src/Fatstack.cpp').read_text();assert 'info.version = 220;' in wrapper
 assert 'ui_oversampling_menu' in wrapper and 'ui_mix_popup' in wrapper
 raw=PROJECT/'plugins/Fatstack/src/Fatstack.cpp';core=SKIN/'plugins/Fatstack/src/FatstackCore.h'
 assert 'info.name = "Fatstack"; info.vendor = "FreqHeads";' in raw.read_text() and 'info.name = "Fatstack"; info.vendor = "FreqHeads";' in core.read_text()
 plan={'before_any_build_test_or_render':True,'project':str(PROJECT),'root_commit':'4d2bcb2','ui_commit':'3ae67c0',
  'raw_source_sha256':sha(raw),'generated_core_sha256':sha(core),'wrapper_sha256':sha(SKIN/'plugins/Fatstack/src/Fatstack.cpp'),
  'production_changes_from_UI19':'Wrapper version219→220 and plugin manifest0.2.19→0.2.20 only; generated header/helper/notices refreshed from exact accepted raw208 using unchanged newest root generator.',
  'retained':'All17 IDs/order,4x default, Auto Gain Off,Mix100%,32-frame latency, Output-preserving factory programs, meter path and complete popup worker lifecycle. All29 PNG assets and TUI are exact UI19 bytes.',
  'test_change':'Menu host/runner accepts a separate same-new-core audio baseline while preserving real legacy0.2.13/15/16 state/negative controls. Existing meter host already supports a separate same-core audio control.',
  'code_assets_baselines':code,'status_docs_at_pretest':docs,'docs_policy':'Only current validation/build status wording may change after checks; production code/assets remain frozen unless an additive reviewed failure fix is required.',
  'commands':commands(),'scope':'Local staging only; no Git mutations, installed plugin, device, publication or release changes.'}
 dump(OUT/'CONTAINMENT-SNAPSHOT.json',plan)
 text=['# UI20 local validation commands','','All commands run from the contained staging project; no deployment or publication. Legacy binaries are state/negative controls; same-new-core baselines are the audio oracles.','', '```text']
 for name,command in commands():text.append(name+': '+json.dumps(command))
 text.extend(['```','','SDK-local mpc-plugin-build and mpc-plugin-test skills apply. Source and baseline hashes are locked before execution; all failures remain in per-stage logs.'])
 (OUT/'COMMANDS.md').write_text('\n'.join(text)+'\n')
 print('Frozen UI20 source/assets/baselines and exact command plan before builds/tests.',flush=True)

def check():
 lock=json.loads((OUT/'CONTAINMENT-SNAPSHOT.json').read_text())
 for name,h in lock['code_assets_baselines'].items():
  p=Path(name) if name.startswith('/') else PROJECT/name
  assert sha(p)==h,str(p)
 return lock

def run():
 check();assert not (OUT/'RUN-RESULTS.json').exists()
 (OUT/'logs').mkdir();(OUT/'build-baselines').mkdir()
 env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1',
  ZIG_GLOBAL_CACHE_DIR=str(OUT/'cache/zig-global'),ZIG_LOCAL_CACHE_DIR=str(OUT/'cache/zig-local'))
 rows=[]
 for name,command in commands():
  print('START',name,flush=True)
  with (OUT/'logs'/(name+'.log')).open('w') as log:r=subprocess.run(command,cwd=PROJECT,env=env,stdout=log,stderr=subprocess.STDOUT)
  rows.append({'stage':name,'command':command,'returncode':r.returncode,'log_sha256':sha(OUT/'logs'/(name+'.log'))})
  dump(OUT/'RUN-PROGRESS.json',{'rows':rows,'sources_still_frozen':True});check()
  print('PASS' if r.returncode==0 else 'FAIL',name,flush=True)
  if r.returncode:
   dump(OUT/'RUN-FAILURE.json',{'stage':name,'rows':rows,'no_following_stage_executed':True});raise SystemExit(r.returncode)
 dump(OUT/'RUN-RESULTS.json',{'all_stages_pass':True,'rows':rows,'source_assets_unchanged':True,'no_device_Git_or_publication':True})

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','run']);globals()[p.parse_args().stage]()
