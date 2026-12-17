# 11 Compressor physical curve fit: retain baseline

The prospective nine-point grid selected the unchanged **34 dB threshold range, 0.9 reduction exponent**. No product change is proposed. Mean training proxy loss was **0.0000181107923 dB**, versus **0.171307939 dB** for the next best grid point (35 dB, 0.88). This is a finite local-grid result on two training records, not evidence of a globally optimal compressor model or an audibility judgment.

## Prospective method

`run.py`, `PROTOCOL.json`, `TRAIN.json`, `KNOWN-VALIDATION.json`, private adjustable graph, shared metric, native bridge/math/SDK headers, all input/reference/golden files and outer protocol were SHA256 frozen in `FROZEN-BEFORE-FIT.json` before compiling or producing predictions. Training contains exactly `benchmark/48000/F50_C0_G0` and `benchmark/48000/F100_C0_G0`: static 48 kHz, Color 0, positive Fatness. The remaining 157 of the known159 are validation, including 44.1/96 kHz, Color and event records. These are known data, not unseen validation.

Grid order: Cartesian product range `[34,33,35]` dB and exponent `[.9,.88,.92]`, baseline first, nine evaluations total. Bounds are [33,35] dB and [.88,.92]. The frozen objective is equal-record mean shared active-record proxy loss; exact ties retain the baseline and otherwise declared order. No extra optimization or retuning followed selection. Every per-record training metric, including all eight inferior alternatives, remains in `FIT-EVALUATIONS.json` and `REGRESSIONS.json`.

The private fit graph changes only global threshold range in `db(-range*fatness)` and reduction exponent in the existing float power function. Baseline predictions match the training current goldens exactly. Envelope, controls, makeup, limiter, normalization, UI/parameter ranges, presets and c655 short-wake helpers are retained; threshold replay naturally takes the new global target. There is no fitted makeup/output gain, per-setting table, alignment, normalization or trimming. Only one constant source was selected and frozen in `SELECTED-BEFORE-VALIDATION.json` before full known validation. It is byte-identical to shared baseline c655, SHA256 `c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6`.

## Full raw and shared proxy result

The actual strict native H0/H1 compile and render covers all159 current records. **159/159 H0 current goldens exact; 318/318 arrays finite; all159 H1 outputs byte-identical to H0.** RMS improvements/regressions: 0/0; peak regressions: 0; peak ≤1e-6 FS passes: 53 → 53. The old strict runner reports `REJECT_OR_NO_BENEFIT`, correctly reflecting no improvement. Full raw RMS/peak values are in `trial/RESULTS.json`; both complete stereo float32 outputs are retained as compressed `.npy.gz` hardlinks under `trial/audio/H0` and `trial/audio/H1`.

Shared proxy pooled loss is **0.0190766612863514 → 0.0190766612863514 dB**, status `NO_PROXY_PROMOTION`; no proxy guard failures or strong spectral improvements. Every spectral/envelope/stereo/error-band/inactive-energy score is retained in `trial/PERCEPTUAL.json`. The unchanged candidate has no raw or proxy regressions; all rejected fit-point losses remain explicit. No fresh reference capture, wrapper/MPC performance claim or ABX claim follows an unchanged-source result. Human listening remains uncollected, and this screen cannot establish inaudibility.

## Provenance and reproduction

Earlier experiment tables from all three twenty-worker rounds were reviewed. Prior physical compressor-curve fits used the old raw objective; this is deliberate prospective reevaluation of physical constants with the new shared proxy, not a novel mechanism. Existing separate-log compressor-law failures, normalized-detector failures (round2/17) and threshold dB smoothing failures (round3/15) remain historical failures and are not reclassified.

`trial/H0.cpp`, `trial/H1.cpp`, empty `trial/H1.patch`, `trial/BUILD.json`, compile logs and dylibs preserve exact selected source/build. Flags include C++17 O3, no fast math, no contraction and no associative math. `trial/FROZEN-BEFORE.json` records the complete full-trial freeze. `audit.py` verified both freeze sets, source identity and the hashes/finiteness/identity of all318 compressed arrays; see `AUDIT.json` and `VERIFIED-FREEZES.json`.

Run command from workspace root: `focus-dynamics-mpc/.venv/bin/python fatstack-perceptual-round4-20261217/11-fit-compressor-curve/run.py`. Reproduction requires a new empty owned output folder; frozen trials must not be overwritten. Audit can be rerun with the same interpreter and `11-fit-compressor-curve/audit.py`. No Git, subagents, external source, SDK, installation, device or release was changed.
