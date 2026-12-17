# Normalized linear detector before temporal smoothing: rejected

One fixed candidate was compiled and evaluated on all 159 shared reused selection/regression records. It improves RMS on **0**, regresses RMS on **50**, and regresses peak on **49**. All 50 failing rows are retained in `FAILURES.json`; all 159 full raw scores are in `trial/RESULTS.json`. The 1e-6 FS pass count remains 53/159, with no lost passes. H0 matches all 159 current-main golden outputs exactly. All 318 H0/H1 outputs are finite and retained as complete native float32 arrays in `trial/audio/{H0,H1}/NNN.npy`. Candidate audio is byte-identical to H0 on 109 records.

## Exact mechanism

Only the two detector-envelope lines change, as preserved in `trial/H1.patch` and complete `trial/H1.cpp`:

```cpp
const double normalizedLevel=level/(p[n].threshold*detectorNormalization);
envelope+=(normalizedLevel>envelope?attack:release)*(normalizedLevel-envelope);
const double ratio=envelope;
```

The original follows `level` and divides its envelope by the current smoothed threshold afterward. This candidate follows linear normalized level instead. The linked stereo maximum, attack/release coefficients, threshold smoothing, envelope initialization, normalization constant, power law, audio order and every current short-wake helper remain unchanged. It has the same ideal constant-threshold response with corresponding envelope history; changing Fatness or the startup threshold ramp changes history. Numerical equivalence is not asserted. No constants, parameters, thresholds, gains or output corrections were fitted; no candidate revision followed its outputs.

## Prior scope

Read previous20 `EXPERIMENT-TABLE.md`, v11 `compressor-law/PRIOR-AUDIT.md` and `REPORT.md`, and v8 `dynamics-isolation/temporal-separation/README.md`. Earlier v5 normalized **log** input followers were rejected, and v11 separate logarithms changed post-envelope scalar evaluation. This experiment instead moves division by the moving threshold before a **linear** envelope follower, retaining the public power law. It is also distinct from a dB34 drive split. Existing v8 coordinate evidence already supports the original feed-forward envelope assumption; this full-output trial rejects the tested alternative rather than overriding that evidence.

## Material failures

The largest RMS regression is record142 `r44100/p256/F100_before65/expired_wake`: RMS 3.621302890160481e-6 → 0.11586658141482414 FS, peak 6.628036499023438e-5 → 0.742775946855545 FS. Record23 `v7/v7ref84/0882` changes RMS 0.002689917861513268 → 0.11303658801261869 FS and peak 0.03559212386608124 → 0.8943047299981117 FS. Every other failure remains indexed with both original metrics in `FAILURES.json` and the complete outputs; no alignment, normalization or trimming was used.

## Frozen protocol and reproducibility

`run.py` defines the one exact replacement and embeds its own SHA256 in `trial/PROTOCOL.json`. The shared runner wrote `trial/FROZEN-BEFORE.json` before build or candidate output, hashing source, protocol, records, bridge, public math, SDK headers and every input/reference/current golden. Freeze SHA256: `9b9d460921695b6d9607a600c15766581f9be6edf6bb49b8ff3f70829230a60a`. `trial/BUILD.json` records both exact clang++ commands and resulting library hashes; compiler options include C++17, O3, no fast math, contraction off and no associative math. Build logs and compiled libraries are retained under `trial/build`.

Command from workspace root:

```sh
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/17-normalized-detector/run.py
```

The existing frozen trial must not be overwritten; a reproduction needs a new empty output folder. `summarize.py` verifies unchanged frozen dependencies and hashes/finiteness of every native output; `AUDIT.json` records those checks. These 159 known records are selection/regression data, not independent unseen validation. No source outside this assigned experiment folder, reference capture, Git, SDK, device or deployment was changed. Strict acceptance fails, and the candidate should not be promoted.
