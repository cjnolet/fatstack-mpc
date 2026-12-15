#!/usr/bin/env python3
"""Full unchanged menu suite with SDK-matched fixture visibility."""
from pathlib import Path
import hashlib
import json
import os
import subprocess

OUT=Path(__file__).resolve().parent
PROJECT=OUT/'project'
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk')
PYTHON=SDK/'.sdk-tools/zigenv/bin/python'
TARGET=PROJECT/'mpc-skin/tests/run_menu_checks.py'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')

def check_sources():
 original=json.loads((OUT/'CONTAINMENT-SNAPSHOT.json').read_text())['code_assets_baselines']
 backup=OUT/'run_menu_checks-before-visibility.py';rel='mpc-skin/tests/run_menu_checks.py'
 assert sha(backup)==original[rel]
 before="common=['clang++','-std=c++17','-O2','-ffp-contract=off','-fno-omit-frame-pointer',"
 after="common=['clang++','-std=c++17','-O2','-ffp-contract=off','-fno-omit-frame-pointer','-fvisibility=hidden','-fvisibility-inlines-hidden',"
 assert backup.read_text().count(before)==1 and backup.read_text().replace(before,after)==TARGET.read_text()
 for name,h in original.items():
  if name==rel:continue
  p=Path(name) if name.startswith('/') else PROJECT/name
  assert sha(p)==h,str(p)
 for name,h in json.loads((OUT/'CONTINUATION-FROZEN-BEFORE.json').read_text())['files'].items():assert sha(name)==h,name

def main():
 check_sources();assert not (OUT/'MENU-VISIBILITY-FROZEN-BEFORE.json').exists()
 prior=json.loads((OUT/'CONTINUATION-FAILURE.json').read_text())['rows'];command=next(r['command'] for r in prior if r['stage']=='menu-checks').copy()
 command[command.index('--output')+1]=str(OUT/'menu-checks-retry1')
 paths=[Path(__file__),TARGET,OUT/'run_menu_checks-before-visibility.py',OUT/'MENU-HARNESS-VISIBILITY.patch',OUT/'menu-checks/results.json',
  OUT/'menu-checks/sanitized-menu-and-audio.log',OUT/'CONTINUATION-FROZEN-BEFORE.json',PROJECT/'mpc-skin/tests/oversampling_menu_host.cpp']
 dump(OUT/'MENU-VISIBILITY-FROZEN-BEFORE.json',{'before_retry_output':True,'files':{str(p):sha(p) for p in paths},'command':command,
  'only_test_fixture_change':'Add SDK -fvisibility=hidden -fvisibility-inlines-hidden to common compiler flags for host and all sanitizer plugin fixtures. Every test branch, old-library load, timing and bitwise audio gate remains unchanged.',
  'production_bytes_changed':False,'scope':'Repeat full native+sanitized menu suite including actual legacy13/15/16 and same-new-core audio, not reduced diagnostics.'})
 env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
 with (OUT/'logs/menu-checks-retry1.log').open('w') as log:r=subprocess.run(command,cwd=PROJECT,env=env,stdout=log,stderr=subprocess.STDOUT)
 check_sources();assert all(sha(p)==h for p,h in json.loads((OUT/'MENU-VISIBILITY-FROZEN-BEFORE.json').read_text())['files'].items())
 dump(OUT/'MENU-VISIBILITY-RUN.json',{'returncode':r.returncode,'log_sha256':sha(OUT/'logs/menu-checks-retry1.log')})
 assert r.returncode==0
 initial=json.loads((OUT/'RUN-FAILURE.json').read_text())['rows'];continuation=json.loads((OUT/'CONTINUATION-FAILURE.json').read_text())['rows']
 dump(OUT/'RUN-RESULTS.json',{'all_stages_pass':True,'rows':[q for q in initial+continuation if q['returncode']==0]+[{'stage':'menu-checks-retry1','command':command,'returncode':0}],
  'preserved_failures':['RUN-FAILURE.json','plugin-hosts/results.json','CONTINUATION-FAILURE.json','menu-checks/results.json'],
  'production_source_assets_unchanged':True,'test_fixture_fixes':['Same-current-wrapper negative meter control and SDK-native audio control builds','SDK visibility flags for all menu sanitizer fixtures'],
  'full_menu_suite_including_legacy_loading':True,'no_device_Git_or_publication':True})
 print('PASS complete native and sanitized menu suite with matched SDK visibility; production unchanged.',flush=True)

if __name__=='__main__':main()
