#!/usr/bin/env python3
"""Keep the SDK unchanged; put deterministic control decoding in our processor."""
from pathlib import Path
import json,subprocess,shutil,difflib
import run as api
import explicit_order as order
import correct_first_pair as corrected
OUT=Path(__file__).resolve().parent
def main():
 api.check();flags=json.loads((OUT/'FLAGS.json').read_text());snap=OUT/'snapshot';original=(snap/'Fatstack.cpp').read_text()
 source=order.replace(original,order.FLOAT+order.DOUBLE[:5]+[corrected.FIRST]+order.DOUBLE[6:])
 source=order.replace(source,[('const double result = param(index).toPlain(normalized);',
 '''const auto& p = param(index);
        // Name the ARM linear Float decoding operation explicitly on every CPU.
        const double result = p.kind == mpc::Param::Kind::Float && !p.logarithmic && p.skew == 1.f
            ? std::fma(p.max - p.min, std::clamp(normalized, 0.f, 1.f), p.min)
            : p.toPlain(normalized);''')])
 builds={}
 for arch in ('arm64','x86_64'):
  d=OUT/'build'/('local-decode-'+arch);d.mkdir()
  for p in snap.iterdir():shutil.copy2(p,d/p.name)
  (d/'Fatstack.cpp').write_text(source)
  (d/'SOURCE.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True),source.splitlines(True),fromfile='c6f206',tofile='local-decode')))
  command=[flags['compiler'],*flags['common'],'-arch',arch,'-I'+str(d),str(d/'harness.cpp'),'-o',str(d/'render')]
  result=subprocess.run(command,capture_output=True,text=True);(d/'build.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
  api.dump(d/'BUILD.json',{'command':command,'returncode':result.returncode,'shared_SDK_unchanged':True,
   'sources_before_render':{p.name:api.sha(p) for p in d.iterdir() if p.is_file()}})
  builds[d.name]=api.sha(d/'BUILD.json')
 api.dump(OUT/'LOCAL-DECODE-FROZEN-BEFORE.json',{'builds':builds,'script_sha256':api.sha(__file__),
  'source_sha256':api.sha(OUT/'build/local-decode-arm64/Fatstack.cpp'),
  'source_constraints':'Only own explicit arithmetic/control decoding; untouched shared SDK, helper, coefficients, constants and control targets. No LUT/history target fitting.',
  'base_lock_sha256':api.sha(OUT/'FROZEN-BEFORE.json')})
 print('Frozen source-local decoding, SDK unchanged.')
if __name__=='__main__':main()
