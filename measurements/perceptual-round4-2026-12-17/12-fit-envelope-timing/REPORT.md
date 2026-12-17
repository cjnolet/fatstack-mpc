# 12 — Fit envelope coefficient timing

**Retain baseline; no proxy promotion.** The (1.0, 1.0) attack/release multipliers won the prospectively frozen nine-point grid. This is a physical coefficient identification experiment, not a new envelope topology or a claim of inaudibility. No product/shared source changed.

## Frozen experiment

Read COMMON.md, PERCEPTUAL-PROTOCOL.md and all three prior experiment tables. Earlier float-attack, expm1-release, power/log-envelope, shared-direction-envelope and two-stage-release failures remain historical failures. This prospective fit uses the new shared proxy.

Train exactly two static, non-silence, 48 kHz, positive-Fatness/C0 records: `benchmark/48000/F50_C0_G0`, `benchmark/48000/F100_C0_G0`. All other 157 known records are validation, including all 44.1/96 kHz, Color and control histories. Exact metadata and IDs are in TRAIN.json and KNOWN-VALIDATION.json. These known records are selection/regression evidence, not fresh independent validation.

One private adjustable graph was compiled once with strict native flags. Direct multipliers scale the current prepared attack coefficient `.00839442` and release coefficient `1-double(float(exp(-1/(.0329*44100))))`; each is clamped to [1e-12,1]. The clamp is inactive throughout the grid. Timing here means the existing detector coefficient, not a resampled time constant. Bounds are [.9,1.1] for each multiplier. All other math, c655 replay helpers, gain mapping, UI and wrapper behavior remain unchanged.

Budget exactly nine declared points, baseline first. Objective: equal-weight mean shared perceptual loss over active training records, without gain/time fitting, normalization, trimming or per-setting tables. Select the lowest training loss with baseline winning exact ties. PROTOCOL.json, run.py, graph, split, sources, SDK headers, input/reference/golden hashes were frozen in FROZEN-BEFORE-FIT.json before compilation/predictions. SELECTED-BEFORE-VALIDATION.json froze one constant source before validation. VERIFIED-FREEZES.json confirms hashes unchanged; no search followed validation.

## Training results

| Attack multiplier | Release multiplier | Mean proxy loss dB |
|---|---|---|
| 1.0 | 1.0 | 1.81107923188e-05 |
| 0.9 | 0.9 | 0.0412916768344 |
| 0.9 | 1.0 | 0.0389533628973 |
| 0.9 | 1.1 | 0.103295041559 |
| 1.0 | 0.9 | 0.0730659599695 |
| 1.0 | 1.1 | 0.0636915545649 |
| 1.1 | 0.9 | 0.106150895824 |
| 1.1 | 1.0 | 0.0340014812238 |
| 1.1 | 1.1 | 0.0343253234888 |

All eight changed points lost to baseline; complete per-record features including raw RMS/peak are in FIT-EVALUATIONS.json. Selected source SELECTED.cpp has SHA256 `c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6`, identical to H0.

## Actual compiled 159-record test

Private selected H0/H1 builds completed successfully; exact compiler commands and dylib hashes are in fit-build/BUILD.json and trial/BUILD.json. All 159 H0 golden arrays matched exactly and both models were finite. H1 and H0 are identical: raw RMS improved 0, regressed 0; peak regressed 0; existing 1e-6 peak passes 53 → 53. The other 106 existing failures remain listed in FAILURES.json and full numerical results in trial/RESULTS.json. Historical strict runner result is REJECT_OR_NO_BENEFIT.

Shared proxy all159: `0.0190766612863514` → `0.0190766612863514` dB; status NO_PROXY_PROMOTION. Active known-validation records: 139; validation mean `0.019350885034467` → same. No proxy guard failures and no strong spectral improvement. Full raw and proxy metrics, including every p95, remain in trial/RESULTS.json and trial/PERCEPTUAL.json.

Full stereo H0/H1 outputs for all159 are retained losslessly as trial/audio/H0/*.npy.gz and H1/*.npy.gz, with shared content-addressed compressed blobs. Source diff is trial/H1.patch (empty because baseline selected). Reproduce using the declared Python path and run.py in a new owned folder; frozen trials intentionally cannot be overwritten.

The grid found no reason to change envelope timing. No fresh reference capture, wrapper/MPC/CPU test or human listening was performed. The proxy does not establish audibility or inaudibility. No promotion is proposed.
