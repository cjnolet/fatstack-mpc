#!/usr/bin/env python3
"""Persist exact own sanitizer pairs and a flushed stage-diagnostic host."""
from pathlib import Path
import difflib
import hashlib
import json
import subprocess

OUT=Path(__file__).resolve().parent
PROJECT=OUT/'project'
DEST=OUT/'asan-persistent'
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
 DEST.mkdir()
 source=PROJECT/'mpc-skin/tests/oversampling_menu_host.cpp';s=source.read_text();t=s
 needle=' try {\n';assert t.count(needle)==1;t=t.replace(needle,' try {\n    std::cout.setf(std::ios::unitbuf);\n    std::cerr<<"TRACE main entered\\n";\n')
 t=t.replace('    popupChecks(entry,false); popupChecks(entry,true);','    std::cerr<<"TRACE callback-cache popup suite\\n";popupChecks(entry,false);\n    std::cerr<<"TRACE display-refresh popup suite\\n";popupChecks(entry,true);\n    std::cerr<<"TRACE popup suites complete\\n";')
 t=t.replace('    if (argc>=3) {','    std::cerr<<"TRACE legacy13 and same-core audio\\n";\n    if (argc>=3) {')
 t=t.replace('    if(argc>=4) {','    std::cerr<<"TRACE legacy15\\n";\n    if(argc>=4) {')
 t=t.replace('    if(argc>=5) {','    std::cerr<<"TRACE legacy16\\n";\n    if(argc>=5) {')
 t=t.replace('    dlclose(library);return 0;','    std::cerr<<"TRACE final dlclose\\n";\n    dlclose(library);return 0;')
 (DEST/'host.cpp').write_text(t)
 (DEST/'host.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),t.splitlines(True),fromfile='frozen full menu host',tofile='flushed stage diagnostics only')))
 common=['clang++','-std=c++17','-O2','-g','-ffp-contract=off','-fno-omit-frame-pointer','-fvisibility=hidden','-fvisibility-inlines-hidden','-fsanitize=address,undefined',
  '-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK/'framework')]
 sources={'current':PROJECT/'mpc-skin/plugins/Fatstack/src/Fatstack.cpp','legacy':PROJECT/'baselines/legacy-v0213/src/Fatstack.cpp','audio':PROJECT/'baselines/pre-popup-new-core/src/Fatstack.cpp'}
 builds=[]
 for name,path in sources.items():
  command=common+['-shared','-dynamiclib',str(path),'-o',str(DEST/(name+'.dylib'))]
  r=subprocess.run(command,capture_output=True,text=True);(DEST/(name+'-compile.log')).write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
  builds.append({'command':command,'binary_sha256':sha(DEST/(name+'.dylib'))})
 command=common+[str(DEST/'host.cpp'),'-o',str(DEST/'host-sanitized')]
 r=subprocess.run(command,capture_output=True,text=True);(DEST/'host-compile.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
 argv=[str(DEST/'host-sanitized'),str(DEST/'current.dylib'),str(DEST/'legacy.dylib'),str(PROJECT/'baselines/legacy-binaries/fatstack-v0.2.15.dylib'),str(PROJECT/'baselines/legacy-binaries/fatstack-v0.2.16.dylib'),str(DEST/'audio.dylib')]
 paths=[Path(__file__),source,*sources.values(),*list(DEST.iterdir())]
 (DEST/'FROZEN-BEFORE.json').write_text(json.dumps({'before_debug_execution':True,'argv':argv,'builds':builds,'files':{str(p):sha(p) for p in paths if p.is_file()},
  'scope':'Own host/plugin only. Host changes only flush and stage diagnostics; full suite unchanged. No production source change. Debug symbols added to identical sanitizer flags.'},indent=2)+'\n')
 print(json.dumps(argv,indent=2))

if __name__=='__main__':main()
