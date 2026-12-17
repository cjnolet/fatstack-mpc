from pathlib import Path
import json,csv,hashlib
import numpy as np
here=Path(__file__).resolve().parent
p=here/'trial-complete'
r=json.loads((p/'RESULTS.json').read_text())
records=json.loads((p/'RECORDS.json').read_text())
rows=r['rows']
fields=['index','id','cohort','rate','H0_rms_FS','H1_rms_FS','rms_delta_FS','H0_peak_FS','H1_peak_FS','peak_delta_FS','H0_pass_1e_6','H1_pass_1e_6','nonregression','output_changed']
with (here/'ALL-RECORDS.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for z in rows:
  b,c=[z['models'][k]['full'] for k in ['H0','H1']]
  w.writerow(dict(index=z['index'],id=z['id'],cohort=z['cohort'],rate=z['rate'],H0_rms_FS=b['rms_FS'],H1_rms_FS=c['rms_FS'],rms_delta_FS=c['rms_FS']-b['rms_FS'],H0_peak_FS=b['peak_FS'],H1_peak_FS=c['peak_FS'],peak_delta_FS=c['peak_FS']-b['peak_FS'],H0_pass_1e_6=b['pass_1e_6'],H1_pass_1e_6=c['pass_1e_6'],nonregression=z['nonregression'],output_changed=z['models']['H0']['raw_sha256']!=z['models']['H1']['raw_sha256']))
aggregates={}
for label in ['H0','H1']:
 n=0;energy=0
 for z in rows:
  shape=np.load(p/'audio'/label/f"{z['index']:03d}.npy",mmap_mode='r').shape
  count=int(np.prod(shape));n+=count;energy+=count*z['models'][label]['full']['rms_FS']**2
 aggregates[label]={'sample_weighted_fullraw_rms_FS':float(np.sqrt(energy/n)),'fullraw_max_FS':max(z['models'][label]['full']['peak_FS'] for z in rows),'stereo_scalar_samples':n}
(p/'AGGREGATES.json').write_text(json.dumps(aggregates,indent=2)+'\n')
reg=[z for z in rows if not z['nonregression']]
lines=['# Color double audio-residual realization: rejected','',
'One candidate was frozen, privately compiled, and tested against all 141 shared records. The current-main H0 reproduced all 114 cached goldens bit for bit. Both outputs remained finite. The candidate fails the strict gate: 50 fullraw RMS regressions, 39 improvements, 52 ties; zero peak regressions. Both models pass 49/141 records at max error ≤1e-6 FS. These are selection data, not unseen validation.','',
'## Fullraw pooled measurements','',
'All complete stereo recordings are retained, with no alignment, gain fitting, trimming or normalization. Pooled RMS weights each scalar sample equally; maximum spans every sample.','',
'| Model | Fullraw sample-weighted RMS FS | Fullraw maximum FS | Pass count |','|---|---:|---:|---:|']
for label in ['H0','H1']:
 a=aggregates[label];lines.append(f"| {label} | {a['sample_weighted_fullraw_rms_FS']:.17g} | {a['fullraw_max_FS']:.17g} | 49/141 |")
lines += ['', '## Exact change and prior distinction','',
'Only Color uses `processColorResidual`. The existing Biquad x histories still retain x1/x2; y1/y2 retain z1/z2 for Color alone. The general binary64 recurrence is `z=(b0-1)*x+(b1-a1)*x1+(b2-a2)*x2-a1*z1-a2*z2`, followed by `y=x+z`. Existing reset clears every history. No constants were fitted. No exact-unity test or bypass was added: when coefficients are exactly unity and residual histories zero, the recurrence yields zero residual structurally. An extant nonzero residual continues its denominator decay. The target arithmetic and 32-frame interpolation, HP calculations/state/paths, raw input and controls are unchanged. The strict build disables reassociation, contraction and fast math.','',
'This is an audio-state coordinate change in binary64 at every Color setting. It differs from agent03’s exact-unity branch; Float DFI and TDF2 work changed full-output state/rounding graphs. The reviewed v16 coupled-current proposal instead stores Float coefficient coordinates (a1,a2,K), reconstructs b0/b2 and changes coefficient evolution. This candidate preserves all five coefficient values and their existing interpolation; its z is an audio residual and never a coefficient. Reviewed sources: v16 color-mechanism-review/PROPOSAL.md and REPORT-CORRECTED.md, plus v15 exact-color-tdf2/REPORT.md. Their conditional rejection does not establish this candidate matches the reference.','',
'## Reproduction and preserved evidence','',
'`run.py` constructs precisely one source candidate and calls the read-only shared runner. `trial-complete/FROZEN-BEFORE.json` pins source, exact patch, input/reference/golden hashes, protocol, RECORDS, bridge and build dependencies before build/output. `BUILD.json` records both complete compile commands and resulting library hashes; `build/H0/compile.log` and H1 counterpart preserve compiler output. `H0.cpp`, `H1.cpp`, and `H1.patch` are the exact source pair and change.','',
'`trial-complete/audio/H0/000.npy` through `140.npy` and H1 counterparts contain all native float32 stereo output samples. `RECORDS.json` is the ordered index-to-record/input/reference/golden mapping. `RESULTS.json` stores every raw RMS/max/pass and output hash. `ALL-RECORDS.csv` exposes every record and every metric difference. No shared source, product checkout, Git state or device was modified.','',
'The initial `trial/` freeze was preserved: its compiler was interrupted by an accidental one-second command timeout before compiler completion and before any candidate output. The identical source candidate was refrozen in `trial-complete/`; no output-guided source revision occurred.','',
'## Every strict-gate regression','',
'All failures below are RMS-only; peak scores do not regress. Tiny numerical changes still fail the exact nonregression rule.','',
'| Index | Record | H0 fullraw RMS FS | H1 fullraw RMS FS | Delta FS |','|---:|---|---:|---:|---:|']
for z in reg:
 b,c=[z['models'][k]['full']['rms_FS'] for k in ['H0','H1']]
 lines.append(f"| {z['index']} | {z['id']} | {b:.17g} | {c:.17g} | {c-b:.17g} |")
lines += ['', 'The changes do not demonstrate an audible similarity improvement. Rejected; no promotion or secondary candidate.']
(here/'REPORT.md').write_text('\n'.join(lines)+'\n')
files=[f for f in here.rglob('*') if f.is_file() and f.name!='FINAL-FILES-SHA256.json']
(here/'FINAL-FILES-SHA256.json').write_text(json.dumps({str(f.relative_to(here)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files},indent=2)+'\n')
print(json.dumps(aggregates,indent=2))
print('changed outputs',sum(z['models']['H0']['raw_sha256']!=z['models']['H1']['raw_sha256'] for z in rows))
print('worst RMS increase',max(z['models']['H1']['full']['rms_FS']-z['models']['H0']['full']['rms_FS'] for z in rows))
