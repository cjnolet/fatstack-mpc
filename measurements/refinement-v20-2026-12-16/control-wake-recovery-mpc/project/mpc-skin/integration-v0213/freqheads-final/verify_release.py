#!/usr/bin/env python3
"""Audit final source/test hashes, exact packaged UI/code and notice retention."""
import hashlib
import json
from pathlib import Path
import zipfile

HERE=Path(__file__).resolve().parent
SKIN=HERE.parents[1]
REPO=SKIN.parent
PROJECT=SKIN/'plugins/Fatstack'
BUILT=PROJECT/'build/Corey Nolet - VST - FATSTACK'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def obj(path):return json.loads(path.read_text())
reports={name:obj(HERE/name/'results.json') for name in ('meter-aligned-checks','plugin-hosts')}
for name,r in reports.items():
    assert r['status']=='PASS' and not r['source_changed_during_checks'],name
    base=REPO if name=='meter-aligned-checks' else SKIN
    assert all(sha(base/p)==v for p,v in r['source_files_sha256'].items()),name+' source drift'
assert sha(PROJECT/'build/native/fatstack.dylib')==reports['plugin-hosts']['built_native_sha256']
assert sha(REPO/'plugins/Fatstack/src/Fatstack.cpp')=='c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167'
assert obj(PROJECT/'plugin.json')['version']=='0.2.13'
assert obj(BUILT/'plugin.json')['name']=='FATSTACK'
assert obj(BUILT/'plugin.json')['manufacturer']=='Corey Nolet'
assert obj(BUILT/'plugin.json')['uid']=='CnFs'
assert (BUILT/'Content/LICENSE.txt').read_bytes()==(REPO/'LICENSE').read_bytes()
assert 'MIT License' in (REPO/'LICENSE').read_text()
for filename in ('THIRD_PARTY_NOTICES.txt','MPC-SDK-LICENSE.txt','OPENMPC-TOOLS-LICENSE.txt'):
    assert (BUILT/'Content'/filename).read_bytes()==(PROJECT/'Content'/filename).read_bytes()
source_assets={p.name:sha(p) for p in (PROJECT/'skins').iterdir() if p.is_file()}
built_assets={p.name:sha(p) for p in (BUILT/'Plugin Skins').iterdir() if p.is_file()}
assert source_assets==built_assets,'Built skin contains missing/stale assets'
archives=[SKIN/'dist/fatstack-0.2.13-mpc.zip',*sorted((SKIN/'dist/openmpc-0.2.13').glob('*.zip'))]
assert len(archives)==4
packages={}
for path in archives:
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        # Both canonical CPU archives and manual SDK zips must retain exact UI bytes.
        for name,digest in source_assets.items():
            matches=[n for n in names if n.endswith('/Plugin Skins/'+name) or n=='Plugin Skins/'+name]
            assert len(matches)==1,(path.name,name,matches)
            assert hashlib.sha256(z.read(matches[0])).hexdigest()==digest,(path.name,name)
        for name in ('LICENSE.txt','THIRD_PARTY_NOTICES.txt','MPC-SDK-LICENSE.txt','OPENMPC-TOOLS-LICENSE.txt'):
            matches=[n for n in names if n.endswith('/Content/'+name) or n=='Content/'+name]
            assert len(matches)==1,(path.name,name,matches)
            assert z.read(matches[0])==(PROJECT/'Content'/name).read_bytes()
        arches=['arm32','arm64'] if path.name.endswith('mpc-sdk.zip') or path.name=='fatstack-0.2.13-mpc.zip' else (['arm32'] if 'armv7' in path.name else ['arm64'])
        for arch in arches:
            matches=[n for n in names if n.endswith('/VST/fatstack-'+arch+'.so') or n=='VST/fatstack-'+arch+'.so']
            # OpenMPC canonical archives store the architecture's executable as plugin.so.
            if not matches:
                matches=[n for n in names if n.endswith('/plugin.so') or n=='plugin.so']
            assert len(matches)==1,(path.name,arch,names)
            assert z.read(matches[0])==(BUILT/'VST'/('fatstack-'+arch+'.so')).read_bytes()
        packages[str(path.relative_to(SKIN))]={'sha256':sha(path),'bytes':path.stat().st_size,'entries':len(names)}
for cpu in ('armv7','aarch64'):
    lines=(HERE/f'catalog-check-{cpu}.txt').read_text().splitlines()
    assert lines[-1]=='OK: fatstack 0.2.13 (5 warnings)'
report={'status':'PASS','version':'0.2.13','canonical_raw_version':'0.2.6','canonical_source_sha256':sha(REPO/'plugins/Fatstack/src/Fatstack.cpp'),
        'built_native_sha256':sha(PROJECT/'build/native/fatstack.dylib'),'parameter_count':15,'output_range_db':[-24,12],
        'meter_range_dbfs':[-60,6],'output_tick_spacing_pixels':27,'fader_marks':'Unnumbered guides share OUT meter rows; no extra OUTPUT heading',
        'packages':packages,'skin_files_sha256':source_assets,
        'source_and_preview_sha256':{str(p.relative_to(SKIN)):sha(p) for p in [SKIN/'build_skin.py',SKIN/'skin-preview.png',SKIN/'clipping-preview.png',*sorted((SKIN/'artwork-input/freqheads').iterdir())] if p.is_file()},
        'checks':['meter-aligned-checks/results.json','plugin-hosts/results.json','build-final.log','meter-aligned-checks/skin.log','catalog-check-armv7.txt','catalog-check-aarch64.txt'],
        'openmpc_warnings':'Five 127-frame filmstrips exceed the suggested 16384px height; no checker errors. Same established frame count retained; hardware rendering unconfirmed.',
        'hardware_status':'Not installed; 0.2.11 remains baseline; user paused device operations for OS update.',
        'preview_status':'Offline native-asset composition. Live Roboto Bold values can differ slightly from local Arial Bold preview text.',
        'audio_scope':'Exact internal FATSTACK parity/recovery audio; no exact commercial-reference claim.'}
(HERE/'RESULTS.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':report['status'],'packages':packages},indent=2))
