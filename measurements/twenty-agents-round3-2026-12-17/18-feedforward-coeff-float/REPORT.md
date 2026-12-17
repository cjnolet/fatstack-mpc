# 18: emitted Color numerator Float isolation

Rejected under both prospectively frozen screens. The single fixed candidate casts only instantaneous Color b0/b1/b2 to Float immediately after the existing Double interpolation, then stores their exact Float values in the existing Double fields. a1/a2 remain Double; target calculations, endpoint/interpolation arithmetic, DF1 state/audio, clocks, idle helpers and all other DSP remain untouched. This isolates numerator cancellation precision; it makes no claim about the reference's private implementation.

All159 current c655 H0 goldens reproduced byte-exactly and all native output was finite. RMS improved41, worsened100 and tied18; peak worsened107. Strict joint nonregression failed113 records. Complete-record 1e-6FS peak passes fell53→18, losing35 baseline passes. All18 silence controls remained H0/H1 byte-exact.

The additional engineering screen also failed:104 records violated its per-record <=1e-6FS RMS/peak increase or no-lost-pass conditions. Fourteen nonsilent records with H0 RMS>1e-5FS improved both RMS and peak by at least1%, but those improvements do not excuse the failures. Maximum RMS error increase was0.0011507163988146688FS, index67 `v7/v7ref84/0932` (0.001997427422470748→0.003148143821285417FS). Maximum peak error increase was0.007673695683479309FS, index78 `v7/v7ref84/0943` (0.19447031617164612→0.20214401185512543FS). Full failures, including every lost pass, are retained.

Prior scope was reviewed before freeze: both earlier20 experiment tables, round2/11's report and source (all five emitted coefficients Float), round2/12 mixed DF1 source (Float delays/audio, Double coefficients and accumulation), round2/20 joint scope, and the older `SOURCE-trial_color_ramp_v6.py` (Float target math, cumulative Float ramp, Float DFI/FMA, first wake and zero-gain target together). This numerator-only test is a bounded isolation of that precision hypothesis, not a repeat of its exact source graph. The complementary round3/17 denominator-only assignment was known, but no17 outputs were inspected or used to retune this candidate. No fits, sweeps, correction tables, trimming, alignment or normalization occurred.

Evidence paths relative to this folder:

- `run.py`, `CANDIDATE.cpp`, `PROTOCOL.json`, `OUTER-FROZEN-BEFORE.json`: exact outer executor, source and prospectively hashed protocol/script/source. Hashes verified unchanged after execution.
- `trial/H0.cpp`, `trial/H1.cpp`, `trial/H1.patch`: exact sources and three-line patch. H0 SHA256 is `c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6`.
- `trial/PROTOCOL.json`, `trial/RECORDS.json`, `trial/FROZEN-BEFORE.json`: frozen protocol, all159 indexed records and pre-build hashes of native sources, executor, SDK headers, inputs, references and goldens. The shared runner's legacy freeze text says114; actual records and verified exact goldens total159.
- `trial/BUILD.json`, `trial/build/{H0,H1}/compile.log` and `render.dylib`: strict C++17 O3 native builds, `-fno-fast-math -ffp-contract=off -fno-associative-math`, complete commands and library hashes.
- `trial/RESULTS.json`, `trial/SUMMARY.json`, `SCREENS.json`, `ALL-STRICT-FAILURES.json`, `ALL-ENGINEERING-FAILURES.json`, `MEANINGFUL-IMPROVEMENTS.json`: every full raw stereo score, raw sample hashes, both gates and complete failure/improvement details.
- `trial/audio/H0/000.npy.gz` through `158.npy.gz`, and corresponding H1 files: all318 indexed complete native stereo outputs, losslessly gzip compressed and content-addressed through `shared/runner_store.py`; decompressed exact NPY payload SHA256 is checked by the runner. No output is discarded.

Run from workspace root with `'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round3-20261217/18-feedforward-coeff-float/run.py`. Frozen trials intentionally refuse overwrite; any reproduction needs a fresh owned trial directory.

These159 records are reused selection/regression evidence, not independent validation. No fresh reference capture, product/shared-source/Git/device mutation or release occurred. No candidate tuning followed output inspection. This rejected candidate does not warrant wrapper/MPC parity or CPU promotion testing.
