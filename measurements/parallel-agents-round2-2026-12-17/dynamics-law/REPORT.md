# Float reciprocal threshold compressor experiment

**Decision: reject; no production promotion.** A Float32 reciprocal of the smoothed threshold improves one isolated mantissa-witness cohort, but worsens the other targeted dynamics cohort and all three broad rate aggregates. All 107 freshly compiled H0 complete outputs exactly reproduce the prior accepted H2 caches; all candidate outputs remain finite.

## Hypothesis and novelty

H2 forms `ratio = envelope / (threshold * detectorNormalization)` using a Double denominator. This one candidate instead computes `inverseThreshold = 1.f / threshold` as Float32, then `ratio = (envelope * double(inverseThreshold)) / detectorNormalization`. It retains the existing Double envelope, attack/release, Float32 smoothed threshold target, public fastpow, reduction-first sample products, makeup and limiter graph. No constant is fitted or changed.

A separately stored reciprocal threshold is a conventional way to implement a compressor's control coefficient; its rounding can differ from division by a combined denominator. The F0/threshold1 cases are negative controls. This is a general arithmetic realization, not identification of reference internals or a new physical threshold law.

Prior review covered V8 scalar-audio/precision-witness, V10 detector/envelope/standard-log/pow-order rejections, V11 current209 witnesses and the first round's continuous-ratio interpolation. V8 already supports the reduction-first Float32 audio multiplication order; it remains untouched. This source changes threshold reciprocal evaluation, rather than repeating those earlier detector, sample-boundary, state, clock or power-helper changes. The review did not find this exact source variant in that bounded prior set; no exhaustive originality claim is made.

The source, exact patch, protocol, original inputs/references, prior H0 outputs, SDK headers, bridge dependency and executor were hash-frozen before compiling or producing new native audio. The gate requires strict complete RMS/peak nonregression on every non-silent record and a material targeted aggregate reduction. All failures remain in place; no successor or tuned version followed output.

## Complete raw results

| Known cohort | Rate Hz | Audio entries | H0 mean RMS FS | H1 mean RMS FS | RMS reduction (negative means worse) | Improved / regressed RMS | H0 / H1 1e-6 passes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v11_C0_mantissas | 96000 | 9 | 4.3551083144e-08 | 4.2488331247e-08 | 2.44024% | 6 / 0 | 3 / 3 |
| v7_broad84 | 44100 | 22 | 0.0012624208346 | 0.0012624212843 | -3.56256e-05% | 5 / 9 | 1 / 1 |
| v7_broad84 | 48000 | 22 | 0.00087735737618 | 0.00087735800444 | -7.16085e-05% | 2 / 11 | 3 / 3 |
| v7_broad84 | 96000 | 22 | 0.0047108057692 | 0.0047108057944 | -5.34518e-07% | 4 / 9 | 3 / 3 |
| v8_C0_dynamics | 96000 | 14 | 2.2707430045e-07 | 2.2727625851e-07 | -0.0889392% | 3 / 3 | 8 / 8 |

There are 107 complete records: 89 audio and 18 silence controls. Overall, 32 audio RMS scores regress, 20 improve and 37 tie. No complete peak regresses, but the worst peak and pass counts remain unchanged in every cohort/rate. The largest errors remain approximately 0.207319 FS in the broad 96 kHz group; the tiny dynamics precision effect does not resolve them. The isolated V11 relative percentage concerns errors near 4e-8 FS and is not a sonic-similarity percentage or evidence of audibility.

All 214 complete native output arrays are retained under `native/`, keyed by zero-based frozen record index and model name. `RESULTS.json` retains every score, complete output hash and exact-count control. A separate reload in `recheck.py` reproduces all 214 raw hashes and complete RMS/maximum errors exactly; this is the same worker's verification, not an independent-agent audit.

The broad V7 material already uses the prior round's documented `.5 + (oldGain-.5)*2/3` normalized conversion to preserve physical dB under H2's expanded Gain range. The original unconverted diagnostic is not used here. Every primary score uses the complete original stereo recording, with no normalization, fitted gain, trimming, alignment or latency compensation.

## Source, scope and reproduction

Baseline H2 source is `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6` from the sonic-research checkout at `477e169d`. The separate remote main has a different raw-core lineage; this study does not assert H2 is the current main implementation. `H1.patch` is the complete private delta. No shared source, product runtime, UI, device, installed plugin, frozen earlier study or Git state is changed.

Use the existing Python with NumPy/SciPy:

```sh
'/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python' run.py run
'/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python' recheck.py
```

`prepare` refuses to overwrite a freeze. To repeat preparation copy `run.py` to a new empty experiment directory, then run `prepare` and `run`. Native libraries use explicit Float32/Double/FMA owned source and strict CLT `-O3` flags. No new reference capture, reserved validation response, proprietary inspection or listening study occurred. These are previously used selection/regression data, not fresh independent generalization evidence.

A more accurate compressor explanation must account for both mantissa witnesses and evolving control/threshold trajectories without sacrificing either; the tested reciprocal realization does not.
