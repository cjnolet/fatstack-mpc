# 04: one global physical Color bandwidth — rejected

The prospectively selected bandwidth was **1.8929012026074095 octaves**, replacing only the physical RBJ bandwidth literal `1.893`. Strict nonregression and the separately frozen numerical engineering gate both **FAILED**. No source was promoted and no postvalidation tuning occurred. No fitted output gain.

## Frozen design

Read shared source/runner and the prior20 experiment table. Prior Color FMA, half-angle, residual realization and public sinh experiments varied numerical realization; this experiment preserves that realization and optimizes one scalar physical parameter. Read prior v8 `posthoc-high-color-public-nodes/probe.py`, which explicitly calls1.893 a coarse model parameter. None of its fitted nodes or coefficients was imported.

Before any candidate build/output, `FROZEN-BEFORE-FIT.json` pinned this script, protocol, record manifest, shared implementation/runner/header and every input/reference/current-golden hash. Exact split and selection rule are in `PROTOCOL.json`.

Train consists exclusively of shared indices41,42,45,46:48000Hz static Color.37/.73, independent white and program bus. Objective is arithmetic mean of the four complete raw stereo MSEs. All155 other known records were reserved, including every44100/96000Hz record, all automation/history records and the48k Color0,.019,.089,.25,1 settings. These are reused known validation/regression controls, not independent unseen validation.

Five fixed grid values1.890,1.892,1.893,1.894,1.896 were evaluated on train only. The predefined three-point quadratic vertex was eligible and evaluated once. Minimum objective among nonbaseline candidates selected the vertex; ties were prospectively resolved by distance from baseline then lower bandwidth. This rule also ensured one changed candidate would be tested if the baseline won. Here the changed vertex beat baseline on the frozen train objective. Candidate source and selection were frozen in `SELECTION-FROZEN.json` before the full159 trial. No validation result affected selection.

## Native measurements

Train mean MSE: baseline **1.6467065417211947e-08**, candidate **1.6452790609986033e-08**, improvement **0.08668701%**. Aggregate improvement hides per-record regressions even within train.

| Cohort | Records | RMS better | RMS worse | Peak worse | Strict failing records | Engineering failing records |
|---|---:|---:|---:|---:|---:|---:|
| Frozen train |4|2|2|3|3|2|
| Known validation |155|63|72|31|77|23|
| Total |159|65|74|34|80|25|

All159 current H0 goldens matched exactly and all native outputs were finite. Baseline and candidate each passed1e-6FS on53 records; no pass was lost. Nevertheless, the strict peak/RMS gate rejects80 records. The separately prospectively declared engineering gate permits <=1e-6FS increase in each per-record RMS and peak, while retaining no-lost-pass; it rejects25 records. It does not change the strict failed outcome.

Worst regression: `benchmark/44100/F100_C100_G0`, peak error increase **0.00022283941507339478FS**, RMS error increase **5.442183818606676e-06FS**. The highest train peak regression was7.811188697814941e-05FS. Full individual regressions are retained in `GATES.json`, `RESULTS.csv`, and `trial/RESULTS.json`.

| Rate | Records | RMS better | RMS worse |
|---|---:|---:|---:|
|44100|61|29|24|
|48000|49|16|27|
|96000|49|20|23|

## Reproduction and evidence

Executed from `/Users/cnolet/Documents/New project 2`:

```sh
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/04-bandwidth/run.py > fatstack-twenty-round2-20261217/04-bandwidth/run.log 2>&1
```

Requires a fresh owned output directory because freezes cannot be overwritten. Each grid/vertex evaluation preserves exact native source, full train outputs, compile command/log, library hash and scores in `fit/00` through `fit/05`. `FIT-RESULTS.json` retains every objective, including worse candidates. `candidate.cpp` is the final changed source; `trial/H1.patch` is the exact one-line patch. `trial/BUILD.json` records the actual clang++17/O3 build commands with strict floating point flags and SDK paths. `trial/FROZEN-BEFORE.json` pins native trial inputs/source/protocol; all hashes were rechecked after execution. `trial/audio/H0/000.npy` through158 and corresponding H1 files preserve complete native output for every record. No alignment, normalization, trimming or calibration was applied.

The tiny aggregate train benefit provides no support for changing the global bandwidth. A universal scalar cannot resolve this corpus under the current model and gates; this bounded test does not identify the reference filter internals.
