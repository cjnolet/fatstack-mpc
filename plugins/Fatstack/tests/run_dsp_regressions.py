#!/usr/bin/env python3
"""Test numerical forcing, overflow recovery and limiter wake without a reference plugin."""
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import tempfile

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--sdk-framework',type=Path,required=True)
p.add_argument('--sanitizers',action='store_true')
p.add_argument('--negative-controls',action='store_true')
a=p.parse_args()
plugin=Path(__file__).resolve().parents[1]
assert (a.sdk_framework/'mpc_plugin.h').is_file()
compiler=shutil.which('clang++') or shutil.which('c++')
assert compiler,'C++17 compiler required'
flags=[compiler,'-std=c++17','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-I'+str(a.sdk_framework.resolve())]
apple_headers=Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1')
if apple_headers.is_dir():flags+=['-isystem',str(apple_headers)]
tests=['anti_denormal','overflow_guard','limiter_knee_lifecycle']
results=[]
def run(command,expected_failure=None):
    q=subprocess.run(list(map(str,command)),capture_output=True,text=True,timeout=600)
    if expected_failure is None:assert q.returncode==0,q.stdout+q.stderr
    else:assert q.returncode!=0 and expected_failure in q.stderr,q.stdout+q.stderr
    return (q.stdout+q.stderr).strip()
with tempfile.TemporaryDirectory(prefix='fatstack-dsp-regressions-') as folder:
    out=Path(folder)
    for sanitized in ([False,True] if a.sanitizers else [False]):
        for test in tests:
            label=test+('-sanitized' if sanitized else '-native')
            options=['-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer'] if sanitized else ['-O2']
            run(flags+options+[plugin/'tests'/(test+'.cpp'),'-o',out/label])
            results.append(dict(test=label,passed=True,output=run([out/label])))
    if a.negative_controls:
        source=(plugin/'src/Fatstack.cpp').read_text()
        helper=(plugin/'src/DynamicsMath.h').read_text()
        mutations=[
            ('omit_callback_floor','anti_denormal',
             source.replace('static_cast<float>(static_cast<float>(x)+callbackFloor)','x'),helper,
             'first callback must use one negative Float floor'),
            ('omit_overflow_containment','overflow_guard',source,
             helper.replace('return finiteSample(input*gain);','return input*gain;'),
             'positive finite gain overflow must saturate'),
            ('omit_limiter_wake','limiter_knee_lifecycle',
             source.replace('            if(limitWasAsleep && limitAwake && limitQuiet>=static_cast<uint64_t>(sampleRate))kneeState=targetKnee;\n','')
                   .replace('            else if(limitWasAsleep && limitAwake)kneeState=replayShortWake(.9f,targetKnee,controlDecay,limitQuiet);\n',''),helper,
             'wake knee must snap after long silence or replay the CURRENT target'),
        ]
        for name,test,mutant,math,failure in mutations:
            assert mutant!=source or math!=helper,name
            variant=out/name
            shutil.copytree(plugin/'src',variant/'src')
            (variant/'src/Fatstack.cpp').write_text(mutant)
            (variant/'src/DynamicsMath.h').write_text(math)
            shutil.copytree(plugin/'tests',variant/'tests')
            run(flags+['-O2',variant/'tests'/(test+'.cpp'),'-o',variant/'test'])
            results.append(dict(test='negative-control/'+name,correctly_rejected=True,output=run([variant/'test'],failure)))
print(json.dumps(dict(all_pass=True,results=results),indent=2))
