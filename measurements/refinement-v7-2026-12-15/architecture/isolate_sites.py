#!/usr/bin/env python3
"""Separate explicit double-operation groups; private own-source snapshots only."""
from pathlib import Path
import json,shutil,subprocess
import run as api
import explicit_order as order
OUT=Path(__file__).resolve().parent
GROUPS={'interpolate':order.DOUBLE[:5],'biquad':order.DOUBLE[5:6],
 'color':order.DOUBLE[6:8],'prepare':order.DOUBLE[8:10],
 'output':order.DOUBLE[10:11],'envelope':order.DOUBLE[11:12],
 'limiter':order.DOUBLE[12:14],
 'without-color':order.DOUBLE[:6]+order.DOUBLE[8:]}

def main():
 api.check();flags=json.loads((OUT/'FLAGS.json').read_text());snap=OUT/'snapshot';original=(snap/'Fatstack.cpp').read_text()
 sdk=order.replace((snap/'mpc_plugin.h').read_text(),[('return min + (max - min) * norm;','return std::fma(max - min, norm, min);')])
 builds={}
 for name,replacements in GROUPS.items():
  variant='d-'+name;source=order.replace(original,replacements)
  for arch in ('arm64','x86_64'):
   d=OUT/'build'/(variant+'-'+arch);d.mkdir()
   for p in snap.iterdir():shutil.copy2(p,d/p.name)
   (d/'Fatstack.cpp').write_text(source);(d/'mpc_plugin.h').write_text(sdk)
   command=[flags['compiler'],*flags['common'],'-arch',arch,'-I'+str(d),str(d/'harness.cpp'),'-o',str(d/'render')]
   result=subprocess.run(command,capture_output=True,text=True);(d/'build.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
   api.dump(d/'BUILD.json',{'command':command,'returncode':result.returncode,'replacements':replacements,
    'sources_before_render':{p.name:api.sha(p) for p in d.iterdir() if p.is_file()}})
   builds[d.name]=api.sha(d/'BUILD.json')
 api.dump(OUT/'SITE-FROZEN-BEFORE.json',{'builds':builds,'script_sha256':api.sha(__file__),'base_lock_sha256':api.sha(OUT/'FROZEN-BEFORE.json')})
 print('Frozen',len(builds),'private own-source builds.')
if __name__=='__main__':main()
