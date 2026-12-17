# Exact short-wake control replay acceleration

The private Float32 plateau accelerator preserves the prior H3 audio on all 24 selected complete recordings, but its ordinary-rate CPU regressions block promotion. No production source or installed plugin changed.

## Tested mechanism

The prior V21 H3 candidate replays dormant controls exactly and materially improves short-silence matching, but fails realtime callback budgets. This experiment changes only that replay helper: it searches monotone constant-ULP-displacement plateaus in a same-sign Sterbenz region, then jumps a certified plateau. All other cases use the original scalar recurrence. No approximate exponential, fitted gain, per-setting table, iteration cap or audio delay is introduced.

When subtraction is exact and both state and successor stay in one Float32 binade, the fused affine recurrence has a monotone integer displacement. Equal displacement at both interval endpoints certifies the interior. Scalar handling retains the current step, target-word absorption, stagnation snap and signed zeros. This is a bounded numerical study, not a formal proof over every possible Float32/compiler/denormal configuration.

## Correctness and audio

All 1,960 original V21 construction cases and 2,000 deterministic extra cases match scalar replay and the next current-sample word exactly. Cases cover seven rates through 3.072 MHz, supported Gain/Makeup/Threshold targets, finite random seeds/targets and signed-zero combinations.

The private H2, prior H3 and accelerated H4 native models were independently compiled using the established strict CLT -O3 flags. All 24 H2 and H3 outputs reproduce their retained caches word for word; every H4 complete output equals H3 word for word. The panel uses all eight previously known prefix48 silent lengths, repeat A, and all three control arms at 44.1 kHz. These are selection/regression data, not new independent validation. Each full stereo WAV, source patch, source/record freeze and every raw RMS/maximum error remains available.

Audio improvements relative to H2 belong to the preexisting H3 model. The accelerator adds no new accuracy improvement; it retains those exact H3 words.

| Prefix frames, original arm | H2 full peak / RMS FS | H3 = H4 full peak / RMS FS |
| --- | --- | --- |
| 0 | 0.00692087412 / 0.000369272368 | 0.00692087412 / 0.000346514574 |
| 256 | 0.72635752 / 0.0179074703 | 0.00937402248 / 0.000301251614 |
| 8192 | 0.967933502 / 0.0267033487 | 0.00856757164 / 0.000497720743 |
| 32768 | 0.967933502 / 0.0256555133 | 0.00856757164 / 0.000478190256 |

## Performance

Seven paired helper timings per condition retain every observation. These times measure a Gain+Makeup+Threshold replay set, not a complete callback or MPC hardware execution. Repetitions are bounded native ARM Mac observations.

| Rate | Fatness | Scalar median µs | Plateau median µs | Speedup (below 1 means slower) |
| --- | --- | --- | --- | --- |
| 44,100 | 0.173 | 46.209 | 335.917 | 0.138× |
| 44,100 | 1 | 51.708 | 339.167 | 0.152× |
| 96,000 | 0.173 | 89.958 | 457.000 | 0.197× |
| 96,000 | 1 | 106.375 | 473.750 | 0.225× |
| 192,000 | 0.173 | 168.000 | 477.083 | 0.352× |
| 192,000 | 1 | 194.791 | 502.958 | 0.387× |
| 384,000 | 0.173 | 307.792 | 545.583 | 0.564× |
| 384,000 | 1 | 362.208 | 545.375 | 0.664× |
| 3,072,000 | 0.173 | 1884.542 | 274.583 | 6.863× |
| 3,072,000 | 1 | 2252.167 | 664.458 | 3.389× |

The high-rate 3.072 MHz helper sets improve 3.39–6.86×, while 44.1–384 kHz sets become approximately 1.5–7.3× slower. Binary-search overhead outweighs skipped iterations at ordinary rates. This mixed result does not solve the original full-callback budget failures. No full callback deadline screen, cross-architecture validation, MPC build or deployment was performed.

## Reproduction and retained failures

Use `check.cpp` and `accelerator.h` with CLT clang++ -std=c++17 -O3 -fno-fast-math -ffp-contract=off -nostdinc++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -isystem /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1. Run the resulting executable to produce HELPER-RESULTS.json. `run_audio.py build` and `run_audio.py run` reproduce the private models and complete audio comparisons with the existing AUDIO-FROZEN-BEFORE.json hash checks. Python requires NumPy and SciPy.

The first helper compile omitted the explicit SDK sysroot and failed in standard headers before numerical execution; BUILD-ATTEMPT1.txt retains the explanation. An initial one-second shell runtime then terminated the correctly compiled helper before it returned. The unchanged executable was rerun with sufficient command time, producing the retained full HELPER-RESULTS.json. No model retry or arithmetic adjustment followed numerical results.

Decision: retain exact-acceleration research only. Ordinary-rate performance regressions and incomplete full-domain/full-callback validation prevent promotion.
