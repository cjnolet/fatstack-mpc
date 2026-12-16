#!/usr/bin/env python3
"""Additive, parameter-only coverage for old unfused Gain mapping recognition."""
import hashlib
import json
from pathlib import Path
import subprocess
import time
import os

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[3]
SDK=PROJECT.parent/'mpc-plugin-builder-sdk'
SOURCE=HERE.parent/'project/mpc-skin/plugins/Fatstack/src'
NATIVE=HERE.parent/'project/mpc-skin/plugins/Fatstack/build/native/fatstack.dylib'
OUT=HERE/'unfused-supplement'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    OUT.mkdir(exist_ok=False)
    common=['clang++','-std=c++17','-O2','-ffp-contract=off','-fno-fast-math','-fno-omit-frame-pointer','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK/'framework'),'-I'+str(SOURCE)]
    san=['-fsanitize=address,undefined,float-cast-overflow']
    commands=[common+[str(HERE/'unfused_supplement.cpp'),'-o',str(OUT/'host')],[str(OUT/'host'),str(NATIVE),str(OUT/'native-results.json')],common+san+[str(HERE/'unfused_supplement.cpp'),'-o',str(OUT/'host-sanitized')],[str(OUT/'host-sanitized'),str(HERE/'attempt2/ui21-sanitized.dylib'),str(OUT/'sanitized-results.json')]]
    paths=[Path(__file__),HERE/'unfused_supplement.cpp',HERE/'state_host.cpp',SDK/'framework/mpc_plugin.h',SDK/'framework/mpc_vst2_abi.h',NATIVE,HERE/'attempt2/ui21-sanitized.dylib']+[SOURCE/n for n in ['Fatstack.cpp','FatstackCore.h','FastApproxMath.h','FloatGainMapping.h']]
    frozen={str(p):sha(p) for p in paths}
    (OUT/'FROZEN-BEFORE.json').write_text(json.dumps({'time_ns':time.time_ns(),'reason':'Primary old-unfused .5+1 case correctly overlaps the new unfused image and does not exercise an eligible old-unfused-only repair. Add this deterministic full old-word selection without changing the primary source or results.','scope':'Constructed old-unfused MPCPv2 Gain records only; no audio or reference interaction.','files':frozen,'commands':commands},indent=2)+'\n')
    env=os.environ.copy();env['ASAN_OPTIONS']='detect_leaks=0'
    records=[]
    for i,c in enumerate(commands):
        with (OUT/f'command-{i}.log').open('w') as f:p=subprocess.run(c,stdout=f,stderr=subprocess.STDOUT,env=env,cwd=HERE)
        records.append({'command':c,'exit_code':p.returncode})
        if p.returncode:break
    unchanged=all(sha(Path(p))==h for p,h in frozen.items())
    result={'status':'PASS' if len(records)==4 and all(x['exit_code']==0 for x in records) and unchanged else 'FAIL','frozen_inputs_unchanged':unchanged,'commands':records}
    (OUT/'RESULTS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));raise SystemExit(result['status']!='PASS')

if __name__=='__main__':main()
