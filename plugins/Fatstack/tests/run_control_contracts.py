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
def check(label,variant,sanitized=False,reject=False,expected_failure=None):
    exe=a.output/label
    options=['-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer'] if sanitized else ['-O2']
    cmd=flags+options+['-DFATSTACK_SOURCE='+json.dumps(str((variant/'Fatstack.cpp').resolve())),str(here/'control_contracts.cpp'),'-o',str(exe)]
    compile=subprocess.run(cmd,capture_output=True,text=True,timeout=120)
    (a.output/(label+'-build.log')).write_text(compile.stdout+compile.stderr)
    if compile.returncode:raise RuntimeError(label+' build failed: '+compile.stderr)
    run=subprocess.run([str(exe.resolve())],capture_output=True,text=True,timeout=120)
    (a.output/(label+'.log')).write_text(run.stdout+run.stderr)
    okay=(run.returncode==1 and 'FAIL after ' in run.stderr and (expected_failure is None or expected_failure in run.stderr)) if reject else run.returncode==0
    rows.append(dict(label=label,expected_rejection=reject,expected_failure=expected_failure,compile_returncode=compile.returncode,passed=okay,returncode=run.returncode,output=(run.stdout+run.stderr).strip(),executable_sha256=digest(exe),variant_source_sha256={name:digest(variant/name) for name in names}))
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
check('negative-collapsed-target-test',collapsed,reject=True,expected_failure='makeup must round multiply39, multiply.01, then add1')
unfused=mutation('negative-unfused-step','Fatstack.cpp',
    'const float next = std::fma(decay, state - target, target);',
    'volatile float product=decay*(state-target);\n    const float next=product+target;')
check('negative-unfused-step-test',unfused,reject=True,expected_failure='elapsed wake must perform one Float difference and FMA')
serial=mutation('negative-serial-wake','Fatstack.cpp',
    'const float inputWakeDecay=gainAwake?fatstackControls::elapsedDecay(controlDecay,inputSleepFrames+1):controlDecay;',
    'if(gainAwake)for(uint64_t i=0;i<inputSleepFrames;++i)inputGainState=smoothFloat(inputGainState,static_cast<float>(targetInputGain),controlDecay);\n            const float inputWakeDecay=controlDecay;')
check('negative-serial-wake-test',serial,reject=True,expected_failure='input Gain first wake must use elapsed decay from retained state')
aliased=mutation('negative-envelope-alias','Fatstack.cpp',
    'const bool envelopeAwake=compressorEnvelopeGate.begin(a[0],a[1],count);',
    'const bool envelopeAwake=idleGates[4].begin(a[0],a[1],count);')
check('negative-envelope-alias-test',aliased,reject=True,expected_failure='sleeping envelope must freeze while makeup node continues active')
prealias=a.output/'negative-pre-limiter-alias'
shutil.copytree(snapshot,prealias,dirs_exist_ok=True)
path=prealias/'Fatstack.cpp';text=path.read_text();assert text.count('idleGates[5]')==2
path.write_text(text.replace('idleGates[5]','idleGates[6]'))
check('negative-pre-limiter-alias-test',prealias,reject=True,expected_failure='cold quiet must count every silent frame independently')

