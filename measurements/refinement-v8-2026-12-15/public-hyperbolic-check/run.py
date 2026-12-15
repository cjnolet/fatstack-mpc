#!/usr/bin/env python3
"""One public-math diagnostic; no audio, coefficient fit or product changes."""
import hashlib
import json
from pathlib import Path
import subprocess

OUT=Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x): p.write_text(json.dumps(x,indent=2)+'\n')

assert not (OUT/'FROZEN-BEFORE.json').exists()
source_files=[Path(__file__),OUT/'check.cpp',OUT/'PUBLIC-PROVENANCE.json',*sorted((OUT/'public').glob('*.h'))]
provenance=json.loads((OUT/'PUBLIC-PROVENANCE.json').read_text())
for row in provenance['sources']:
    data=(OUT/'public'/row['file']).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==row['git_blob']
command=['clang++','-std=c++17','-O3','-ffp-contract=off','-fno-fast-math',
         '-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
         str(OUT/'check.cpp'),'-o',str(OUT/'check')]
files={str(p.relative_to(OUT)):sha(p) for p in source_files}
dump(OUT/'FROZEN-BEFORE.json',{
    'before_public_math_output':True,
    'question':'Does nominal RBJ bandwidth1.9 combined with either published scalar fastapprox sinh function mathematically reduce to the existing coarse effective bandwidth1.893?',
    'scope':'Three declared math functions, one nominal bandwidth, three rates/four frequencies. No parameter fit, audio render, plugin inspection, DSP source or setting change.',
    'limits':'The existing1.893 is a coarse model parameter, not a directly observed reference internal constant. This cannot reject arbitrary joint gain/trig/control models or identify the reference implementation.',
    'files':files,'command':command,'compiler_version':subprocess.check_output(['clang++','--version'],text=True)})
build=subprocess.run(command,capture_output=True,text=True)
(OUT/'compile.log').write_text(build.stdout+build.stderr)
build.check_returncode()
dump(OUT/'BUILD-BEFORE.json',{'before_public_math_output':True,'binary_sha256':sha(OUT/'check'),
                             'compile_log_sha256':sha(OUT/'compile.log')})
result=subprocess.run([str(OUT/'check')],capture_output=True,text=True)
result.check_returncode()
(OUT/'RESULTS.csv').write_text(result.stdout)
for name,expected in files.items(): assert sha(OUT/name)==expected,name
print(result.stdout)
