# Experiment 11: instantaneous Color coefficient float rounding

Rejected under the frozen strict gate. One candidate was compiled and tested against all shared159 reused selection/regression records. All159 H0 currentmain goldens reproduced exactly and all native output was finite. Candidate RMS improved69, regressed68, tied22; peak regressed43. There were89 records failing joint nonregression. Both models passed53 complete recordings at1e-6FS, with no lost passes. These results do not establish unseen validation or whole-plugin identity.

The only source change casts each emitted Color b0,b1,b2,a1,a2 to float immediately after the existing double interpolate call, with conversion back to double storage. Double target calculation/endpoints/interpolation and double audio/state remain unchanged; clocks, helpers, HP stages, Gain range, long-idle and short-initial-silence behavior remain unchanged. This is different from previous float target endpoints, accumulated Float coefficient ramps, allfloat target construction and Float DFI/FMA state. Reviewed earlier20 experiment table, v4 research_color_v4.py, v6 trial_color_ramp_v6.py and trial_color_precision_v6.py, and earlier20 Double FMA scope. No fit, parameter sweep, correction or follow-up source adjustment occurred.

The largest RMS regression is index39 `v7/v7ref84/0901`: baseline0.002246464314728249FS to candidate0.002537875447025257FS, despite a slightly lower peak. Index11 `v7/v7ref84/0870` regresses both RMS (0.008138203771704978 to0.008378450323693193FS) and peak (0.04855123907327652 to0.04998327046632767FS). Every failing record is retained in `trial/FAILURES.json` with full metrics and complete native audio.

Exact implementation and evidence:

- `run.py`: single candidate construction and fixed protocol; script hash included in frozen protocol.
- `trial/H0.cpp`, `trial/H1.cpp`, `trial/H1.patch`: exact sources and five-line patch.
- `trial/PROTOCOL.json`, `trial/RECORDS.json`, `trial/FROZEN-BEFORE.json`: protocol, all159 records, pre-build hashes of source/script protocol via script hash, SDK headers, runner, all inputs/references/current goldens. Runner verified all frozen file hashes unchanged after evaluation.
- `trial/BUILD.json`: complete native compiler commands and dylib hashes; strict clang++ C++17 O3, fno-fast-math, ffp-contract=off, fno-associative-math. Compile logs and render.dylib remain under build/H0 and build/H1.
- `trial/RESULTS.json`, `trial/SUMMARY.json`, `trial/FAILURES.json`: complete raw metrics and all failures.
- `trial/audio/H0/000.npy` through `158.npy`, and corresponding H1 arrays: all318 complete stereo native outputs indexed by RECORDS order, without trimming, normalization or alignment.

Reproduce from workspace root:

```sh
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/11-color-instant-float/run.py
```

The runner intentionally refuses to overwrite the frozen trial; use a new private trial folder for any independently authorized reproduction. All work stayed in this experiment folder. No shared/product/Git/device changes or reference captures were made.
