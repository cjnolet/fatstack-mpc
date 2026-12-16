#!/usr/bin/env python3
"""Package the immutable validated build with current package-only docs."""
from pathlib import Path
import hashlib,importlib.util,json,shutil,subprocess,zipfile
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
SDK=ROOT.parent/'mpc-plugin-builder-sdk'
PLUGIN=OUT/'project/mpc-skin/plugins/Fatstack'
FOLDER='FreqHeads - VST - Fatstack'
BUILT=PLUGIN/'build'/FOLDER
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,x):(OUT/name).write_text(json.dumps(x,indent=2)+'\n')
def main():
 assert json.loads((OUT/'RESULTS.json').read_text())['approved_integration_stages_pass']
 assert json.loads((OUT/'state-tests/attempt2/RESULTS.json').read_text())['status']=='PASS'
 assert json.loads((OUT/'state-tests/unfused-supplement/RESULTS.json').read_text())['status']=='PASS'
 view=OUT/'package-source';assert not view.exists();view.mkdir()
 shutil.copy2(PLUGIN/'plugin.json',view/'plugin.json');shutil.copy2(OUT/'PACKAGE-README.md',view/'README.md')
 (view/'build').symlink_to(PLUGIN/'build',target_is_directory=True)
 pins={str(p):sha(p) for p in BUILT.rglob('*') if p.is_file()}
 for p in [Path(__file__),OUT/'PACKAGE-README.md',view/'README.md',view/'plugin.json',SDK/'tools/package.py']:
  pins[str(p)]=sha(p)
 command=[str(SDK/'.sdk-tools/zigenv/bin/python'),str(SDK/'tools/package.py'),str(view),'--out',str(OUT/'packages')]
 dump('PACKAGE-FROZEN-BEFORE.json',{'files':pins,'command':command,'scope':'Private local SDK ZIP only; read-only symlink to validated build and updated package-only README; no frozen runtime/source mutation or installation.'})
 with (OUT/'package.log').open('w') as stream:r=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT)
 assert r.returncode==0
 archive=OUT/'packages/fatstack-0.2.21-mpc.zip'
 expected={FOLDER+'/'+str(p.relative_to(BUILT)):sha(p) for p in BUILT.rglob('*') if p.is_file() and p.name not in ['.DS_Store','Thumbs.db']}
 spec=importlib.util.spec_from_file_location('sdk_package',SDK/'tools/package.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 manifest=json.loads((view/'plugin.json').read_text())
 expected['INSTALL.txt']=hashlib.sha256(module.install_text(manifest,FOLDER).encode()).hexdigest()
 expected['README.md']=sha(view/'README.md')
 with zipfile.ZipFile(archive) as z:
  actual={name:hashlib.sha256(z.read(name)).hexdigest() for name in z.namelist()};assert actual==expected
 assert all(sha(Path(p))==h for p,h in pins.items())
 dump('PACKAGE-VERIFIED.json',{'archive':str(archive),'sha256':sha(archive),'member_count':len(expected),'all_members_byte_exact_expected':True,'frozen_inputs_unchanged':True,'members':expected,'not_installed_or_published':True})
 print(json.dumps({'archive':str(archive),'sha256':sha(archive),'verified_members':len(expected)},indent=2))
if __name__=='__main__':main()
