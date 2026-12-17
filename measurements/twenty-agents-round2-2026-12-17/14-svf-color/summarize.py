from pathlib import Path
import csv,json,sys,hashlib
import numpy as np
from scipy.io import wavfile
p=Path(__file__).resolve().parent
t=p/'trial'
r=json.loads((t/'RESULTS.json').read_text()); rows=r['rows']; rec=json.loads((t/'RECORDS.json').read_text())
with (p/'ALL-RECORDS.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['index','id','H0_rms','H1_rms','delta_rms','H0_peak','H1_peak','delta_peak','nonregression'])
 for x in rows:
  a,b=[x['models'][h]['full'] for h in ['H0','H1']]
  w.writerow([x['index'],x['id'],a['rms_FS'],b['rms_FS'],b['rms_FS']-a['rms_FS'],a['peak_FS'],b['peak_FS'],b['peak_FS']-a['peak_FS'],x['nonregression']])
pooled={}
for h in ['H0','H1']:
 ss=0.;n=0;peak=0.
 for i,x in enumerate(rec):
  y=np.load(t/'audio'/h/f'{i:03d}.npy');ref=wavfile.read(x['reference'])[1];e=y.astype(float)-ref.astype(float)
  ss+=np.sum(e*e);n+=e.size;peak=max(peak,float(np.max(abs(e))))
 pooled[h]={'rms':float(np.sqrt(ss/n)),'peak':peak,'samples':n}
fails=[]
for x in rows:
 if not x['nonregression']:
  a,b=[x['models'][h]['full'] for h in ['H0','H1']]
  fails.append(f"| {x['index']} | {x['id']} | {b['rms_FS']-a['rms_FS']:.17g} | {b['peak_FS']-a['peak_FS']:.17g} |")
report='''# Double TPT/SVF Color realization: rejected

One fixed candidate was frozen, compiled, and scored on all 159 shared known selection/regression recordings. All 159 H0 current-main goldens matched exactly and both complete output sets were finite. H1 improves RMS in 30 records and regresses RMS in 106, with 23 ties. Peak regresses in 43 records. Both models pass 53/159 records at 1e-6 FS; no pass was lost. The strict gate rejects this candidate. No second candidate or output-guided revision was made.

## Exact mechanism and equivalence limits

Color alone replaces its double direct-form-I audio histories with two binary64 trapezoidal-integrator states. Existing reset clears both states. On every processed sample, the unmodified instantaneous normalized coefficient ramp supplies `P=1+a1+a2`, `Q=1-a1+a2`, `g=sqrt(P/Q)`, `k=2*(1-a2)/sqrt(P*Q)`, `A1=1/(1+g*(g+k))`, `A2=g*A1`, and `A3=g*A2`. With old integrator states s1,s2, compute `v3=x-s2`, `v1=A1*s1+A2*v3`, `v2=s2+A2*s1+A3*v3`; update `s1=2*v1-s1`, `s2=2*v2-s2`. Return `x+((b0-1)/A2)*v1`.

For fixed coefficients and zero or consistently transformed initial state, the real-arithmetic bandpass v1 transfer has numerator `A2*(1-z^-2)` over denominator `1+a1*z^-1+a2*z^-2`. Therefore the returned bell has numerator `[b0,a1,1+a2-b0]`. It exactly represents the fixed transfer only when original b1=a1 and b2=1+a2-b0. Original b1/a1 share arithmetic and interpolation, but independent b0/b2 rounding and interpolation can break the second identity. The candidate structurally projects that tiny discrepancy rather than fitting a correction. Reconstruction of g,k and all subsequent operations incur binary64 rounding. This is not bit-equivalence, even for fixed coefficients.

During ramps the TPT integrator coordinates persist without a per-sample similarity transformation. A fixed-transfer equivalence theorem does not imply equivalence between time-varying TPT and direct-form-I recurrences; the state/coefficient interaction is precisely the distinct mechanism tested. Color target generation, existing 32-frame interpolation clock, Float controls, stage wake/sleep and current short-initial-idle replay helpers are untouched. Both HP paths and arithmetic are untouched. No fitted parameters, correction curves, output gain, alignment, normalization, trimming, or reference recapture was used.

## Prior work reviewed

The previous20 `07-color-residual/REPORT.md` tested a double direct-form residual difference recurrence retaining x histories, and rejected 50 RMS regressions. This candidate instead stores trapezoidal integrator states and reconstructs a bandpass section from the denominator. The v15 `exact-color-tdf2/REPORT.md` rejected one fixed-coefficient Float TDF2 arithmetic graph through conditional exact identification; that is neither this double SVF graph nor evidence for it. The previous20 experiment table was also reviewed before this candidate was constructed.

## Fullraw measurements

Every complete stereo sample is used. Pooled RMS weights each scalar sample equally; peak spans all outputs.

| Model | Pooled RMS FS | Maximum FS | Pass count |
|---|---:|---:|---:|
'''
for h in ['H0','H1']:report+=f"| {h} | {pooled[h]['rms']:.17g} | {pooled[h]['peak']:.17g} | 53/159 |\n"
report+='''
## Reproduction and provenance

Run `/Users/cnolet/Documents/New\\ project\\ 2/focus-dynamics-mpc/.venv/bin/python fatstack-twenty-round2-20261217/14-svf-color/run.py` from the workspace on a fresh output directory (the runner refuses to overwrite the existing trial). `trial/H0.cpp`, `H1.cpp`, and `H1.patch` are the precise source pair and patch. `PROTOCOL.json`, `RECORDS.json`, `FROZEN-BEFORE.json` freeze exact source, protocol, the shared execution runner, bridge, headers, and all input/reference/currentgolden hashes before native build or candidate output. The small outer candidate-construction `run.py` was not separately hashed in that pre-output receipt; the generated exact source and executed shared runner were. `BUILD.json` records complete strict clang++ commands and dylib hashes. Both compiler logs are retained. No Git or original source was modified.

`trial/RESULTS.json` contains complete raw measurements, output hashes, and per-record decisions; `ALL-RECORDS.csv` includes every metric difference. `trial/audio/H0/000.npy` through `158.npy` and matching H1 paths retain every native float32 stereo output. `summarize.py` generates this report and CSV without candidate changes. These 159 reused known records are selection/regression evidence, not independent unseen validation.

## Every strict-gate failure

Positive deltas are regressions. All cases that regress either metric are retained below and in the complete results.

| Index | Record | RMS delta FS | Peak delta FS |
|---:|---|---:|---:|
'''
report+='\n'.join(fails)+'\n'
(p/'REPORT.md').write_text(report)
(p/'POOLED.json').write_text(json.dumps(pooled,indent=2)+'\n')
print(json.dumps({'pooled':pooled,'failed_records':len(fails),'goldens':r['baseline_goldens_exact']}))
