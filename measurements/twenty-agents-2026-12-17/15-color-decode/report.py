from pathlib import Path
import json,numpy as np
O=Path(__file__).resolve().parent
r=json.loads((O/'RESULTS.json').read_text()); records=json.loads((O/'RECORDS.json').read_text())
same=sum(x['models']['H0']['raw_sha256']==x['models']['H1']['raw_sha256'] for x in r['rows'])
vals=sorted(set(float(p['Color']) for x in records for p in [x['case']['parameters']]+[e['parameters'] for e in x['case'].get('events',[]) if 'Color' in e['parameters']]))
targets=[]
for v in vals:
 plain=np.float32(np.float32(v)*np.float32(100))
 stored=np.float32(plain/np.float32(100))
 before=float(np.float32(stored*np.float32(100)))*.01
 after=float(stored)
 targets.append({'host_Color':v,'sdk_stored_normalized':after,'baseline_double_target':before,'candidate_double_target':after,'difference':after-before})
(O/'TARGETS-SUPPLEMENTAL.json').write_text(json.dumps(targets,indent=2)+'\n')
lines=['# Direct normalized Color target decode','',
'One private candidate was frozen before compilation and rendering, then compiled and evaluated against all 141 shared retained records. Result: **no benefit**. All 141 candidate output arrays are bitwise identical to baseline. RMS and peak improve on 0 records and regress on 0; 49/141 pass 1e-6 FS in both models. All 114 available main baseline caches reproduce exactly, and all outputs are finite.','',
'## Exact change and constraints','',
'`H1.patch` replaces only Color target decoding from `clamp(value(2)*.01)` with finite/clamped `double(getNormalised(2))`, using default zero for nonfinite values. Color gain/frequency/knee formulas, arithmetic, smoothing, 32-phase clock, parameter ranges, filters and audio graph remain unchanged. This is separate from Fatness decode, Float trig and endpoint quantization. No gain fit, alignment, trimming, tables or product/Git/device writes were used.','',
'`PROTOCOL.json`, `RECORDS.json`, `H0.cpp`, `H1.cpp`, and `FROZEN-BEFORE.json` preserve the source/protocol/data hash freeze before output. `BUILD.json` contains both exact private clang compile commands and library hashes; `build/H0/compile.log` and `build/H1/compile.log` preserve compiler output. The shared runner source and SDK headers were also hashed in the freeze. The initial shell invocation timed out during interpreter startup before a freeze or build existed; the same unmodified run then completed successfully.','',
'## Interpretation and evidence','',
f'All {same}/141 native stereo arrays are byte-identical between H0 and H1. This selection set therefore provides no audible or numerical improvement. Direct normalized targets can differ in double precision (see `TARGETS-SUPPLEMENTAL.json`), but the retained float control states and equations produce identical complete outputs here. These known records are selection data, not unseen validation; no general equivalence claim is made for other controls or inputs.','',
'`RESULTS.json` contains every full raw stereo RMS/peak/pass/exact score and output hash. All regressions: none. `audio/H0/000.npy` through `140.npy` and `audio/H1/000.npy` through `140.npy` contain complete untrimmed native float32 stereo outputs. Index i maps directly to `RECORDS.json[i]`; its id is repeated below.','',
'## Complete indexed full raw scores','',
'| Index | ID | H0 RMS FS | H1 RMS FS | H0 max FS | H1 max FS | H0/H1 pass |','|---:|---|---:|---:|---:|---:|---|']
for x in r['rows']:
 a,b=[x['models'][k]['full'] for k in ['H0','H1']]
 lines.append(f"| {x['index']:03d} | {x['id']} | {a['rms_FS']:.17g} | {b['rms_FS']:.17g} | {a['peak_FS']:.17g} | {b['peak_FS']:.17g} | {int(a['pass_1e_6'])}/{int(b['pass_1e_6'])} |")
(O/'REPORT.md').write_text('\n'.join(lines)+'\n')
print({'native_equal':same,'unique_color_controls':len(vals),'target_differences':sum(t['difference']!=0 for t in targets),'goldens':r['baseline_goldens_exact']})
