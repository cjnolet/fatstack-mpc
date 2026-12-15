#!/usr/bin/env python3
"""Additive like-for-like diagnostic-control retry; production stays frozen."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import subprocess

OUT=Path(__file__).resolve().parent
PROJECT=OUT/'project'
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk')
PYTHON=SDK/'.sdk-tools/zigenv/bin/python'
BASE=PROJECT/'baselines'
SKIN=PROJECT/'mpc-skin'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')

def main():
 spec=importlib.util.spec_from_file_location('ui20_initial',OUT/'validate.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.check()
 assert not (OUT/'CONTINUATION-FROZEN-BEFORE.json').exists()
 controls=['meter-wake-current-new-core','pre-popup-new-core']
 commands=[('sdk-native-'+n,[PYTHON,SDK/'tools/build.py',BASE/n,'--target','native','--no-ui','--no-validate']) for n in controls]
 commands.extend([
  ('plugin-hosts-retry1',[PYTHON,SKIN/'tests/run_plugin_hosts.py','--sdk',SDK,'--python',PYTHON,
    '--old-v023',BASE/'legacy-binaries/fatstack-v0.2.3.dylib','--old-v024',BASE/'legacy-binaries/fatstack-v0.2.4.dylib',
    '--old-meter-baseline',BASE/'legacy-binaries/fatstack-v0.2.10.dylib',
    '--audio-baseline',BASE/'meter-wake-current-new-core/build/native/fatstack.dylib','--audio-baseline-source',BASE/'meter-wake-current-new-core/src','--output',OUT/'plugin-hosts-retry1']),
  ('menu-checks',[PYTHON,SKIN/'tests/run_menu_checks.py','--sdk',SDK,
    '--baseline',BASE/'legacy-binaries/fatstack-v0.2.13.dylib','--baseline-source',BASE/'legacy-v0213/src',
    '--prior-baseline',BASE/'legacy-binaries/fatstack-v0.2.15.dylib','--failed-baseline',BASE/'legacy-binaries/fatstack-v0.2.16.dylib',
    '--audio-baseline',BASE/'pre-popup-new-core/build/native/fatstack.dylib','--audio-baseline-source',BASE/'pre-popup-new-core/src','--output',OUT/'menu-checks'])])
 paths=[Path(__file__),OUT/'validate.py',OUT/'CONTAINMENT-SNAPSHOT.json',OUT/'RUN-FAILURE.json',OUT/'plugin-hosts/results.json',OUT/'CURRENT-METER-CONTROL.patch',
  SKIN/'plugins/Fatstack/build/native/fatstack.dylib']
 paths += [p for n in controls for p in (BASE/n).rglob('*') if p.is_file()]
 for n in controls:assert not (BASE/n/'build').exists()
 frozen={str(p):sha(p) for p in paths}
 dump(OUT/'CONTINUATION-FROZEN-BEFORE.json',{'before_retry_builds_outputs':True,'files':frozen,
  'reason':'Old control mixed historical11-parameter/meter wrapper and Clang -ffp-contract=off with SDK Zig/Clang defaults. Preserve its failure; replace the diagnostic meter control with current production source minus only idle recovery, and build both audio controls via the same SDK native options as production.',
  'production_code_or_assets_changed':False,'audio_equality_gate_unchanged':True,'source_pair_sanitizer_flags_unchanged':True,
  'commands':[(n,list(map(str,c))) for n,c in commands]})
 env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1',
  ZIG_GLOBAL_CACHE_DIR=str(OUT/'cache/zig-global'),ZIG_LOCAL_CACHE_DIR=str(OUT/'cache/zig-local'))
 rows=[]
 for name,command in commands:
  command=list(map(str,command));print('START',name,flush=True)
  with (OUT/'logs'/(name+'.log')).open('w') as log:r=subprocess.run(command,cwd=PROJECT,env=env,stdout=log,stderr=subprocess.STDOUT)
  rows.append({'stage':name,'command':command,'returncode':r.returncode,'log_sha256':sha(OUT/'logs'/(name+'.log'))})
  dump(OUT/'CONTINUATION-PROGRESS.json',{'rows':rows})
  m.check();assert all(sha(p)==h for p,h in frozen.items())
  print('PASS' if r.returncode==0 else 'FAIL',name,flush=True)
  if r.returncode:
   dump(OUT/'CONTINUATION-FAILURE.json',{'rows':rows,'stage':name});raise SystemExit(r.returncode)
 initial=json.loads((OUT/'RUN-FAILURE.json').read_text())['rows']
 dump(OUT/'RUN-RESULTS.json',{'all_stages_pass':True,'rows':[r for r in initial if r['returncode']==0]+rows,
  'preserved_initial_failure':'RUN-FAILURE.json and plugin-hosts/results.json','continuation_lock_sha256':sha(OUT/'CONTINUATION-FROZEN-BEFORE.json'),
  'production_source_assets_unchanged':True,'only_diagnostic_baseline_build_fix':True,'no_device_Git_or_publication':True})

if __name__=='__main__':main()
