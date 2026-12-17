# Experiment 13: mixed precision Color TDF2 rejected

One frozen native candidate was compiled and tested on all 159 shared known selection/regression records. RMS improved on 32, regressed on 104, and remained equal on 23. Peak regressed on 62. 108 records failed the strict individual RMS/peak gate. Both models passed 1e-6 FS on 53 records; no previous pass was lost. All outputs were finite and all 159 currentmain H0 goldens were bit exact. This candidate is rejected without follow-up tuning or promotion.

Only the Color audio realization changes. The output is y=b0*x+double(z1); next states are z1=float(b1*x-a1*y+double(z2)) and z2=float(b2*x-a2*y). z1/z2 are binary32 fields; coefficients, input, products, addition/subtraction and returned output remain binary64. Strict compiler flags disable contraction, so no implicit FMA is used. Color reset clears both added fields. HP measured and interpolated branches retain the existing state and methods. Color target design, control clocks, coefficient interpolation, gain range and long/short wake helpers are untouched. No physical parameters were fitted.

Reviewed the earlier20 experiment table and residual report, v15 exact-color-tdf2 REPORT (conditional fixed Float coefficient/FMA graph rejection), v6 trial_color_precision_v6.py (Float DFI/FMA), and v4 research_color_v4.py (target coefficient arithmetic). The new graph combines double arithmetic with float-only TDF2 state storage, distinct from those pure Float/FMA or binary64 state graphs. These prior rejections do not establish the new graph matches the reference.

Worst RMS increase: v7/v7ref84/0874: 0.001559824268 FS. Worst peak increase: v7/v7ref84/0882: 0.0610167533159 FS. 139 records changed native words. Full per-record values and all failures are preserved in ALL-RECORDS.csv, FAILURES.json and trial/RESULTS.json. No alignment, normalization, trimming, output-gain fitting, proprietary inspection, device or Git changes occurred.

run.py defines the sole candidate and protocol before output. PRE-OUTPUT-FREEZE.json pins candidate/script/shared-runner hashes. The unchanged shared runner then froze exact sources, patch, protocol, records, shared files, SDK headers and input/reference/currentgolden hashes before either compilation or output in trial/FROZEN-BEFORE.json. Audit rechecked all 370 frozen files successfully. Exact patch is trial/H1.patch; candidate.cpp and trial/H1.cpp hold the source. trial/BUILD.json contains full commands, strict flags, SDK includes and dylib hashes; trial/build/H0/compile.log and H1/compile.log preserve compiler logs.

Reproduce from the workspace root, using a fresh trial destination because freezes must never be overwritten:

```sh
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/13-tdf2-mixed/run.py
```

trial/RECORDS.json maps every index to its complete input/reference/golden and schedule. Complete untrimmed stereo native float32 output arrays for both models are trial/audio/H0/000.npy through 158.npy and corresponding H1 files (318 files total). ARRAY-INDEX.json gives shapes, paths and changed-word counts. AUDIT.json gives freeze checks and worst deltas. These 159 reused records are selection/regression evidence, not independent unseen validation. No claim is made about untested rates, coefficients or arithmetic graphs.
