#!/usr/bin/env python3
"""Bind finished candidate metadata, final signature and native build; NO AUDIO."""
import hashlib
import json
from pathlib import Path
import plistlib
import re
import shutil
import subprocess

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
CANDIDATE=OUT.parent/'unity-candidate'
PROJECT=CANDIDATE/'project'
BUNDLE=PROJECT/'build-mac/FATSTACK_artefacts/Release/VST3/Fatstack.vst3'
OLD=ROOT/'dist/0.2.7/FATSTACK.vst3'
REFERENCE=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
HOST=ROOT/'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
SDK=ROOT.parent/'mpc-plugin-builder-sdk/framework'
SOURCE=PROJECT/'plugins/Fatstack/src/Fatstack.cpp'
SOURCE_SHA='3f53c1836f6db809ad06b54a6d879a044a6ec0235cca815382773bee091ae3e1'
INPUT_SHA='3ac8d387f2bec2a18f81b8034f7b76e5b3386991f41ca5b6d641b491cba0119a'
REVISION_SHA='0811ff03ba8b436c6c8cfc8924b04a703e8ec6e58f94a2523b325a13a96b467f'
SELECTOR_SHA='de382270ed5b7331a74b62c537a396af42ca3bc67e43dd56b3ba8ae3f5e6fe24'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text())
def dump_new(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def files(folder):return {str(p):sha(p) for p in sorted(folder.rglob('*')) if p.is_file()}
def run(command,check=True):
    result=subprocess.run(command,capture_output=True,text=True)
    if check:result.check_returncode()
    return {'command':command,'returncode':result.returncode,'stdout':result.stdout,'stderr':result.stderr}
def module(bundle):
    raw=(bundle/'Contents/Resources/moduleinfo.json').read_text()
    return json.loads(re.sub(r',\s*([}\]])',r'\1',raw))


def main():
    assert not (OUT/'FROZEN-BEFORE.json').exists() and not (OUT/'renders').exists()
    assert sha(OUT/'INPUTS-PLANS-FROZEN.json')==INPUT_SHA
    assert sha(OUT/'planrev1/FROZEN-PLANREV1.json')==REVISION_SHA
    assert sha(OUT/'PLAN-SELECTOR-REV1.json')==SELECTOR_SHA
    revision=read(OUT/'planrev1/FROZEN-PLANREV1.json')
    for path,digest in revision['files'].items():assert sha(path)==digest,path
    source_lock=read(CANDIDATE/'SOURCE-FROZEN-BEFORE-BUILD.json')
    for path,digest in source_lock['files'].items():assert sha(CANDIDATE/path)==digest,path
    assert sha(SOURCE)==SOURCE_SHA==source_lock['candidate_source_sha256']
    normalized=SOURCE.read_text().replace('info.name = "Fatstack"; info.vendor = "FreqHeads";',
                                        'info.name = "FATSTACK"; info.vendor = "Corey Nolet";')
    assert hashlib.sha256(normalized.encode()).hexdigest()=='f1097e6bd044fddc6da77bff05c4562a4b99e90dd7ab70f213fd3588ad242119'
    adapter=PROJECT/'desktop/PluginProcessor.cpp'
    old_adapter=adapter.read_text().replace('return "Fatstack";','return "FATSTACK";')
    assert hashlib.sha256(old_adapter.encode()).hexdigest()=='9dfd6ca5538d1c3bfdd1eb94b2cdb39c750ffb99ab66ad951955ffafdc12fcc7'
    assert 'juce::XmlElement state("FATSTACK")' in adapter.read_text()
    assert 'hasTagName("FATSTACK")' in adapter.read_text()
    new_info=plistlib.loads((BUNDLE/'Contents/Info.plist').read_bytes())
    old_info=plistlib.loads((OLD/'Contents/Info.plist').read_bytes())
    assert new_info['CFBundleName']==new_info['CFBundleExecutable']=='Fatstack'
    assert new_info['CFBundleVersion']==new_info['CFBundleShortVersionString']=='0.2.8'
    assert new_info['CFBundleIdentifier']==old_info['CFBundleIdentifier']=='com.coreynolet.fatstack'
    old_module,new_module=module(OLD),module(BUNDLE)
    assert len(old_module['Classes'])==len(new_module['Classes'])==2
    old_cids={item['Category']:item['CID'] for item in old_module['Classes']}
    new_cids={item['Category']:item['CID'] for item in new_module['Classes']}
    assert new_cids==old_cids and len(set(new_cids.values()))==2
    assert new_module['Name']=='Fatstack' and new_module['Version']=='0.2.8'
    assert new_module['Factory Info']['Vendor']=='FreqHeads'
    assert all(item['Name']=='Fatstack' and item['Vendor']=='FreqHeads' and item['Version']=='0.2.8' for item in new_module['Classes'])
    executable=BUNDLE/'Contents/MacOS/Fatstack'
    assert sha(OLD/'Contents/MacOS/FATSTACK')=='56b19f3d84766a15e8809a541e651f0acbbf3c98674226fd660adcd4adb6ad12'
    assert sha(REFERENCE/'Contents/MacOS/SausageFattener')=='0d71d09dc70f47df0932d73c9d23a4ca288f9b08789ffede5262801e6dadc93f'
    assert sha(HOST)=='245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341'
    before=files(BUNDLE)
    dump_new(OUT/'ARTIFACT-PRE-SIGN.json',{'bundle_files':before,
        'signature_before':run(['/usr/bin/codesign','--verify','--deep','--strict','--verbose=2',str(BUNDLE)],False),
        'moduleinfo_trailing_commas_normalized_in_memory_only':True,
        'old_category_CID':old_cids,'new_category_CID':new_cids,
        'source_only_approved_metadata_delta_verified':True,'no_audio':True})
    signed=run(['/usr/bin/codesign','--force','--deep','--sign','-',str(BUNDLE)])
    with (OUT/'codesign.log').open('x') as stream:stream.write(signed['stdout']+signed['stderr'])
    checks=[run(['/usr/bin/codesign','--verify','--deep','--strict','--verbose=2',str(BUNDLE)]),
            run(['/usr/bin/codesign','-d','--verbose=4',str(BUNDLE)]),
            run(['/usr/bin/lipo','-archs',str(executable)]),
            run(['/usr/bin/codesign','--verify','--deep','--strict','--verbose=2',str(OLD)])]
    assert set(checks[2]['stdout'].split())=={'arm64','x86_64'}
    after=files(BUNDLE)
    changed=[name for name in sorted(set(before)|set(after)) if before.get(name)!=after.get(name)]
    allowed={str(executable),str(BUNDLE/'Contents/_CodeSignature/CodeResources')}
    assert set(changed)<=allowed
    assert before[str(BUNDLE/'Contents/Resources/moduleinfo.json')]==after[str(BUNDLE/'Contents/Resources/moduleinfo.json')]
    dump_new(OUT/'ARTIFACT-LOCK.json',{'status':'FINAL_METADATA_THEN_SIGNED_NO_REBUILD_BEFORE_VALIDATION',
        'source_sha256':SOURCE_SHA,'source_processing_selected_sha256':'f1097e6bd044fddc6da77bff05c4562a4b99e90dd7ab70f213fd3588ad242119',
        'new_bundle':str(BUNDLE),'old_bundle':str(OLD),'new_binary_sha256':sha(executable),
        'candidate_files':after,'old_files':files(OLD),'actual_old_CIDs':old_cids,'actual_new_CIDs':new_cids,
        'signature_checks':checks,'signing_command':signed,'changed_signature_paths_only':changed,
        'actual_plugin_metadata':{'name':new_module['Name'],'vendor':new_module['Factory Info']['Vendor'],'version':new_module['Version'],
                                 'bundle_id':new_info['CFBundleIdentifier'],'branding_lineage':'published UI0.2.19; rawartifact0.2.8'},
        'public_moduleinfo_unchanged':True,'no_audio':True})
    build=OUT/'native208-build';build.mkdir()
    (build/'model.cpp').write_bytes(SOURCE.read_bytes())
    (build/'FastApproxMath.h').write_bytes((PROJECT/'plugins/Fatstack/src/FastApproxMath.h').read_bytes())
    (build/'bridge.cpp').write_bytes((OUT/'native-bridge.cpp').read_bytes())
    shutil.copytree(SDK,build/'framework')
    (build/'framework/LICENSE').write_bytes((SDK.parent/'LICENSE').read_bytes())
    (build/'LICENSE').write_bytes((PROJECT/'LICENSE').read_bytes())
    sdk=run(['/usr/bin/xcrun','--show-sdk-path'])['stdout'].strip()
    command=['/usr/bin/clang++','-std=c++17','-O3','-ffp-contract=off','-fno-fast-math','-DNDEBUG',
             '-arch','arm64','-mmacosx-version-min=11.0','-fvisibility=hidden','-shared','-dynamiclib',
             '-isysroot',sdk,'-isystem',sdk+'/usr/include/c++/v1','-I'+str(build/'framework'),
             str(build/'bridge.cpp'),'-o',str(build/'render.dylib')]
    compiled=run(command)
    with (OUT/'native-compile.log').open('x') as stream:stream.write(compiled['stdout']+compiled['stderr'])
    assert run(['/usr/bin/lipo','-archs',str(build/'render.dylib')])['stdout'].strip()=='arm64'
    dump_new(OUT/'NATIVE-BUILD.json',{'compiler':run(['/usr/bin/clang++','--version']),
        'compiler_sha256':sha('/usr/bin/clang++'),'compile':compiled,'native_sha256':sha(build/'render.dylib'),
        'sdk':sdk,'sdk_metadata':{str(p):sha(p) for p in [Path(sdk)/'SDKSettings.json',Path(sdk)/'SDKSettings.plist'] if p.exists()},
        'flags_caveat':'Actual universal CMakeflags retain default contraction; native explicitly disables implicit contraction. ExactARM/native gate is required.',
        'compiled_only_never_loaded':True})
    deps=dict(revision['files'])
    for folder in [BUNDLE,OLD,REFERENCE,build]:deps.update(files(folder))
    deps.update({str(CANDIDATE/path):digest for path,digest in source_lock['files'].items()})
    for path in [Path(__file__),OUT/'driver.py',OUT/'prepare_execution.py',OUT/'driver-lineage.patch',
                 OUT/'DRIVER-PREPARATION.json',OUT/'native-bridge.cpp',OUT/'ARTIFACT-PRE-SIGN.json',OUT/'ARTIFACT-LOCK.json',
                 OUT/'codesign.log',OUT/'NATIVE-BUILD.json',OUT/'native-compile.log',
                 OUT/'INPUTS-PLANS-FROZEN.json',OUT/'planrev1/FROZEN-PLANREV1.json',
                 CANDIDATE/'SOURCE-FROZEN-BEFORE-BUILD.json',HOST,
                 PROJECT/'build-mac/CMakeFiles/FATSTACK.dir/flags.make',
                 PROJECT/'build-mac/CMakeFiles/FATSTACK_VST3.dir/flags.make']:
        deps[str(path)]=sha(path)
    for path,digest in deps.items():assert sha(path)==digest,path
    dump_new(OUT/'FROZEN-BEFORE.json',{'status':'BOUND_AND_NATIVE_COMPILED_STOP_BEFORE_ANY_AUDIO_FOR_ROOT_REVIEW',
        'original_input_plan_sha256':INPUT_SHA,'planrev1_sha256':REVISION_SHA,'selector_sha256':SELECTOR_SHA,
        'new_bundle':str(BUNDLE),'old_bundle':str(OLD),'reference_bundle':str(REFERENCE),
        'new_binary_sha256':sha(executable),'native_predictor':str(build/'render.dylib'),
        'native_predictor_sha256':sha(build/'render.dylib'),'files':deps,'bus_input_symlinks':revision['bus_input_symlinks'],
        'actual_expected_metadata':{'reference':{'plugin_name':'SausageFattener','plugin_version':'1.4.1.0'},
                                   'old-arm64':{'plugin_name':old_module['Name'],'plugin_version':old_module['Version']},
                                   'new-arm64':{'plugin_name':new_module['Name'],'plugin_version':new_module['Version']},
                                   'new-x86_64':{'plugin_name':new_module['Name'],'plugin_version':new_module['Version']}},
        'old_and_new_actual_CID_sets_equal':True,'native_library_never_loaded':True,'no_audio_outputs':True})
    print(json.dumps({'binding_sha256':sha(OUT/'FROZEN-BEFORE.json'),'new_binary_sha256':sha(executable),
                      'native_sha256':sha(build/'render.dylib'),'actual_CIDs_equal':True,'no_audio':True},indent=2))


if __name__=='__main__':main()
