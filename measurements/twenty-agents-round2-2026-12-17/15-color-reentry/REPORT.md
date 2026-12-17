# Experiment 15: Color-only expired reentry reset

Strict result: **REJECTED**. Shared159 has 15 RMS improvements and 12 RMS regressions, zero peak regressions, and 53 passes at 1e-6 FS for both H0 and H1. All outputs are finite and all 159 current-main H0 goldens are bit exact. 27 outputs differ between H0 and H1. No promotion is warranted.

The private candidate resets only the Color biquad x1/x2/y1/y2 stereo audio history when stage 2 was asleep, its pre-begin quiet counter is at least sampleRate, and begin wakes the stage. Biquad::reset leaves coefficients intact. HP/gain/compressor/limiter histories, coefficient targets and clocks, and existing exact short-initial-wake recovery remain unchanged. Initial short silence does not satisfy this reset trigger.

The current IdleGate already supports wake/sleep detection and expiration, but begin only sets awake and quiet; it does not reset the Color audio memory. Thus this candidate changes actual processing behavior. Prior general keep/reset v5 work exists; this experiment tests its narrower Color-only scope and is not a novel general reset proposal.

The 159 records are reused selection/regression data, not independent unseen validation. The strict screen was frozen before output; regressions were preserved, with no retuning. No reference capture, fitting, output normalization, alignment or trimming was performed.

## Reproduction and provenance

Run from the workspace root:

```sh
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/15-color-reentry/run.py
```

`run.py` defines the precise candidate and protocol and calls the unchanged shared runner. Use a new empty trial directory for reruns. The frozen files are `trial/H0.cpp`, `trial/H1.cpp`, `trial/H1.patch`, `trial/PROTOCOL.json`, and `trial/RECORDS.json`. `trial/FROZEN-BEFORE.json` records source/protocol/records, shared runner, bridge, math header, SDK headers, and all input/reference/current-golden hashes before compilation and candidate output. `trial/BUILD.json` holds both exact strict clang++ commands and native-library hashes; both compile logs are in `trial/build/{H0,H1}/compile.log`. The shared runner uses -O3, -fno-fast-math, -ffp-contract=off, and -fno-associative-math.

All full raw output arrays are retained as `trial/audio/{H0,H1}/000.npy` through `158.npy` (318 files). Per-case RMS/peak scores and output hashes are in `trial/RESULTS.json`. `trial/FAILURES.json` retains every rejecting record.

## Every strict failure

| Index | ID | H0 RMS FS | H1 RMS FS | H1 minus H0 |
| --- | --- | ---: | ---: | ---: |
| 18 | v7/v7ref84/0877 | 5.0051360258872673e-06 | 5.0051360846380807e-06 | 5.87508133912144e-14 |
| 24 | v7/v7ref84/0883 | 5.0068329303557486e-06 | 5.0068331477782523e-06 | 2.1742250367999278e-13 |
| 26 | v7/v7ref84/0885 | 5.0037917123957743e-06 | 5.0037929008097588e-06 | 1.188413984462653e-12 |
| 27 | v7/v7ref84/0886 | 0.0039584121594862529 | 0.0039584121594863249 | 7.1991024253037494e-17 |
| 46 | v7/v7ref84/0908 | 3.5727892518909228e-06 | 3.5727900956753623e-06 | 8.4378443952927559e-13 |
| 50 | v7/v7ref84/0912 | 0.0023814185824818325 | 0.0023814185824818511 | 1.8648277366750676e-17 |
| 52 | v7/v7ref84/0914 | 3.5657790375536863e-06 | 3.5657815127141395e-06 | 2.4751604532177621e-12 |
| 53 | v7/v7ref84/0915 | 0.0022194085048257988 | 0.0022194085048258031 | 4.3368086899420177e-18 |
| 54 | v7/v7ref84/0916 | 3.571139464654668e-06 | 3.5711412521556056e-06 | 1.7875009376380519e-12 |
| 55 | v7/v7ref84/0917 | 0.002408222215661766 | 0.0024082222156619334 | 1.6740081543176188e-16 |
| 74 | v7/v7ref84/0939 | 1.2476441451785412e-05 | 1.2476443244568987e-05 | 1.7927835746571171e-12 |
| 81 | v7/v7ref84/0946 | 0.019966882049643236 | 0.019966882049643239 | 3.4694469519536142e-18 |
