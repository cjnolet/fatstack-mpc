#!/usr/bin/env python3
"""Freeze then run approved local UI21 integration checks; no deployment."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,time

OUT=Path(__file__).resolve().parent
PROJECT=OUT/'project'
ROOT=OUT.parents[2]
SKIN=PROJECT/'mpc-skin'
UI20=ROOT/'measurements/refinement-v8-2026-12-15/ui20-integration/project'
SDK=ROOT.parent/'mpc-plugin-builder-sdk'
PY=SDK/'.sdk-tools/zigenv/bin/python'
BASE=PROJECT/'baselines'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def source_files():
 return sorted(p for p in PROJECT.rglob('*') if p.is_file() and not p.is_symlink()
  and not any(x in p.parts for x in ['build','build-mac','__pycache__','.zig-cache'])
  and p.name not in ['host_sim_meter_aware.cpp','mix-regression-preview.png']
  and p.suffix in ['.h','.cpp','.py','.json','.png','.txt','.md'])
def commands():
 old=UI20/'baselines/legacy-binaries'
 jobs=[('sdk-all',[PY,SDK/'tools/build.py',SKIN/'plugins/Fatstack','--target','all']),
       ('sdk-validator',[PY,SDK/'tools/validate.py',SKIN/'plugins/Fatstack']),
       ('sdk-host-sim',[SDK/'.sdk-tools/host_sim',SKIN/'plugins/Fatstack/build/native/fatstack.dylib','test','--seconds','3','--wav',OUT/'host-sim.wav'])]
 for name in ['pre-popup-new-core','meter-wake-current-new-core']:
  jobs.append(('sdk-'+name,[PY,SDK/'tools/build.py',BASE/name,'--target','native','--no-ui','--no-validate']))
 jobs += [
 ('core-checks',[PY,SKIN/'tests/run_core_checks.py','--sdk',SDK,'--output',OUT/'core-checks','--tests','core_sync','core_parity','features','autogain','meter_clipping','skin']),
 ('plugin-hosts',[PY,SKIN/'tests/run_plugin_hosts.py','--sdk',SDK,'--python',PY,
  '--old-v023',old/'fatstack-v0.2.3.dylib','--old-v024',old/'fatstack-v0.2.4.dylib','--old-meter-baseline',old/'fatstack-v0.2.10.dylib',
  '--audio-baseline',BASE/'meter-wake-current-new-core/build/native/fatstack.dylib','--audio-baseline-source',BASE/'meter-wake-current-new-core/src','--output',OUT/'plugin-hosts']),
 ('menu-checks',[PY,SKIN/'tests/run_menu_checks.py','--sdk',SDK,
  '--baseline',old/'fatstack-v0.2.13.dylib','--baseline-source',BASE/'legacy-v0213/src',
  '--prior-baseline',old/'fatstack-v0.2.15.dylib','--failed-baseline',old/'fatstack-v0.2.16.dylib',
  '--audio-baseline',BASE/'pre-popup-new-core/build/native/fatstack.dylib','--audio-baseline-source',BASE/'pre-popup-new-core/src','--output',OUT/'menu-checks'])]
 return [(n,list(map(str,c))) for n,c in jobs]
def main():
 p=argparse.ArgumentParser();p.add_argument('--run',action='store_true');a=p.parse_args()
 frozen=OUT/'SOURCE-FROZEN-BEFORE.json'
 if not frozen.exists():
  pins={str(p):sha(p) for p in source_files()}
  for p in [Path(__file__),OUT/'assemble.py',OUT/'legacy_gain_migration.inc',OUT/'ASSEMBLY.json',OUT/'layout_audit.py',OUT/'LAYOUT-AUDIT.json',SDK/'framework/mpc_plugin.h']:
   pins[str(p)]=sha(p)
  dump(frozen,{'time_ns':time.time_ns(),'files':pins,'rawDSP_process_changed':False,
   'declared_gates':['SDK native/ARM32/ARM64 build and validator','19 host-simulator checks','canonical/wrapper parity includingoffgridGainand±36','features/autogain/clipping/skinregressions','native/sanitized cachedUI,preset,meter,popup lifecycle withlegacyandnegativecontrols','dedicated Gain-state tests in state-tests, including strictparserfailure has noadditionalrepair; SDKpartialapplypreserved'],
   'source_changes':'UI20→UI21, approved9fileGain-leftlayout+31/72preview,Gain±36,normalizedGainforwarding,localexactlegacyv2Gainrepair,byteidenticalsharedhelpergeneration. No DSPprocess changes.',
   'no_device_install_publication_or_Git':True,'commands':commands()})
 def check():
  manifest=json.loads(frozen.read_text())['files'];bad=[p for p,h in manifest.items() if sha(Path(p))!=h];assert not bad,bad
 check()
 if not a.run:print('Source and commands frozen before build/audio.');return
 logs=OUT/'logs';logs.mkdir(exist_ok=True)
 env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1',ZIG_GLOBAL_CACHE_DIR=str(OUT/'cache/zig-global'),ZIG_LOCAL_CACHE_DIR=str(OUT/'cache/zig-local'))
 rows=[]
 for name,command in commands():
  print('START',name,flush=True);start=time.monotonic()
  with (logs/(name+'.log')).open('w') as stream:r=subprocess.run(command,cwd=PROJECT,env=env,stdout=stream,stderr=subprocess.STDOUT)
  rows.append({'stage':name,'command':command,'returncode':r.returncode,'seconds':time.monotonic()-start,'log_sha256':sha(logs/(name+'.log'))});dump(OUT/'PROGRESS.json',{'rows':rows});check();print('PASS' if not r.returncode else 'FAIL',name,flush=True)
  if r.returncode:dump(OUT/'FAILURE.json',{'rows':rows});raise SystemExit(r.returncode)
 dump(OUT/'RESULTS.json',{'all_stages_pass':True,'rows':rows,'source_unchanged':True,'no_installation_or_publication':True})
 print('All local UI21 integration checks pass; dedicated state tests are separate.',flush=True)

if __name__=='__main__':main()
