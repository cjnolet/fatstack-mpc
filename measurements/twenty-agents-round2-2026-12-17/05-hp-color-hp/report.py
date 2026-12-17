from pathlib import Path
import json,hashlib,csv
here=Path(__file__).resolve().parent
trial=here/'trial'
r=json.loads((trial/'RESULTS.json').read_text());rows=r['rows'];fails=[x for x in rows if not x['nonregression']]
with (here/'FAILURES.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['index','id','rate','H0_rms_FS','H1_rms_FS','H0_peak_FS','H1_peak_FS','H0_pass_1e_6','H1_pass_1e_6'])
 for x in fails:
  a,b=(x['models'][s]['full'] for s in ('H0','H1'));w.writerow([x['index'],x['id'],x['rate'],a['rms_FS'],b['rms_FS'],a['peak_FS'],b['peak_FS'],a['pass_1e_6'],b['pass_1e_6']])
text='''# Experiment 05: HP1 -> Color -> HP2

Rejected on the frozen strict gate. Both private variants actually compiled and rendered all 159 shared records. H0 matches all 159 current-main goldens exactly; every output is finite. H1 improves RMS on 25 records, worsens RMS on 111, and worsens peak on 65. There are 111 failed complete-record nonregression cases. Both variants pass 53 records at peak <=1e-6 FS, with zero lost passes. H1 changes output words on 139 records.

The sole source change is filter visitation order `{0,2,1}` in place of `0,1,2`. Stage indexes retain HP1, HP2, Color roles, including each filter's state, coefficient target/state, measured-HP own-wake ramp and activity gate. All parameter clocks, gains, downstream behavior and exact shortwake helpers remain byte-for-byte unchanged. Gate inputs naturally follow the proposed signal order. No fitting, parameter adjustment or changes after observing candidate output occurred.

The earlier twenty-agent EXPERIMENT-TABLE was read before freezing. Its Color arithmetic/interpolation/decoding and HP rate-warp experiments do not duplicate this structural stage-order mechanism. LTI commutation does not establish startup, time-varying or finite-precision equivalence; the measured regressions reject this candidate for the current implementation. These 159 records are reused selection/regression data, not independent unseen validation. No new reference captures were used.

Largest RMS regression is record 121, `benchmark/44100/F100_C25_G0`: RMS 0.00014523187040241212 -> 0.0028304559504767567 FS and peak 0.01307588815689087 -> 0.17764931917190552 FS.

## Reproduction and retained evidence

Run from the workspace root:

```sh
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/05-hp-color-hp/run.py
```

The runner refuses to overwrite its frozen trial; reproduction requires a new empty trial path. `run.py` is the exact candidate construction and run script; its SHA-256 is prospectively pinned in `trial/PROTOCOL.json`. `candidate.cpp` and `trial/H1.cpp` are the exact tested source; `trial/H1.patch` is the complete one-line patch. `trial/FROZEN-BEFORE.json` pins H0/H1 sources, scripts, protocol, records, SDK headers and all input/reference/current-golden hashes before build/output. Frozen hashes are rechecked by the shared runner after evaluation. `trial/BUILD.json` records exact strict clang++ build commands and dylib hashes; both `trial/build/H0/compile.log` and `trial/build/H1/compile.log` are retained. Flags include `-O3 -fno-fast-math -ffp-contract=off -fno-associative-math`.

`trial/RECORDS.json` retains the complete records, `trial/RESULTS.json` contains full unrounded per-record RMS/peak and raw output hashes for both models, and `trial/SUMMARY.json` contains counts. Complete indexed native outputs remain in `trial/audio/H0/000.npy` through `158.npy` and `trial/audio/H1/000.npy` through `158.npy` (318 arrays total). `FAILURES.csv` retains every failed record with unrounded metrics. No original repository or shared source was modified. No Git operations or subagents were used.

## Every failed record

| Index | ID | H0 RMS FS | H1 RMS FS | H0 peak FS | H1 peak FS |
| ---: | --- | ---: | ---: | ---: | ---: |
'''
for x in fails:
 a,b=(x['models'][s]['full'] for s in ('H0','H1'))
 text+=f"| {x['index']} | {x['id']} | {a['rms_FS']:.17g} | {b['rms_FS']:.17g} | {a['peak_FS']:.17g} | {b['peak_FS']:.17g} |\n"
(here/'REPORT.md').write_text(text)
print('report written; failures:',len(fails),'arrays:',len(list((trial/'audio').rglob('*.npy'))))
