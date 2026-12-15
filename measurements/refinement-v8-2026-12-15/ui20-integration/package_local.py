#!/usr/bin/env python3
"""Create and byte-audit a local SDK archive after approved checks pass."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import subprocess
import zipfile

OUT=Path(__file__).resolve().parent
PROJECT=OUT/'project'
SKIN=PROJECT/'mpc-skin/plugins/Fatstack'
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk')
PYTHON=SDK/'.sdk-tools/zigenv/bin/python'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')

def main():
 assert json.loads((OUT/'RUN-RESULTS.json').read_text())['all_stages_pass']
 assert not (OUT/'PACKAGE-FROZEN-BEFORE.json').exists()
 spec=importlib.util.spec_from_file_location('ui20_validation',OUT/'menu_dso_retry.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.check_sources()
 command=[str(PYTHON),str(SDK/'tools/package.py'),str(SKIN),'--out',str(OUT/'packages')]
 paths=[Path(__file__),OUT/'RUN-RESULTS.json',OUT/'CONTAINMENT-SNAPSHOT.json',SKIN/'plugin.json',SKIN/'README.md',SDK/'tools/package.py',OUT/'menu_dso_retry.py',OUT/'MENU-DSO-FROZEN-BEFORE.json']
 dump(OUT/'PACKAGE-FROZEN-BEFORE.json',{'before_local_archive':True,'command':command,'files':{str(p):sha(p) for p in paths},'no_publication_or_device_action':True})
 with (OUT/'logs/package.log').open('w') as log:r=subprocess.run(command,cwd=PROJECT,stdout=log,stderr=subprocess.STDOUT,env=dict(os.environ))
 assert r.returncode==0,r.returncode
 archive=OUT/'packages/fatstack-0.2.20-mpc.zip';assert archive.is_file()
 folder='FreqHeads - VST - Fatstack';runtime=SKIN/'build'/folder
 expected={folder+'/'+str(p.relative_to(runtime)):p.read_bytes() for p in runtime.rglob('*') if p.is_file()}
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None
  names=[n for n in z.namelist() if not n.endswith('/')];assert len(names)==len(set(names))
  runtime_names={n for n in names if n.startswith(folder+'/')};assert runtime_names==set(expected)
  assert all(z.read(n)==data for n,data in expected.items())
  metadata=json.loads(z.read(folder+'/plugin.json'));assert metadata['name']=='Fatstack' and metadata['manufacturer']=='FreqHeads' and metadata['version']=='0.2.20' and metadata['uid']=='CnFs'
  assert b'0.2.20' in z.read(folder+'/version.xml')
  pngs=sorted((SKIN/'skins').glob('*.png'));assert len(pngs)==29
  assert all(z.read(folder+'/Plugin Skins/'+p.name)==p.read_bytes() for p in pngs)
  assert z.read(folder+'/Plugin Skins/TUI.json')==(SKIN/'skins/TUI.json').read_bytes()
  assert z.read(folder+'/Plugin Skins/Q-Links.json')==(SKIN/'skins/Q-Links.json').read_bytes()
  assert z.read(folder+'/Content/LICENSE.txt')==(PROJECT/'LICENSE').read_bytes()
  assert z.read(folder+'/Content/THIRD_PARTY_NOTICES.txt')==(PROJECT/'plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt').read_bytes()
  assert z.read('README.md')==(SKIN/'README.md').read_bytes()
  install=z.read('INSTALL.txt').decode();assert '3.10.1' in install and 'VST2 Plugins' in install and 'External Plugin' in install
  entries={n:{'bytes':len(z.read(n)),'sha256':hashlib.sha256(z.read(n)).hexdigest()} for n in names}
 lock=json.loads((OUT/'PACKAGE-FROZEN-BEFORE.json').read_text());assert all(sha(p)==h for p,h in lock['files'].items());m.check_sources()
 dump(OUT/'PACKAGE-VERIFIED.json',{'status':'PASS','archive':str(archive),'archive_sha256':sha(archive),'archive_bytes':archive.stat().st_size,
  'all_runtime_files_exact':True,'all29_source_PNGs_TUI_QLinks_exact':True,'raw_source_and_pretest_code_assets_unchanged':True,
  'metadata':'Fatstack/FreqHeads0.2.20/CnFs','MIT_and_BSD_notices_exact':True,'INSTALL_and_README_present':True,'entries':entries,
  'local_only_no_upload_install_or_publication':True})
 print(json.dumps({'archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,'status':'PASS'},indent=2),flush=True)

if __name__=='__main__':main()
