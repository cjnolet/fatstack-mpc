#!/usr/bin/env python3
"""Freeze source, math, controls/artifacts and runner before candidate compile."""
import pathlib,subprocess,sys
sys.dont_write_bytecode=True
import runner as d
OUT=d.OUT
def main():
    assert not (OUT/'FROZEN-BEFORE-BUILD.json').exists()
    assert not (OUT/'H1.dylib').exists() and not (OUT/'renders').exists() and not (OUT/'ROOT-GO.json').exists()
    rows=d.records();binding=d.read(OUT/'ARTIFACT-BINDINGS.json');math=d.read(OUT/'MATH-PROVENANCE.json')
    d.verify(binding['provenance_files']);d.verify(math['files'])
    assert d.sha(binding['H0_library'])==binding['H0_library_sha256']
    assert binding['raw_source_sha256']=='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
    src=OUT/'sources/H1'
    command=['/usr/bin/clang++','-std=c++17','-O3','-ffp-contract=off','-fno-fast-math','-DNDEBUG',
      '-arch','arm64','-mmacosx-version-min=11.0','-fvisibility=hidden','-shared','-dynamiclib',
      '-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk',
      '-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
      '-I'+str(src/'framework'),str(src/'bridge.cpp'),'-o',str(OUT/'H1.dylib')]
    compiler=pathlib.Path(subprocess.check_output(['/usr/bin/xcrun','--find','clang++'],text=True).strip()).resolve()
    files=d.inventory(OUT)|binding['provenance_files']|math['files']
    files[binding['H0_library']]=d.sha(binding['H0_library'])
    for r in rows:
        for k in ['input','reference','golden_H0']:
            if r.get(k):assert d.sha(r[k])==r[k+'_sha256'];files[r[k]]=r[k+'_sha256']
    for q in [compiler,pathlib.Path(sys.executable).resolve()]:files[str(q)]=d.sha(q)
    d.dump(OUT/'FROZEN-BEFORE-BUILD.json',{'status':'BEFORE_CANDIDATE_COMPILE_LOAD_OR_OUTPUT',
      'files':files,'H1_compile_command':command,'records':88,'native_outputs_after_GO':176,
      'H0_reused_goldens':79,'H0_new_Color_controls':9,
      'H0_source_sha256':binding['raw_source_sha256'],'H1_source_sha256':binding['H1_source_sha256'],
      'compiler':str(compiler),'python':str(pathlib.Path(sys.executable).resolve()),
      'candidate_version_private':210,'no_VST3_build':True,'no_reference_renders':True,
      'no_production_Git_MPC_changes':True,
      'root_GO_after_compile':'Bindsource_freeze_sha256andcompiled_lock_sha256;allowstages render-H0,render-H1,analyze.'})
    print('BeforebuildfreezeSHA',d.sha(OUT/'FROZEN-BEFORE-BUILD.json'),'dependencies',len(files))
if __name__=='__main__':main()

