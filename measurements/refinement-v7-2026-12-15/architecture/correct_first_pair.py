#!/usr/bin/env python3
"""Match the ARM backend's actual first-pair rounding, not IR eligibility."""
from pathlib import Path
import json,shutil,subprocess,difflib
import run as api
import explicit_order as order
OUT=Path(__file__).resolve().parent
FIRST=('const double y = c.b0 * x + c.b1 * x1 + c.b2 * x2 - c.a1 * y1 - c.a2 * y2;',
 '''double y = std::fma(c.b0, x, c.b1 * x1);
        y = std::fma(c.b2, x2, y);
        y = std::fma(-c.a1, y1, y);
        y = std::fma(-c.a2, y2, y);''')
def main():
 api.check();flags=json.loads((OUT/'FLAGS.json').read_text());snap=OUT/'snapshot';original=(snap/'Fatstack.cpp').read_text()
 sdk=order.replace((snap/'mpc_plugin.h').read_text(),[('return min + (max - min) * norm;','return std::fma(max - min, norm, min);')])
 variants={'correct-biquad':[FIRST],'correct-all':order.FLOAT+order.DOUBLE[:5]+[FIRST]+order.DOUBLE[6:]}
 builds={}
 for variant,replacements in variants.items():
  source=order.replace(original,replacements)
  for arch in ('arm64','x86_64'):
   d=OUT/'build'/(variant+'-'+arch);d.mkdir()
   for p in snap.iterdir():shutil.copy2(p,d/p.name)
   (d/'Fatstack.cpp').write_text(source);(d/'mpc_plugin.h').write_text(sdk)
   (d/'SOURCE.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True),source.splitlines(True),fromfile='c6f206',tofile=variant)))
   command=[flags['compiler'],*flags['common'],'-arch',arch,'-I'+str(d),str(d/'harness.cpp'),'-o',str(d/'render')]
   result=subprocess.run(command,capture_output=True,text=True);(d/'build.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
   api.dump(d/'BUILD.json',{'command':command,'returncode':result.returncode,'replacements':replacements,
    'sources_before_render':{p.name:api.sha(p) for p in d.iterdir() if p.is_file()}})
   builds[d.name]=api.sha(d/'BUILD.json')
 api.dump(OUT/'CORRECT-FIRST-FROZEN-BEFORE.json',{'builds':builds,'script_sha256':api.sha(__file__),
  'constraint':'Own baseline ARM assembly rounds b1*x1 first then FMADD b0*x, opposite the naive explicit conversion. No proprietary inspection.',
  'base_lock_sha256':api.sha(OUT/'FROZEN-BEFORE.json')})
 print('Frozen corrected first-pair',len(builds),'builds.')
if __name__=='__main__':main()
