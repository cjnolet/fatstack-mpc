#!/usr/bin/env python3
"""Retain generic monitor failure; run existing UI-aware and integration checks."""
from pathlib import Path
import hashlib,importlib.util,json,os,re,subprocess,time
OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('ui21_validation',OUT/'validate.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def monitor_failure(text):
 rows=re.findall(r'^FAIL  (.*)$',text,re.M)
 expected=[r'param 7 "In L":',r'param 8 "In R":',r'param 9 "Out L":',r'param 10 "Out R":',r'state round-trip: 4 parameter\(s\) did not come back']
 return len(rows)==5 and all(re.match(p,x) for p,x in zip(expected,rows))
def main():
 old=m.UI20/'mpc-skin/plugins/Fatstack/build/native/fatstack.dylib'
 current=m.SKIN/'plugins/Fatstack/build/native/fatstack.dylib'
 initial=json.loads((OUT/'FAILURE.json').read_text());assert initial['rows'][-1]['stage']=='sdk-host-sim'
 assert monitor_failure((OUT/'logs/sdk-host-sim.log').read_text())
 pins={str(p):sha(p) for p in [Path(__file__),OUT/'FAILURE.json',OUT/'logs/sdk-host-sim.log',old,current]}
 jobs=[('generic-sdk-UI20-monitor-control',[m.SDK/'.sdk-tools/host_sim',old,'test','--seconds','3'])]+m.commands()[3:]
 dump(OUT/'CONTINUATION-FROZEN-BEFORE.json',{'files':pins,'reason':'Generic SDK host renders after state restore then compares live nonautomatable meters as persistent controls. Preserve its exact four-monitor failure, reproduce on unchanged UI20, then use unchanged established meter-aware host with all seven persistent controls checked. No product or source change.','jobs':[(n,list(map(str,c))) for n,c in jobs]})
 env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1',ZIG_GLOBAL_CACHE_DIR=str(OUT/'cache/zig-global'),ZIG_LOCAL_CACHE_DIR=str(OUT/'cache/zig-local'))
 records=[]
 for name,command in jobs:
  command=list(map(str,command));print('START',name,flush=True);start=time.monotonic()
  with (OUT/'logs'/(name+'.log')).open('w') as stream:r=subprocess.run(command,cwd=m.PROJECT,env=env,stdout=stream,stderr=subprocess.STDOUT)
  output=(OUT/'logs'/(name+'.log')).read_text()
  ok=(r.returncode!=0 and monitor_failure(output)) if name=='generic-sdk-UI20-monitor-control' else r.returncode==0
  records.append({'stage':name,'command':command,'returncode':r.returncode,'status':'PASS' if ok else 'FAIL','seconds':time.monotonic()-start,'log_sha256':sha(OUT/'logs'/(name+'.log'))})
  dump(OUT/'CONTINUATION-PROGRESS.json',{'rows':records});assert all(sha(Path(p))==h for p,h in pins.items())
  frozen=json.loads((OUT/'SOURCE-FROZEN-BEFORE.json').read_text())['files'];assert all(sha(Path(p))==h for p,h in frozen.items())
  print('PASS' if ok else 'FAIL',name,flush=True)
  if not ok:dump(OUT/'CONTINUATION-FAILURE.json',{'rows':records});raise SystemExit(1)
 dump(OUT/'RESULTS.json',{'approved_integration_stages_pass':True,'generic_SDK_monitor_failure_retained':True,'rows':initial['rows'][:2]+records,'unchanged_meter_aware_host_checks_all7_persistent_controls':True,'source_unchanged':True,'no_installation_publication_or_Git':True})
 print('PASS UI21 integration; unmodified generic monitor-state failure remains disclosed.',flush=True)
if __name__=='__main__':main()
