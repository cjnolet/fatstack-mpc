#!/usr/bin/env python3
"""Explicitly name own ARM-contracted operations in private source snapshots."""
from pathlib import Path
import difflib,json,shutil,subprocess
import run as api

OUT=Path(__file__).resolve().parent

FLOAT=[
 ('return 40.f + 6680.f * fatstackMath::pow(static_cast<float>(color), 3.219f);',
  'return std::fma(6680.f, fatstackMath::pow(static_cast<float>(color), 3.219f), 40.f);'),
 ('const float targetMakeupDb=1.f+39.f*static_cast<float>(fatness);',
  'const float targetMakeupDb=std::fma(39.f,static_cast<float>(fatness),1.f);'),
 ('const float targetKnee=.9f+.1f*static_cast<float>(color);',
  'const float targetKnee=std::fma(.1f,static_cast<float>(color),.9f);'),
]
DOUBLE=[
 ('a.b0 + t * (b.b0 - a.b0)','std::fma(t, b.b0 - a.b0, a.b0)'),
 ('a.b1 + t * (b.b1 - a.b1)','std::fma(t, b.b1 - a.b1, a.b1)'),
 ('a.b2 + t * (b.b2 - a.b2)','std::fma(t, b.b2 - a.b2, a.b2)'),
 ('a.a1 + t * (b.a1 - a.a1)','std::fma(t, b.a1 - a.a1, a.a1)'),
 ('a.a2 + t * (b.a2 - a.a2)','std::fma(t, b.a2 - a.a2, a.a2)'),
 ('const double y = c.b0 * x + c.b1 * x1 + c.b2 * x2 - c.a1 * y1 - c.a2 * y2;',
  'double y = c.b0 * x;\n        y = std::fma(c.b1, x1, y);\n        y = std::fma(c.b2, x2, y);\n        y = std::fma(-c.a1, y1, y);\n        y = std::fma(-c.a2, y2, y);'),
 ('(1 + alpha * amplitude) * scale','std::fma(alpha, amplitude, 1.0) * scale'),
 ('(1 - alpha * amplitude) * scale','std::fma(-alpha, amplitude, 1.0) * scale'),
 ('anchors[lower][i] + fraction * (anchors[lower + 1][i] - anchors[lower][i])',
  'std::fma(fraction, anchors[lower + 1][i] - anchors[lower][i], anchors[lower][i])'),
 ('sampleRate * .5 - 100.23505172518392','std::fma(sampleRate, .5, -100.23505172518392)'),
 ('outputGain+=smooth*(targetOutput-outputGain);','outputGain=std::fma(smooth,targetOutput-outputGain,outputGain);'),
 ('envelope+=(level>envelope?attack:release)*(level-envelope);',
  'envelope=std::fma(level>envelope?attack:release,level-envelope,envelope);'),
 ('tanhValues[index] + fraction * (tanhValues[index + 1] - tanhValues[index])',
  'std::fma(fraction, tanhValues[index + 1] - tanhValues[index], tanhValues[index])'),
 ('start + span * shaped','std::fma(span, shaped, start)'),
 ('exp2Values[index] + fraction * (exp2Values[index + 1] - exp2Values[index])',
  'std::fma(fraction, exp2Values[index + 1] - exp2Values[index], exp2Values[index])'),
 ('powerValues[index] + fraction * (powerValues[index + 1] - powerValues[index])',
  'std::fma(fraction, powerValues[index + 1] - powerValues[index], powerValues[index])'),
]

def replace(source,replacements):
 for old,new in replacements:
  assert source.count(old)==1,old
  source=source.replace(old,new)
 return source

def main():
 api.check();flags=json.loads((OUT/'FLAGS.json').read_text())
 snap=OUT/'snapshot';original=(snap/'Fatstack.cpp').read_text();sdk=(snap/'mpc_plugin.h').read_text()
 sdk=replace(sdk,[('return min + (max - min) * norm;','return std::fma(max - min, norm, min);')])
 variants={'explicit-float':FLOAT,'explicit-double':DOUBLE,'explicit-all':FLOAT+DOUBLE}
 # Freeze all derivative sources/patches and explicit flags before any output render.
 for variant,replacements in variants.items():
  source=replace(original,replacements)
  for arch in ('arm64','x86_64'):
   d=OUT/'build'/(variant+'-'+arch);d.mkdir()
   for p in snap.iterdir():shutil.copy2(p,d/p.name)
   (d/'Fatstack.cpp').write_text(source);(d/'mpc_plugin.h').write_text(sdk)
   (d/'SOURCE.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True),source.splitlines(True),fromfile='c6f206',tofile=variant)))
   command=[flags['compiler'],*flags['common'],'-arch',arch,'-I'+str(d),str(d/'harness.cpp'),'-o',str(d/'render')]
   result=subprocess.run(command,capture_output=True,text=True);(d/'build.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
   api.dump(d/'BUILD.json',{'command':command,'returncode':result.returncode,'change':'Explicit own-source operation order; private SDK linear Float mapping uses std::fma.',
    'sources_before_render':{p.name:api.sha(p) for p in d.iterdir() if p.is_file()},'root_source_unchanged':api.sha(api.ROOT/'plugins/Fatstack/src/Fatstack.cpp')})
   print('Built',variant,arch,flush=True)
 api.dump(OUT/'EXPLICIT-FROZEN-BEFORE.json',{'derivative_script_sha256':api.sha(__file__),
  'variants':{d.name:api.sha(d/'BUILD.json') for d in sorted((OUT/'build').glob('explicit-*'))},
  'source_base_sha256':api.sha(snap/'Fatstack.cpp'),'helper_unchanged':True,'production_edits':False,
  'acceptance':'All ARM golden bytes must be retained; all x64 bytes must match ARM for crossarch parity. No reference-match claim.'})

if __name__=='__main__':main()
