#!/usr/bin/env python3
"""Bounded owned integration regressions; changes only the chosen output dir."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--source',type=Path,required=True)
p.add_argument('--sdk-framework',type=Path,required=True)
p.add_argument('--forcing-helper',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
here=Path(__file__).resolve().parent
a.output.mkdir(parents=True,exist_ok=True)
source=a.source.resolve()
names=['Fatstack.cpp']+sorted(x.name for x in source.glob('*.h'))
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
pins={name:digest(source/name) for name in names}
snapshot=a.output/'source'
snapshot.mkdir(exist_ok=True)
for name in names:shutil.copy2(source/name,snapshot/name)
flags=[shutil.which('clang++') or 'c++','-std=c++17','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-I'+str(a.sdk_framework.resolve()),'-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-DFORCING_HELPER='+json.dumps(str(a.forcing_helper.resolve()))]
rows=[]
def check(label,variant,sanitized=False,reject=False):
    exe=a.output/label
    options=['-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer'] if sanitized else ['-O2']
    cmd=flags+options+['-DFATSTACK_SOURCE='+json.dumps(str((variant/'Fatstack.cpp').resolve())),str(here/'control_contracts.cpp'),'-o',str(exe)]
    compile=subprocess.run(cmd,capture_output=True,text=True,timeout=120)
    (a.output/(label+'-build.log')).write_text(compile.stdout+compile.stderr)
    if compile.returncode:raise RuntimeError(label+' build failed: '+compile.stderr)
    run=subprocess.run([str(exe.resolve())],capture_output=True,text=True,timeout=120)
    (a.output/(label+'.log')).write_text(run.stdout+run.stderr)
    okay=(run.returncode!=0 and 'FAIL after ' in run.stderr) if reject else run.returncode==0
    rows.append(dict(label=label,expected_rejection=reject,passed=okay,returncode=run.returncode,output=(run.stdout+run.stderr).strip(),executable_sha256=digest(exe)))
    if not okay:raise RuntimeError(label+' unexpected result: '+run.stdout+run.stderr)
check('native',snapshot)
check('sanitized',snapshot,True)

def mutation(name,file,old,new):
    variant=a.output/name
    shutil.copytree(snapshot,variant,dirs_exist_ok=True)
    path=variant/file;text=path.read_text()
    assert text.count(old)==1,(name,text.count(old))
    path.write_text(text.replace(old,new))
    return variant
collapsed=mutation('negative-collapsed-target','ControlTargets.h',
    'volatile float product=percent*39.f;\n    volatile float scaled=product*.01f;\n    return 1.f+scaled;',
    'return 1.f+percent*.39f;')
check('negative-collapsed-target-test',collapsed,reject=True)
unfused=mutation('negative-unfused-step','Fatstack.cpp',
    'const float next = std::fma(decay, state - target, target);',
    'volatile float product=decay*(state-target);\n    const float next=product+target;')
check('negative-unfused-step-test',unfused,reject=True)
serial=mutation('negative-serial-wake','Fatstack.cpp',
    'if(inputLazyWake)inputWakeDecay=fatstackControls::elapsedDecay(controlDecay,gainQuiet+1);',
    'if(inputLazyWake)inputWakeDecay=controlDecay;')
path=serial/'Fatstack.cpp';text=path.read_text();old='if(gainWasAsleep && gainAwake)inputGainState=inputLazyWake?0.f:static_cast<float>(targetInputGain);'
assert text.count(old)==1
path.write_text(text.replace(old,'if(gainWasAsleep && gainAwake){inputGainState=inputLazyWake?0.f:static_cast<float>(targetInputGain);if(inputLazyWake)for(uint64_t i=0;i<gainQuiet;++i)inputGainState=smoothFloat(inputGainState,static_cast<float>(targetInputGain),controlDecay);}'))
check('negative-serial-wake-test',serial,reject=True)
aliased=mutation('negative-envelope-alias','Fatstack.cpp',
    'const bool envelopeAwake=compressorEnvelopeGate.begin(a[0],a[1],count);',
    'const bool envelopeAwake=idleGates[4].begin(a[0],a[1],count);')
check('negative-envelope-alias-test',aliased,reject=True)
prealias=a.output/'negative-pre-limiter-alias'
shutil.copytree(snapshot,prealias,dirs_exist_ok=True)
path=prealias/'Fatstack.cpp';text=path.read_text();assert text.count('idleGates[5]')==2
path.write_text(text.replace('idleGates[5]','idleGates[6]'))
check('negative-pre-limiter-alias-test',prealias,reject=True)
after={name:digest(source/name) for name in names}
result=dict(all_pass=all(x['passed'] for x in rows),candidate_directory=str(source),source_sha256=pins,source_pins_unchanged=pins==after,forcing_helper_sha256=digest(a.forcing_helper),test_sha256=digest(here/'control_contracts.cpp'),runner_sha256=digest(Path(__file__)),rows=rows)
(a.output/'TEST-RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
assert result['source_pins_unchanged']
print(json.dumps(result,indent=2))
