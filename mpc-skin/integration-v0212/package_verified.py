#!/usr/bin/env python3
"""Package the checked0.2.12 integration without touching historical artifacts."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import zipfile

HERE=Path(__file__).resolve().parent
SKIN=HERE.parent
PROJECT=SKIN.parent
SDK=PROJECT.parent/'mpc-plugin-builder-sdk'
FOLDER='Corey Nolet - VST - FATSTACK'
RAW='c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167'
PINNED_ZIP_SHA='a310f17fbddf945b4e8fc3ec01a02a2a3eed783eed1abbaa23dc9003e7b846fc'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path,value):Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def main():
    assert sha(PROJECT/'plugins/Fatstack/src/Fatstack.cpp')==RAW
    assert json.loads((HERE/'core-checks/results.json').read_text())['status']=='PASS'
    hosts=json.loads((HERE/'compiled-host-checks/results.json').read_text());assert hosts['status']=='PASS'
    assert json.loads((HERE/'sdk-build/build-all.json').read_text())['exit_code']==0
    assert '0 errors, 0 warnings' in (HERE/'sdk-build/build-all.log').read_text()
    wrapper=SKIN/'plugins/Fatstack/src/Fatstack.cpp'
    assert wrapper.read_bytes()==(HERE/'pinned-0211/Fatstack.cpp').read_bytes().replace(b'info.version = 211;',b'info.version = 212;')
    assets=json.loads((HERE/'PINNED-8ba-ASSETS.json').read_text())
    assert len(assets)==24 and all(sha(PROJECT/name)==value for name,value in assets.items())
    prior=json.loads((HERE/'PRESERVED-PACKAGES.json').read_text())
    for record in prior:assert sha(PROJECT/record['path'])==record['sha256']
    historical=Path('/Users/cnolet/Documents/New project 2/FATSTACK-skin-commit-20261215/mpc-skin/dist/fatstack-0.2.11-mpc.zip')
    assert sha(historical)==PINNED_ZIP_SHA
    local=SKIN/'dist/fatstack-0.2.11-mpc.zip'
    if not local.exists():shutil.copy2(historical,local)
    assert sha(local)==PINNED_ZIP_SHA
    params=json.loads((SKIN/'plugins/Fatstack/build/params.json').read_text())
    assert params['version']==212 and len(params['params'])==15
    assert all(not row['automatable'] for row in params['params'][7:])
    assert params['params'][5]['display']=='Off' and params['params'][4]['display']=='4x' and params['params'][6]['display']=='100 %'
    built=SKIN/'plugins/Fatstack/build'/FOLDER;copied=SKIN/'dist'/FOLDER
    shutil.copytree(built,copied,dirs_exist_ok=True)
    files={str(path.relative_to(built)):sha(path) for path in built.rglob('*') if path.is_file()}
    assert files=={str(path.relative_to(copied)):sha(path) for path in copied.rglob('*') if path.is_file()}
    archive=SKIN/'dist/fatstack-0.2.12-mpc.zip';assert not archive.exists()
    command=[str(SDK/'.sdk-tools/zigenv/bin/python'),'-B',str(SDK/'tools/package.py'),str(SKIN/'plugins/Fatstack'),'--out',str(SKIN/'dist')]
    start=time.monotonic();result=subprocess.run(command,text=True,capture_output=True)
    (HERE/'sdk-build/package.log').write_text(result.stdout+result.stderr)
    dump(HERE/'sdk-build/package.json',{'command':command,'exit_code':result.returncode,'elapsed_seconds':time.monotonic()-start});result.check_returncode()
    with zipfile.ZipFile(archive) as package:
        assert package.testzip() is None
        entries={name:hashlib.sha256(package.read(name)).hexdigest() for name in package.namelist()}
        assert len(entries)==31 and len(files)==29
        assert json.loads(package.read(FOLDER+'/plugin.json'))['version']=='0.2.12'
        assert b'0.2.12.0' in package.read(FOLDER+'/version.xml')
        assert package.read('README.md')==(SKIN/'plugins/Fatstack/README.md').read_bytes()
        assert b'MPC OS 3.10.1' in package.read('INSTALL.txt')
        for name,value in files.items():assert entries[FOLDER+'/'+name]==value
        for name,value in assets.items():assert entries[FOLDER+'/Plugin Skins/'+Path(name).name]==value
        assert package.read(FOLDER+'/Content/THIRD_PARTY_NOTICES.txt')==(PROJECT/'plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt').read_bytes()
    artifacts=[]
    for path in [built/'VST/fatstack-arm32.so',built/'VST/fatstack-arm64.so',SKIN/'plugins/Fatstack/build/native/fatstack.dylib']:
        artifacts.append({'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size,
                          'architecture':subprocess.check_output(['file',str(path)],text=True).strip()})
    sync=json.loads((SKIN/'CORE-SYNC.json').read_text());assert sync['canonical_source_sha256']==RAW
    report={'status':'PASS','version':'0.2.12','canonical_root_version':'0.2.6','canonical_source_sha256':RAW,
      'generated_files_sha256':sync['generated_files_sha256'],'wrapper_base_commit':'8ba65f246ad91f9b2479c506a96156f98ced3aca',
      'wrapper_change':'Only info.version211to212; meter/clip/recovery/audio/preset behavior identical to8ba.',
      'wrapper_sha256':sha(wrapper),'parameter_ids':['output','fatness','color','gain','oversampling','auto_gain','mix',
         'meter_in_l','meter_in_r','meter_out_l','meter_out_r','clip_in_l','clip_in_r','clip_out_l','clip_out_r'],
      'approved_skin_files_unchanged':24,'approved_skin_files_sha256':assets,
      'checks':{'canonical_sync':'PASS','canonical_wrapper_parity':'2,293,095samples,max0,known32frame delay',
        'features':'PASS','autogain_54_cases':'PASS','skin_layout':'PASS','meter_clipping_30_cases':'PASS',
        'preset_host_native_and_sanitized':'PASS','output_preserving_program_operations':70,
        'meter_host_and_legacy_state':'PASS','meter_aware_simulator':'19passed,0warnings,0failures',
        'meter_idle_native':'54recoveries/11,624,580exactsamecoreaudiosamples',
        'meter_idle_sanitized':'54recoveries/11,624,580exactsamecoreaudiosamples',
        'historical_negative_recovery_control':'Expectedfailure at recovery assertion',
        'same_core_negative_recovery_control':'Expectedfailure at recovery assertion',
        'historical_core_audio_control':'Expectedfailure at exactaudio assertion retained',
        'sdk_validator':'0errors,0warnings'},
      'same_core_audio_control':json.loads((HERE/'same-core-audio-control/CONTROL.json').read_text()),
      'historical_meter_baseline_sha256':hosts['legacy_binary_sha256']['meter_baseline'],
      'artifacts':artifacts,'package_folder':str(copied),'package_zip':str(archive),'package_zip_sha256':sha(archive),
      'package_zip_bytes':archive.stat().st_size,'packaged_files_sha256':entries,
      'notice_sha256':sha(PROJECT/'plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt'),
      'preserved_packages':prior+[{'path':str(local.relative_to(PROJECT)),'sha256':PINNED_ZIP_SHA,'bytes':local.stat().st_size}],
      'device_operations_performed':False,'original_repository_operations':'Read-only Git object imports only; parent owns merge/check-in.',
      'limitations':'No device install/restart; native/cross-compile checks do not establish MPC long-idle hardware recovery, UI rendering or CPU. Enhanced wrapper modes do not establish exact reference identity.'}
    assert sha(historical)==PINNED_ZIP_SHA
    assert sha(PROJECT/'plugins/Fatstack/src/Fatstack.cpp')==RAW
    for row in report['preserved_packages']:assert sha(PROJECT/row['path'])==row['sha256']
    dump(HERE/'RESULTS.json',report);dump(SKIN/'BUILD-SNAPSHOT.json',report)
    print(json.dumps({'status':'PASS','package':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,
                      'files':len(entries),'assets':24,'raw_source':RAW},indent=2))


if __name__=='__main__':main()
