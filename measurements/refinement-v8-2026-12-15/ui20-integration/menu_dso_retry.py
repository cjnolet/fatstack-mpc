#!/usr/bin/env python3
"""Full menu-suite replay with ASan fixture image lifetime isolated."""
from pathlib import Path
import hashlib
import json
import os
import subprocess

OUT=Path(__file__).resolve().parent
PROJECT=OUT/'project'
CPP=PROJECT/'mpc-skin/tests/oversampling_menu_host.cpp'
RUNNER=PROJECT/'mpc-skin/tests/run_menu_checks.py'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')

def check_sources():
 pybackup=OUT/'run_menu_checks-before-visibility.py';cppbackup=OUT/'oversampling_menu_host-before-dso-retention.cpp'
 before="common=['clang++','-std=c++17','-O2','-ffp-contract=off','-fno-omit-frame-pointer',"
 after="common=['clang++','-std=c++17','-O2','-ffp-contract=off','-fno-omit-frame-pointer','-fvisibility=hidden','-fvisibility-inlines-hidden',"
 assert pybackup.read_text().replace(before,after)==RUNNER.read_text()
 helper='''// macOS ASan retains global descriptors for instrumented images. Keep fixture
// images mapped until process exit so a later historical DSO cannot reuse their
// poisoned ranges/descriptors. Every effect still closes and joins its worker;
// native builds retain the original dlclose coverage.
static void unloadLibrary(void* library) {
#if defined(__has_feature)
#if __has_feature(address_sanitizer)
    (void)library;
    return;
#endif
#endif
    dlclose(library);
}
'''
 expected=cppbackup.read_text().replace('dlclose(', 'unloadLibrary(').replace('static void require(bool ok, const char* message)',helper+'static void require(bool ok, const char* message)')
 assert expected==CPP.read_text()
 changes={str(RUNNER):{sha(pybackup),sha(RUNNER)},str(CPP):{sha(cppbackup),sha(CPP)}}
 snapshots=[(OUT/'CONTAINMENT-SNAPSHOT.json','code_assets_baselines'),(OUT/'CONTINUATION-FROZEN-BEFORE.json','files'),(OUT/'MENU-VISIBILITY-FROZEN-BEFORE.json','files')]
 for file,key in snapshots:
  for name,h in json.loads(file.read_text())[key].items():
   p=Path(name) if name.startswith('/') else PROJECT/name
   if str(p) in changes:assert h in changes[str(p)]
   else:assert sha(p)==h,str(p)

def main():
 check_sources();assert not (OUT/'MENU-DSO-FROZEN-BEFORE.json').exists()
 command=json.loads((OUT/'MENU-VISIBILITY-FROZEN-BEFORE.json').read_text())['command'].copy();command[command.index('--output')+1]=str(OUT/'menu-checks-retry2')
 paths=[Path(__file__),CPP,RUNNER,OUT/'oversampling_menu_host-before-dso-retention.cpp',OUT/'MENU-ASAN-DSO-LIFETIME.patch',
  OUT/'MENU-VISIBILITY-RUN.json',OUT/'asan-persistent/lldb-backtrace.log',OUT/'asan-persistent/LLDB-BACKTRACE-RUN.json']
 dump(OUT/'MENU-DSO-FROZEN-BEFORE.json',{'before_retry_outputs':True,'files':{str(p):sha(p) for p in paths},'command':command,
  'only_new_change':'ASan fixture retains all library mappings until process exit; every effect still closes/joins workers. Native fixture still calls dlclose. Global ASan checks fully enabled; timing/state/audio gates unchanged.',
  'cause_evidence':'LLDB: ASan GetGlobalsForAddress faults at an unmapped descriptor while wrap___bzero intercepts actual legacy0.2.15 static Tables constructor, after instrumented13/audio DSOs were unloaded. Visibility alone did not fix it.',
  'production_changed':False,'root_approved_before_retry':True})
 env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
 with (OUT/'logs/menu-checks-retry2.log').open('w') as log:r=subprocess.run(command,cwd=PROJECT,env=env,stdout=log,stderr=subprocess.STDOUT)
 check_sources();assert all(sha(p)==h for p,h in json.loads((OUT/'MENU-DSO-FROZEN-BEFORE.json').read_text())['files'].items())
 dump(OUT/'MENU-DSO-RUN.json',{'returncode':r.returncode,'log_sha256':sha(OUT/'logs/menu-checks-retry2.log')});assert r.returncode==0
 initial=json.loads((OUT/'RUN-FAILURE.json').read_text())['rows'];continuation=json.loads((OUT/'CONTINUATION-FAILURE.json').read_text())['rows']
 dump(OUT/'RUN-RESULTS.json',{'all_stages_pass':True,'rows':[q for q in initial+continuation if q['returncode']==0]+[{'stage':'menu-checks-retry2','command':command,'returncode':0}],
  'preserved_failures':['RUN-FAILURE.json','plugin-hosts/results.json','CONTINUATION-FAILURE.json','menu-checks/results.json','MENU-VISIBILITY-RUN.json','menu-checks-retry1/results.json'],
  'production_source_assets_unchanged':True,'full_menu_suite_including_legacy_loading':True,'ASan_global_checks_enabled':True,
  'native_DSO_unload_and_all_effect_teardown_retained':True,'ASan_fixture_DSOs_retained_to_process_exit':True,'no_device_Git_or_publication':True})
 print('PASS complete native+ASan menu suite including actual legacy loading, current teardown and exact same-core audio.',flush=True)

if __name__=='__main__':main()
