#!/usr/bin/env python3
"""Package and record the already tested local 0.2.10 skin snapshot."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import zipfile

EVIDENCE=Path(__file__).resolve().parent
SKIN=EVIDENCE.parent
PROJECT=SKIN.parent
SDK=PROJECT.parent/'mpc-plugin-builder-sdk'
SOURCE_HASH='6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee'
FOLDER='Corey Nolet - VST - FATSTACK'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path,value):Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def main():
    baseline=json.loads((EVIDENCE/'BASELINE-v029.json').read_text())
    assert sha(PROJECT/'plugins/Fatstack/src/Fatstack.cpp')==SOURCE_HASH
    wrapper=SKIN/'plugins/Fatstack/src/Fatstack.cpp'
    assert wrapper.read_bytes()==(EVIDENCE/'wrapper-v029.cpp').read_bytes().replace(b'info.version = 209;',b'info.version = 210;')
    assert json.loads((SKIN/'plugins/Fatstack/plugin.json').read_text())['version']=='0.2.10'
    skins={str(path.relative_to(PROJECT)):sha(path) for path in (SKIN/'plugins/Fatstack/skins').iterdir() if path.is_file()}
    assert skins==baseline['approved_skin_files_sha256'] and len(skins)==23
    preserved=[]
    for version,expected in [('0.2.9',baseline['package_zip_sha256']),('0.2.8','6be9cd43bf6fc1b8203e857ea12a755ed97ee42737219032782ec9fbb82fd8d9')]:
        path=SKIN/f'dist/fatstack-{version}-mpc.zip'
        assert sha(path)==expected
        preserved.append({'version':version,'path':str(path),'sha256':expected,'bytes':path.stat().st_size})
    core=json.loads((EVIDENCE/'core-checks/results.json').read_text())
    hosts=json.loads((EVIDENCE/'compiled-host-checks/results.json').read_text())
    build=json.loads((EVIDENCE/'sdk-build/build-all.json').read_text())
    assert core['status']==hosts['status']=='PASS' and build['exit_code']==0
    sync=json.loads((SKIN/'CORE-SYNC.json').read_text())
    assert sync['canonical_source_sha256']==SOURCE_HASH
    assert '0 errors, 0 warnings' in (EVIDENCE/'sdk-build/build-all.log').read_text()
    built=SKIN/'plugins/Fatstack/build'/FOLDER
    destination=SKIN/'dist'/FOLDER
    shutil.copytree(built,destination,dirs_exist_ok=True)
    built_files={str(path.relative_to(built)):sha(path) for path in built.rglob('*') if path.is_file()}
    copied_files={str(path.relative_to(destination)):sha(path) for path in destination.rglob('*') if path.is_file()}
    # The old convenience dist folder retained one obsolete artwork file that
    # is absent from the frozen0.2.9 ZIP and the approved23-file skin. Preserve
    # it in evidence before making the current folder exactly match the build.
    extra=set(copied_files)-set(built_files)
    if extra:
        assert extra=={'Plugin Skins/approved-content.png'}
        obsolete=destination/'Plugin Skins/approved-content.png'
        saved=EVIDENCE/'obsolete-dist-approved-content.png'
        assert not saved.exists()
        shutil.copy2(obsolete,saved)
        dump(EVIDENCE/'obsolete-dist-file.json',{'source':str(obsolete),'saved_copy':str(saved),'sha256':sha(saved),
             'reason':'Obsolete convenience-folder artwork absent from approved23-file skin, frozen0.2.9 ZIP and current SDK build.'})
        obsolete.unlink()
        copied_files={str(path.relative_to(destination)):sha(path) for path in destination.rglob('*') if path.is_file()}
    assert copied_files==built_files
    command=[str(SDK/'.sdk-tools/zigenv/bin/python'),'-B',str(SDK/'tools/package.py'),str(SKIN/'plugins/Fatstack'),'--out',str(SKIN/'dist')]
    archive=SKIN/'dist/fatstack-0.2.10-mpc.zip'
    assert not archive.exists()
    start=time.monotonic()
    result=subprocess.run(command,text=True,capture_output=True)
    (EVIDENCE/'sdk-build/package.log').write_text(result.stdout+result.stderr)
    dump(EVIDENCE/'sdk-build/package.json',{'command':command,'exit_code':result.returncode,'elapsed_seconds':time.monotonic()-start})
    result.check_returncode()
    with zipfile.ZipFile(archive) as package:
        assert package.testzip() is None
        packaged={name:hashlib.sha256(package.read(name)).hexdigest() for name in package.namelist()}
        assert len(packaged)==30
        assert json.loads(package.read(FOLDER+'/plugin.json'))['version']=='0.2.10'
        assert b'0.2.10.0' in package.read(FOLDER+'/version.xml')
        assert package.read('README.md')==(SKIN/'plugins/Fatstack/README.md').read_bytes()
        assert b'MPC OS 3.10.1' in package.read('INSTALL.txt')
        assert b'Enable Enhancements' in package.read('INSTALL.txt') and b'External Plugin Support' in package.read('INSTALL.txt')
        for relative,expected in built_files.items():assert packaged[FOLDER+'/'+relative]==expected
        for relative,expected in skins.items():
            assert packaged[FOLDER+'/Plugin Skins/'+Path(relative).name]==expected
        assert package.read(FOLDER+'/Content/THIRD_PARTY_NOTICES.txt')==(PROJECT/'plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt').read_bytes()
    artifacts=[]
    for path in [built/'VST/fatstack-arm32.so',built/'VST/fatstack-arm64.so',SKIN/'plugins/Fatstack/build/native/fatstack.dylib']:
        artifacts.append({'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size,
                          'architecture':subprocess.check_output(['file',str(path)],text=True).strip()})
    for row in preserved:assert sha(row['path'])==row['sha256']
    assert sha(PROJECT/'plugins/Fatstack/src/Fatstack.cpp')==SOURCE_HASH
    report={'status':'PASS','version':'0.2.10','canonical_root_version':'0.2.5','canonical_source_sha256':SOURCE_HASH,
            'generated_files_sha256':sync['generated_files_sha256'],
            'wrapper_base_version':'0.2.9','wrapper_change':'Only info.version 209 to 210; all other wrapper/UI/preset/state semantics preserved.',
            'wrapper_sha256':sha(wrapper),'approved_skin_files_unchanged':23,'approved_skin_files_sha256':skins,
            'checks':{'canonical_sync':'PASS','canonical_wrapper_parity':'2,293,095 sample checks; max error 0 after known 32-frame delay',
                      'features':'PASS','autogain_54_cases':'PASS','skin_layout':'PASS','preset_host_native_and_sanitized':'PASS',
                      'output_preserving_program_operations':70,'meter_host_and_old_state':'PASS',
                      'meter_aware_simulator':'19 passed, 0 warnings, 0 failures','sdk_validator':'0 errors, 0 warnings'},
            'artifacts':artifacts,'package_folder':str(destination),'package_zip':str(archive),'package_zip_sha256':sha(archive),
            'packaged_files_sha256':packaged,'notice_sha256':sha(PROJECT/'plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt'),
            'preserved_packages':preserved,'device_operations_performed':False,
            'limitations':'Native tests and cross compilation do not establish device CPU or actual MPC rendering/touch/audio behavior; canonical parity does not establish exact reference identity.'}
    dump(EVIDENCE/'RESULTS.json',report)
    dump(SKIN/'BUILD-SNAPSHOT.json',report)
    dump(EVIDENCE/'PRESERVED-v029-v028.json',{'packages':preserved,'device_operations':False})
    print(json.dumps({'status':'PASS','archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,'files':len(packaged)},indent=2))


if __name__=='__main__':main()
