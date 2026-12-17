# 06 — Fixed-coefficient feedforward attenuation smoothing: rejected

The one frozen candidate fails both screens on all 159 shared known selection/regression records. RMS improves in 1, regresses in 119 and ties in 39. Peak regresses in 118. There are 119 strict per-record failures. Complete raw 1e-6 FS peak passes fall from 53 to 32: 21 existing passes are lost. All outputs are finite; all 159 H0 current c655 goldens reproduce exactly. No candidate adjustment followed these results.

The additional prospective engineering screen also rejects: 118 records exceed its 1e-6 FS error-increase allowance or lose an existing pass. No nonsilent record with H0 RMS above 1e-5 improves both RMS and peak by at least 1%. All 18 wholly silent negative controls remain bitwise identical; 39 total records are bitwise identical between models. Silence exactness does not offset the audio failures.

## Exact mechanism and prior scope

H1 computes instantaneous linked level divided by the existing smoothed threshold times detectorNormalization. Above unity, desired attenuation uses the original float public `fatstackMath::pow(ratio,-.9f)` with the original ratio float-limit clamp; otherwise desired attenuation is 1. The double attenuation state starts/resets at 1 and advances by `state += (desired < state ? attack : release) * (desired-state)`. Audio reduction directly uses that state. Original production attack/release coefficients remain fixed. This moves temporal smoothing after the instantaneous static compression law. Makeup, HP, Color, limiter, controls/clocks, activity gates, short-initial-idle and long-idle helpers remain inherited. The 17 parameters, IDs, ranges, UI, presets, default 1x and wrapper 32-frame latency are untouched.

This topology is already present in `tools/research_dynamics_v5.py`, domain2, and earlier `research_model_refine.py` mode3. V5 independently fitted attack .01526066517510429 and release .0004594656072866297 in an isolated reference-F0 detector prototype with twice-through warmup, then rejected linear-gain smoothing on independent validation (mean quiet RMS 3.288e-4 versus production 5.708e-8 FS). That exact coverage was inspected before freeze and reported to the coordinator. This bounded related candidate instead fixes current production coefficients, starts cold at unity, and runs the complete current native graph including moving thresholds, startup, silence, idle and automation. No topology novelty is claimed; no exact fixed-coefficient current-native variant was found in this bounded audit. Round1/2 experiment tables and round2 power/log-envelope reports were also reviewed before execution.

## Measured failure

Largest RMS and peak regression: index19, `v7/v7ref84/0878`. RMS rises from 6.367424740718207e-6 to 0.17058543930648404 FS; peak from 4.118680953979492e-5 to 0.9572070650756359 FS.

The only RMS improvement is index133, `benchmark/96000/F0_C25_G0`: RMS 0.0052191999622486175 to 0.00521674527501086 FS (about 0.047%); peak 0.026701748371124268 to 0.02561807632446289 FS. It fails the prospective 1% RMS-improvement requirement.

Lost-pass indices: 85, 88, 91, 94, 97, 100, 102, 103, 104, 105, 106, 107, 108, 109, 113, 114, 123, 132, 149, 150, 156. All primary scores retain complete raw stereo startup, silence, automation and tails without alignment, normalization, trimming or fitted gain.

## Reproduction and retained evidence

Run from workspace root with `focus-dynamics-mpc/.venv/bin/python fatstack-twenty-round3-20261217/06-attenuation-smoothing/run.py`. The script requires a fresh trial folder and deliberately refuses to overwrite this run. Use an owned fresh copy for reproduction.

- `run.py` constructs the asserted exact candidate and prospective protocol. Its pre-output snapshot `trial/frozen-run.py` SHA256 is `ade160579679009fc5b7e89005e440335ca0913a7bd92f65b1a93a71bca96643`.
- `trial/H0.cpp`, `H1.cpp`, `H1.patch` retain exact source/patch. H1 SHA256: `6f7200624658c0e78cd1c25465a23f4ed3329ee8581e4b327036026454b55b09`.
- `trial/FROZEN-BEFORE.json` freezes actual source, outer script, protocol, runner_gzip/runner, records, SDK/build inputs and input/reference/golden hashes before compilation/output. The runner rechecked every frozen hash after generation.
- `trial/BUILD.json` retains actual strict clang C++17/O3 commands and library hashes; no fast math, no contraction or associative math. Full compiler logs and native libraries remain in `trial/build`.
- `trial/PROTOCOL.json`, `RECORDS.json`, `RESULTS.json`, `SUMMARY.json`, `FAILURES.json`, `ENGINEERING-SCREEN.json` and `ENGINEERING-FAILURES.json` retain the complete indexed outcomes and both screens, including every regression.
- All 318 full native outputs remain losslessly compressed at `trial/audio/{H0,H1}/000.npy.gz` through `158.npy.gz`. Read using `gzip.open` followed by `np.load`; `RESULTS.json` records each uncompressed raw-array SHA256.

These are reused known selection/regression records, not independent unseen validation. No new reference acquisition, source promotion, Git action, SDK/device/install change or proprietary implementation inspection occurred.
