# Analytical normalized limiter — no promotion

The one frozen candidate replaced only the existing normalized soft limiter's 4096-interval double tanh interpolation with `std::tanh(argument)`. Knee state, start/span, ceiling, linear and hard-clip branches, argument>=8 saturation, sign handling and all other arithmetic/control/state remain byte-for-byte inherited. No fit, table generation, correction, gain adjustment, alignment, trimming or normalization was used. The unused tanh table remains to keep the patch minimal. Candidate SHA256: `884763f740558424a0b9e8ed71d7ef9f73c098e98b668c0930c7665804dbc436`.

This deliberately reevaluates a rejected mechanism. The earlier `FATSTACK-build/fatstack-mpc/measurements/refinement-v8-2026-12-15/limiter-transcendental` analytical-double-tanh experiment failed per-corpus/rate mean RMS gates at v7 44.1/48kHz over 1056 known records. That failure stands. Its surrounding baseline used explicit FMAs; this trial applies the same local analytical-tanh substitution to current c655 while preserving current arithmetic. Earlier twenty-agent experiment tables, round2 rational knee and round3 Hermite limiter results were reviewed. This is no novelty claim.

The hypothesis was that interpolation changes are unlikely to resolve a meaningful existing discrepancy; the new shared proxy evaluates this prospectively without selling tiny raw numerical gains as hearing improvements. Actual strict C++17 native H0/H1 compilation and rendering completed successfully on all159 known selection/regression records. All159 H0 goldens matched exactly and all318 stereo outputs were finite. Independent reload verified every compressed array's shape, finiteness and raw sample hash (`ARRAY-AUDIT.json`).

| Measure | Result |
|---|---:|
| Complete RMS better / worse / tied | 55 / 42 / 62 |
| Complete peak worse | 1 |
| Old strict nonregression failures | 43 |
| Peak<=1e-6FS passes H0 → H1 | 53 → 53; zero lost |
| Active proxy records | 141 of159 |
| Pooled heuristic loss H0 → H1 | 0.0190766612863514 → 0.01907665036740946dB |
| Material proxy improvement | false |
| Proxy p95 guard failures / strong spectral improvements | 0 / 0 |
| Silence controls exact H0/H1 | 18 / 18 |

The pooled proxy improvement is only1.0919e-8dB and fails the frozen material-improvement rule. Largest complete RMS improvement is6.5474e-10FS (`r96000/p8192/F100_before65/expired_wake`); largest loss is1.4148e-9FS (`known930/main-r44100-immediate/grid_F0_C0_G3/probe.wav`). These numbers are numerical observations, not hearing thresholds.109 records change output words. Maximum candidate-minus-baseline sample difference is5.960464477539063e-8FS, with pooled sample RMS3.2603828135219384e-9FS. Maximum p95 increases are9.80498e-6dB spectral,6.22991e-8dB envelope and2.60853e-6dB interaural. All76 records with any positive proxy loss/p95 delta remain in `PROXY-REGRESSIONS.json`; all43 raw failures remain in `RAW-REGRESSIONS.json`. `FAILURES.json` preserves IDs and lost-pass/guard outcomes.

Result: `NO_PROXY_PROMOTION`. A passing degradation guard alone does not justify promotion when no material discrepancy improves. No fresh-reference acquisition, wrapper/MPC/CPU validation or adoption was undertaken. The shared proxy is exploratory; human blinded listening is required for inaudibility claims, and none is made here.

Reproduce from workspace root with `focus-dynamics-mpc/.venv/bin/python -B fatstack-perceptual-round4-20261217/17-analytic-limiter/run.py`, choosing a fresh trial destination because frozen outputs cannot be overwritten. `run.log` records the successful execution. `OUTER-FROZEN-BEFORE.json` freezes the exact outer script, candidate source, protocol, shared method and historical evidence before native outputs. `trial/FROZEN-BEFORE.json` additionally freezes input/reference/golden/header/build-source dependencies before compilation. Both were reverified (`VERIFIED-FREEZES.json`). Exact sources/patch, strict compiler commands/library hashes/logs, protocol and records are under `trial/`; all raw results are in `trial/RESULTS.json` and `trial/SUMMARY.json`, all complete proxy metrics in `trial/PERCEPTUAL.json`, and all318 complete stereo arrays in `trial/audio/{H0,H1}/*.npy.gz`, hardlinked to shared content-addressed storage by the required runner. No shared source, repository or Git state was modified.
