# 03 Continuous Color coefficient timing

No proxy promotion. One fixed candidate was compiled and run on all 159 known selection/regression recordings; no fitting or revision followed output. The shared frozen screening proxy reports **NO_PROXY_PROMOTION**, material improvement=False, and 0 guard failures. These are exploratory features, not an audibility certificate or listening results. Product source is unchanged.

Only emitted Color coefficients change: replace the previous-target 32-sample normalized-coefficient linear interpolation with unchanged `colorFilter(sampleRate,colorFrequencyState,colorGainState)` on every sample, after the existing Float Hz/gain smoothing update. Double RBJ target math and original DF1 audio recurrence remain. Endpoint bookkeeping and activation snap are left in source but no longer drive emitted EQ coefficients; the immediate calculation gives the same first-activation endpoint. All gates, HP, compressor, limiter, shortwake, controls, 17 IDs and wrapper32 are preserved.

## Prior coverage

Read all three prior twenty-experiment tables. Closely related executed trials: round1/08 power-coordinate smoothing, /09 log-frequency smoothing and /10 smoothstep interpolation (strict failures); round2/11 rounds every emitted coefficient to Float after the original interpolation (69 RMS better/68 worse, 43 peak regressions); round3/01 changes sleep clock, /02 smooths knob before Hz, /12 interpolates pole/zero coordinates (all strict and prior engineering failures). The reviewed public `research_color_v4.py` uses phase=i&31, target endpoints at phase0 and a32-span interpolation or Float accumulated ramp. `trial_color_ramp_v6.py` likewise samples targets at phase0 and accumulates Float deltas over32, additionally changing coefficient/kernel precision and own-wake handling. Those studies are related timing/precision coverage, not evidence of a passed every-sample target graph. This is deliberate perceptual reevaluation of continuous-versus32 timing, with no claim that the broader topology is novel or previous failures have been erased.

## Complete results

All159 H0 current-main goldens match exactly. Both native builds use strict clang C++17 O3 with no fast-math, no FP contraction, no associative math. All318 complete stereo Float32 arrays are finite, losslessly retained and verified against native raw hashes; 82 H0/H1 pairs are identical. RMS improves 14, worsens 63, ties 82; peak worsens 45. Old strict gate: REJECT_OR_NO_BENEFIT, 66 failures; complete-record1e-6 peak passes53→53. This old gate is retained historical evidence, not used as the new automatic veto.

Worst RMS increase: index21 v7/v7ref84/0880, .00017809377633244735→.0014709610626628647FS; peak .0024008750915527344→.08110558590851724FS. Worst peak increase: index49 v7/v7ref84/0911, .0036564767360687256→.08746260404586792FS; RMS .00035434400371358617→.0013437082532735344FS. All regressions are in ALL-RECORDS.csv and FAILURES.json, with full metrics in trial/RESULTS.json.

Frozen perceptual proxy: 141 active records. Mean heuristic loss 0.0190766612864→0.0197941119822dB. Strong spectral improvements: 0. P95 increases (including arbitrarily small): spectral 54,10ms envelope 50, stereo ILD 57. Proxy uses24 ERB bands,~42.7ms Hann windows; active band masks require reference energy within60dB of strongest band and≥-90dBFS, envelope masks≥-60dBFS and within60dB of max. Complete mean/p95/max/count, error/reference-band and inactive-band metrics for BOTH models and every record are retained in trial/PERCEPTUAL.json. No alignment, trimming, normalization, per-record gain/time fit, reference capture or listening claim occurs.

Guard failures: []

Strong improvements: []

## Reproduction and evidence

Run `focus-dynamics-mpc/.venv/bin/python fatstack-perceptual-round4-20261217/03-continuous-color/run.py` from workspace only with a fresh trial destination (existing frozen outputs refuse overwrite). `score.py` applies shared/perceptual.py; `summarize.py` reproduces CSV, all old strict failures and audit. `candidate.cpp`, trial/H0.cpp, H1.cpp and H1.patch retain exact source. PRE-OUTPUT-FREEZE.json freezes outer script, candidate, protocol and runner before native output; trial/FROZEN-BEFORE.json additionally hashes all records/input/reference/goldens/SDK/build sources before compilation. AUDIT.json verifies375 frozen entries and318 arrays. trial/BUILD.json retains compiler commands/library hashes; build/H0 and H1 compile logs remain. PROXY-BEFORE.json freezes metric code, shared protocol, scorer and unchanged candidate/results before feature evaluation. Every audio path is trial/audio/{H0,H1}/000.npy.gz…158.npy.gz indexed by trial/RECORDS.json, hardlinked to shared lossless blobs.

No promotion, retuning or inaudibility claim is warranted from this screen. Human blinded ABX is required for an inaudibility claim.
