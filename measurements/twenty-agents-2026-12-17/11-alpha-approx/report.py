from pathlib import Path
import json,csv,hashlib
import numpy as np
p=Path(__file__).resolve().parent;t=p/'trial'
x=json.loads((t/'RESULTS.json').read_text());rows=x['rows'];records=json.loads((t/'RECORDS.json').read_text())
cols=['index','id','cohort','H0_rms_FS','H1_rms_FS','H0_peak_FS','H1_peak_FS','H0_pass','H1_pass','regression']
with (p/'ALL-RECORD-METRICS.csv').open('w') as f:
 w=csv.writer(f);w.writerow(cols)
 for r in rows:
  b,c=[r['models'][k]['full'] for k in ['H0','H1']]
  w.writerow([r['index'],r['id'],r['cohort'],b['rms_FS'],c['rms_FS'],b['peak_FS'],c['peak_FS'],b['pass_1e_6'],c['pass_1e_6'],not r['nonregression']])
reg=[r for r in rows if not r['nonregression']]
text='''# Rejected: isolated public fastapprox Color alpha sinh

One source candidate was frozen, compiled and evaluated on all 141 existing selection recordings. H0 reproduced all 114 main golden arrays exactly; both renders were finite on every recording. RMS improved on 52, regressed on 70 and was equal on 19. Peak error improved on {peak_improved}, regressed on 29 and was equal on {peak_equal}. Fullraw 1e-6 peak passes remain 49/141 for H0 and H1, with no lost passes. {regcount} records violate the joint nonregression gate. This is rejected and provides no sonic-identity claim.

## Numerical scope and prior evidence

Only the hyperbolic-sine realization in Color alpha changes. The existing Double argument `(log(2)/2)*1.893*w/sin(w)` is divided by Double log(2), rounded to Float, passed to existing public `fatstackMath::exp2` at positive and negative exponents, subtracted and halved in Float, then promoted to Double and multiplied by the unchanged Double sine. Double sine/cosine, bandwidth1.893, amplitude, normalization denominator, coefficient arithmetic, state, timing and controls are preserved. This does not retest an all-Float coefficient graph. No fitted constants or conditional-coefficient values were added.

The existing adapter is from Paul Mineiro's public fastapprox revision `259f553d6f8463e4cb4ad5d0275bf2960ae98e41`, licensed BSD-3-Clause; the full notice is preserved in each build's `FastApproxMath.h`. Its existing explicit FMA and constants are used unchanged. Source: https://github.com/etheory/fastapprox .

Reviewed V6 `color-target-constraints/EXHAUSTIVE-SINH-DECLARATION.json`, `EXHAUSTIVE-SINH-BOUNDS.json` and the generating `tools/analyze_color_sinh_bounds_v6.py`. Those studies excluded standard sinh, public fastsinh and public fastersinh under the declared fixed BW1.9 conditional C1 coefficient enclosure, including 31 Float argument values and deliberately loosened bounds. This BW1.893 current-main full-audio test neither overturns that scoped exclusion nor identifies any proprietary sinh implementation. V16's conditional coordinate-bound review likewise warns against treating inferred held coefficients as directly observed private registers.

## Reproduction and frozen evidence

Run `focus-dynamics-mpc/.venv/bin/python fatstack-twenty-agents-20261217/11-alpha-approx/run.py` from the workspace in a fresh trial folder (the runner intentionally refuses to overwrite this trial). `trial/PROTOCOL.json`, `H0.cpp`, `H1.cpp`, `H1.patch`, and `FROZEN-BEFORE.json` contain the fixed protocol, complete source/diff, and hashes of inputs, references,114 goldens, source, runner, bridge and headers before compilation/output. `BUILD.json` records both exact compiler commands and dylib hashes; compile logs are retained. Compilation uses O3 with fast math, contraction and associative math disabled, with public exp2's explicit FMA preserved.

`trial/RESULTS.json` contains fullraw RMS/maximum and pass/exact flags for every record/model; `ALL-RECORD-METRICS.csv` provides the same raw scores in a flat table. Complete native Float32 stereo arrays are retained at `trial/audio/H0/NNN.npy` and `trial/audio/H1/NNN.npy`; NNN is the zero-padded, zero-based index in frozen `trial/RECORDS.json`. Raw-array SHA256 values are in RESULTS. No alignment, trimming, gain adjustment or recording-specific correction was used. Existing selection data are not unseen validation.

## Every regression

All values below are fullraw stereo errors in FS. A row regresses if RMS or peak increases, or an existing pass is lost. {regcount} rows follow.

| Index | Record | H0 RMS | H1 RMS | H0 max | H1 max |
|---:|---|---:|---:|---:|---:|
'''.format(peak_improved=sum(r['models']['H1']['full']['peak_FS']<r['models']['H0']['full']['peak_FS'] for r in rows),peak_equal=sum(r['models']['H1']['full']['peak_FS']==r['models']['H0']['full']['peak_FS'] for r in rows),regcount=len(reg))
for r in reg:
 b,c=[r['models'][k]['full'] for k in ['H0','H1']]
 text+=f"| {r['index']} | {r['id']} | {b['rms_FS']:.17g} | {c['rms_FS']:.17g} | {b['peak_FS']:.17g} | {c['peak_FS']:.17g} |\n"
text+='\nNo production, Git, shared source, installed device or reference recordings were changed. Only this assigned experiment folder was written.\n'
(p/'REPORT.md').write_text(text)
# Include complete artifact hashes after the report; this is additional post-output integrity evidence.
files=[q for q in p.rglob('*') if q.is_file() and q.name!='FINAL-HASHES.json']
(p/'FINAL-HASHES.json').write_text(json.dumps({str(q.relative_to(p)):hashlib.sha256(q.read_bytes()).hexdigest() for q in files},indent=2)+'\n')
print('Regressions',len(reg),'arrays',len(list((t/'audio').rglob('*.npy'))))
print((p/'REPORT.md').read_text()[:600])