# Each variant must compile successfully, then fail a specific runtime
# invariant. A missing mutation anchor or compiler error is an infrastructure
# failure and is never counted as a successful negative control.
variants=[
('compressor-debt','fatstackControls::elapsedDecay(controlDecay,thresholdSleepFrames+1)',
 'fatstackControls::elapsedDecay(controlDecay,makeupSleepFrames+1)',
 'threshold wake must use compressor debt independently of makeup activity'),
('makeup-input','const bool makeupAwake=idleGates[4].begin(preMakeup[0],preMakeup[1],count);',
 'const bool makeupAwake=idleGates[4].begin(a[0],a[1],count);',
 'makeup must wake from compressed output, never compressor input'),
('missing-pending-reset','if (!compressorEnvelopeGate.awake && thresholdPending)',
 'if (false)',
 'dirty wake must clear old envelope before its first detector update'),
('premature-pending-reset','if (envelopeAwake && compressorResetPending)',
 'if (compressorResetPending)',
 'sleeping dirty threshold must retain reset intent without audio'),
('poststep-dirty','const bool thresholdPending = thresholdState != targetThreshold;',
 'const bool thresholdPending = smoothFloat(thresholdState,targetThreshold,controlDecay) != targetThreshold;',
 'current!=target must request reset before smoothing can erase dirty evidence'),
('unconditional-wake-reset','if(envelopeAwake)thresholdSleepFrames=0;else thresholdSleepFrames+=static_cast<uint64_t>(count);',
 'if(envelopeAwake && thresholdSleepFrames>0)envelope=0;\n            if(envelopeAwake)thresholdSleepFrames=0;else thresholdSleepFrames+=static_cast<uint64_t>(count);',
 'unchanged-target wake must preserve detector memory regardless of expiry'),
('boundary-skip','if(envelopeAwake)envelope=fatstackDynamics::envelope(envelope,level);',
 'if(envelopeAwake && compressorEnvelopeGate.quiet+count<static_cast<uint64_t>(sampleRate))envelope=fatstackDynamics::envelope(envelope,level);',
 'awake envelope must perform its final frame before sleeping'),
('mains-resets','if(opcode==effMainsChanged && value!=0)return 0;',
 'if(false)return 0;',
 'mains/block immediate continuity Input Gain'),
('block-reprepares','else if(opcode==effSetBlockSize)processor->deferSdkPrepare();',
 'else if(opcode==effSetBlockSize){}',
 'mains/block next complete callback must equal uninterrupted graph'),
('rate-full-reset','void publicRateNotify(double rate) {\n        if(!preparedOnce)return;',
 'void publicRateNotify(double rate) {\n        if(!preparedOnce)return;reset();',
 'rate immediate continuity Input Gain'),
('sleep-reset-input','if(gainAwake)inputSleepFrames=0;else inputSleepFrames+=static_cast<uint64_t>(count);',
 'if(gainAwake)inputSleepFrames=0;else {inputSleepFrames+=static_cast<uint64_t>(count);inputGainState=0;}',
 'sleep retains nondefault Input Gain state'),
('wake-quiet-debt','fatstackControls::elapsedDecay(controlDecay,inputSleepFrames+1)',
 'fatstackControls::elapsedDecay(controlDecay,idleGates[3].quiet+1)',
 'input Gain first wake must use elapsed decay from retained state'),
('rate-asleep-clocks','const double previousRate=sampleRate;',
 'inputSleepFrames=thresholdSleepFrames=makeupSleepFrames=kneeSleepFrames=0;const double previousRate=sampleRate;',
 'changed rate retains asleep elapsed frame counts'),
('color-prebegin-pending','if(stage==2 && !idleGates[stage].awake && colorPending)colorActive=false;',
 'if(false)colorActive=false;',
 'dirty sleeping Color resets activity before hot begin scan'),
('rate-current-color','fatstackColor::peaking(sampleRate,colorFrequencyState,colorGainState,.71f)',
 'fatstackColor::peaking(sampleRate,40.f,0.f,.71f)',
 'same rate reuses last requested Color coefficients; changed rate uses CURRENT controls'),
]
for name,old,new,expected in variants:
    variant=mutation('negative-'+name,'Fatstack.cpp',old,new)
    check('negative-'+name+'-test',variant,reject=True,expected_failure=expected)

after={name:digest(source/name) for name in names}
result=dict(all_pass=all(x['passed'] for x in rows),candidate_directory=str(source),source_sha256=pins,source_pins_unchanged=pins==after,forcing_helper_sha256=digest(a.forcing_helper),test_sha256=digest(here/'control_contracts.cpp'),runner_sha256=digest(Path(__file__)),sdk_header_sha256=digest(a.sdk_framework/'mpc_plugin.h'),compiler=flags[0],rows=rows)
(a.output/'TEST-RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
assert result['source_pins_unchanged']
print(json.dumps(result,indent=2))
