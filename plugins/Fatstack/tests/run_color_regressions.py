#!/usr/bin/env python3
"""Build owned Color regressions; optional sanitizers and mutation controls.

No reference plugin, audio corpus, device, or network access is required.
Build outputs and temporary negative-control copies stay outside the source.
"""
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import tempfile

parser=argparse.ArgumentParser()
parser.add_argument('--sdk-framework',type=Path,required=True)
parser.add_argument('--sanitizers',action='store_true')
parser.add_argument('--negative-controls',action='store_true')
args=parser.parse_args()
root=Path(__file__).resolve().parent.parent
framework=args.sdk_framework.resolve()
assert (framework/'mpc_plugin.h').is_file(),framework
compiler=shutil.which('clang++')
assert compiler,'clang++ is required'
base=[compiler,'-std=c++17','-fno-fast-math','-ffp-contract=off','-fno-associative-math']
apple_cxx=Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1')
if apple_cxx.is_dir():base+=['-isystem',str(apple_cxx)]

def run(command,expect_failure=None):
    result=subprocess.run(list(map(str,command)),capture_output=True,text=True,timeout=600)
    if expect_failure is None:
        assert result.returncode==0,result.stdout+result.stderr
    else:
        assert result.returncode!=0,result.stdout+result.stderr
        assert expect_failure in result.stderr,result.stdout+result.stderr
    return result.stdout.strip() or result.stderr.strip()

results=[]
with tempfile.TemporaryDirectory(prefix='fatstack-color-regressions-') as temp:
    build=Path(temp)
    for name in ['color_ramp_header.cpp','color_filter_header.cpp']:
        run(base+['-fsyntax-only',root/'tests'/name])
        results.append(dict(test=name,passed=True))
    command=base+['-O2','-I',framework,root/'tests/color_regressions.cpp','-o',build/'regressions']
    run(command)
    results.append(dict(test='native',passed=True,output=run([build/'regressions'])))
    if args.sanitizers:
        command=base+['-O1','-g','-fsanitize=address,undefined','-fno-omit-frame-pointer',
                      '-I',framework,root/'tests/color_regressions.cpp','-o',build/'sanitized']
        run(command)
        results.append(dict(test='ASan/UBSan',passed=True,output=run([build/'sanitized'])))
    if args.negative_controls:
        original=(root/'src/Fatstack.cpp').read_text()
        mutations=[
            ('suppress_identity_forcing',
             '    double processColorFloat(double x,float bias) {',
             '    double processColorFloat(double x,float bias) {\n        if(c.b0==1. && c.b1==c.a1 && c.b2==c.a2 && x1==y1 && x2==y2){x2=y2=x1;x1=y1=x;return x;}',
             'identity passes tiny forcing'),
            ('store_biased_input_history',
             'x2=x1;x1=input;y2=y1;y1=y;return y;',
             'x2=x1;x1=current;y2=y1;y1=y;return y;',
             'forcing never enters clean input histories'),
            ('omit_finite_recovery',
             '        if (!std::isfinite(y)) { reset(); return 0; }',
             '',
             'multiply overflow returns finite zero'),
            ('reset_every_sleep',
             '                    if (colorPending) colorActive = false;',
             '                    colorActive = false;',
             'settled sleep preserves active epoch'),
            ('omit_resume_coefficient_copy',
             '        if(activation)ramp.resume(target);',
             '',
             'dirty resume removes previous coefficient debt'),
            ('omit_prebegin_dirty_reset',
             '                if(stage==2 && !idleGates[stage].awake && colorPending)colorActive=false;',
             '',
             'dirty wake clears stale histories before gate activation'),
        ]
        pending='            const bool colorPending = colorFrequencyState != frequencyTarget || colorGainState != gainTarget;'
        marker='            double a[2][64]={},b[2][64]={}; Controls p[64];'
        assert original.count(pending)==1 and original.count(marker)==1
        late=original.replace(pending+'\n','')
        late=late.replace(marker,pending+'\n'+marker)
        variants=[]
        for name,old,new,failure in mutations:
            assert original.count(old)==1,(name,original.count(old))
            variants.append((name,original.replace(old,new),failure))
        variants.append(('capture_dirty_after_absorption',late,'dirty list precedes scan absorption'))
        for name,source,failure in variants:
            variant=build/name;(variant/'src').mkdir(parents=True);(variant/'tests').mkdir()
            for file in (root/'src').glob('*.h'):shutil.copyfile(file,variant/'src'/file.name)
            (variant/'src/Fatstack.cpp').write_text(source)
            shutil.copyfile(root/'tests/color_regressions.cpp',variant/'tests/color_regressions.cpp')
            command=base+['-O2','-I',framework,variant/'tests/color_regressions.cpp','-o',variant/'regressions']
            run(command)
            output=run([variant/'regressions'],failure)
            results.append(dict(test='negative-control/'+name,correctly_rejected=True,output=output))
print(json.dumps(dict(all_pass=True,results=results),indent=2))
