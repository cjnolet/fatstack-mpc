# Static controls and portable arithmetic, FATSTACK 0.2.7

FATSTACK keeps settled knob targets dependent on the current settings. The actual VST3 passes the new matched-input, matched-time history tests for all four controls. The portable arithmetic update preserves the established Apple Silicon sound while removing the measured Intel rounding differences on the new validation suite. It does **not** establish sonic or sample identity to Sausage Fattener.

## Static controls: the user requirement

The [control contract](../../docs/STATIC-CONTROLS.md) distinguishes knob targets from normal filter/compressor audio state. No previous-position lookup or history-dependent coefficient endpoint is part of the production model. Short smoothing remains. Absolute EQ targets are recomputed from the current controls; rejected float coefficient-accumulation models were never promoted.

The [four-knob regression](fatstack-static-contract/README.md) renders 72 actual 0.2.6 VST3 recordings at 44.1/48/96 kHz: six final Output/Fatness/Color/Gain combinations, four paths and identical periodic input words. Settings exercise low/high Color, compression, limiting and positive/negative trim. All 162 meaningful raw history comparisons at 2/10/20-second holds pass 1e-6 FS. Worst maximum is 2.98023224e-8 FS, falling to 1.45519152e-11 FS at 20 seconds. Literal float words differ at only 34 of 5,078,700 samples. There is no gain fitting, alignment or normalization.

The separate [96 kHz Color study](settled-controls/README.md) includes 64 actual recordings across FATSTACK and Sausage Fattener, using four final Colors, four paths and full/half input controls. FATSTACK's 20-second worst history difference is 9.31322575e-10 FS, with a maximum measured tone-amplitude difference of 5.085e-10 dB. Activity, headroom, exact amplitude scaling, parameter words, event splits and phase are checked; independent audits reproduce the window comparisons.

The broader earlier claim about reference history was overstated. A finite output difference alone does not prove a lasting or audible change in the intended static transfer. The new reference experiment does retain larger low-Color differences through 20 seconds, with correctly matched controls and input times, but it does not identify their internal cause, intended behavior or infinite-time limit. Those observations do not override the user's requirement for FATSTACK.

Same-history output at different absolute times can still evolve: the loud static regression has a .00472665 FS difference between its 10- and 20-second windows. That is separate from the matched-time knob-path comparison, which passes. Ordinary audio state and finite-precision processing remain; universal stationarity or perceptual identity is not claimed.

## General arithmetic fix

[Architecture isolation](architecture/README.md) traces the old Intel/ARM discrepancy to implicit floating-point contraction and linear parameter conversion. The update explicitly names the established ARM fused operations using portable `std::fma`, including the double biquad's actual order: round `b1*x1`, then fuse `b0*x`, `b2*x2`, `-a1*y1` and `-a2*y2`. The measured float HP kernel is unchanged.

The core performs its own explicit linear Float decode, retaining the normal fallback and finite guards. The desktop's JUCE range uses explicit fused conversion from normalized to plain values, with the existing inverse and SDK round trip. Factory decoding follows the same operation. It does not replace the bridge with direct-normalized writes, edit the shared SDK, change parameter IDs/ranges, alter state format or enable fast math/FMA-only instructions.

The mapping probe covers 262,260 parameter words. The proposed mapping changes zero old ARM words and has zero cross-architecture differences; all 28 factory values likewise preserve ARM and agree across CPUs. Direct-normalized substitution was rejected because it changes existing round-trip values.

Component checks preserve all 859 old ARM recordings, 273,656,764 channel samples. Intel matches 858 of those 859 exactly. The one remaining word differs by 3.72529030e-9 FS and is traced to low double bits in platform `cos`, `sin` and `pow`, not new control history. These limits are retained; universal architecture identity is not claimed.

## Actual rebuilt plugin validation

The signed universal 0.2.7 VST3 is frozen before its new renders. The [prior replay](prior-static-v027/README.md) verifies all 428 selected old ARM recordings byte for byte:

| Cohort | Recordings | Exact float words |
|---|---:|---:|
| All-four-knob static contract | 72 | 218,950,848 |
| Settled Color contract | 32 | 148,992,000 |
| v6 fresh complete recordings | 243 | 46,689,048 |
| Warm full spectrum, original warmup=1 | 81 | 40,632,354 |
| Total | 428 | 455,264,250 |

All 162 meaningful static windows and all 96 Color history windows retain their original metrics. These are preservation checks on existing data, not independent new reference tests.

The [new source/artifact-locked suite](unseen-actual-v027/README.md), seed 2026121577, has 72 main conditions (54 audio and 18 silence), 12 reused-input odd-block conditions and nine Output-mapping-only conditions. It renders 456 actual plugin recordings across the old/new CPU variants and reference. Output-mapping cases are excluded from reference claims. Gain controls are paired under the stated linear float conversion formulas without audio fitting; internal reference plain values remain opaque.

All 93 new ARM outputs equal old ARM bitwise. All 93 new Intel outputs equal new ARM bitwise across 27,992,442 channel samples. Old Intel matches ARM in only 34/93, with a maximum difference of 1.24573708e-5 FS. Audits independently recompute all 615 raw comparisons and verify controls, architecture selection, hashes and scope.

Reference matching remains incomplete. Only 7/66 audio conditions meet the 1e-6 complete-render sample criterion; worst error is .207318664 FS. ARM reference errors are unchanged. Intel RMS versus reference improves in 32 cases, regresses in 16 and ties in 18; every maximum error is unchanged. Tiny mean RMS regressions at 48/96 kHz remove coincidental error cancellation from the old CPU arithmetic. This update establishes consistency, not uniform reference-error improvement.

## Rejected first-wake hypothesis

The [first-Color-wake experiment](first-color-wake/README.md) tests only removing the two-line first-activation coefficient snap. It freezes both models, publishes 140 native predictions and verifies 70 actual baseline VST3/native byte matches before rendering 70 new reference recordings. Removal improves none and worsens 49/70 first-frame errors. It is rejected. Strict sign/power-of-two linearity checks also fail at tiny residuals, so no exact isolated-coefficient claim is based on that experiment. The production first-wake behavior stays intact.

The subsequent [first-active-clock discriminator](color-first-active-clock/README.md) changes only the Color phase counter's first raw-activity epoch, retaining the first snap and current-setting targets. It compares six existing frozen recordings with a predeclared requirement of at least 1% improvement in both complete RMS and maximum at each rate. Improvements at 48/96 kHz stay below .06%; both metrics regress at 44.1 kHz. The hypothesis is rejected without a variant grid, new reference audio or product change. Independent review reproduces all metrics and unchanged controls.

## Artifacts, checks and integration scope

Raw source 0.2.7 SHA-256: `ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`.

Desktop adapter SHA-256: `9dfd6ca5538d1c3bfdd1eb94b2cdb39c750ffb99ab66ad951955ffafdc12fcc7`.

Universal VST3 executable SHA-256: `56b19f3d84766a15e8809a541e651f0acbbf3c98674226fd660adcd4adb6ad12`.

Raw MPC ZIP SHA-256: `7d65dd623bbe2d1dfc142f9e6646a77ea59b769043a7c2622e91724e3f75b20f`.

Local versioned artifacts are under `dist/0.2.7/`. Both native/ARM32/ARM64 SDK builds and validators pass, and the SDK host passes 19 checks. ZIP CRC and all 12 plugin payload files match built bytes; the thirteenth file is generated installation text. Both macOS architecture validators pass loading, all presets, mono/stereo, three rates/blocks, state and invalid-state checks. The signature, version, MIT license and full BSD third-party notice are verified.

The exact metadata-207 source passes [ASan/UBSan](candidate/sanitizer/FINDINGS.md) at O1 and O3. Established stress, alias, block-edge, guard, zero-frame, own-wake and 32 frozen public-fixture assertions remain intact and retain the v6 metrics. No sanitizer finding occurs; macOS leak detection remains unavailable. Candidate sources and immutable inputs stay unchanged through validation.

The local skin 0.2.14 combines this core with the other chat's immutable UI13 commit `0469c9d` and user-approved MIT history. The production wrapper changes only version 213 to 214. All 16 skin files and the protected artwork, generator and tests are byte-identical to that source. The −24…+12 dB Output, −60…+6 dBFS meters, fifteen IDs, clip/idle behavior and Output-preserving programs remain intact.

All six core checks pass, including 2,293,095 canonical/wrapper samples with maximum zero, 42 clipping cases, 84 Output cases and 54 AGC cases. Native and sanitized hosts each pass 54 recovery episodes and 11,624,580 exact same-core/same-range audio samples; all 17 host checks and 19 simulator checks pass. Native/ARM builds and SDK validation pass. Four new local archives pass CRC/payload/notice checks; all ten older archives remain unchanged. The five existing OpenMPC tall-filmstrip warnings remain disclosed. Independent review and [integration evidence](../../mpc-skin/integration-v0214/RESULTS.json) retain the original 60-second driver timeout and successful unchanged rerun.

The local SDK skin ZIP SHA-256 is `5411b7e9883eb960bb635020bd495c0480fbb9cee7da43d0ac3eccf23268b8b0`. The other chat's separately frozen 0.2.13 release, publication records and package hashes are preserved. No installation, app restart or catalog publication occurs from this DSP work; reported installed 0.2.11 and the OS-update pause remain unchanged. Hardware rendering and CPU are unconfirmed.

Final audit records describe the frozen dependencies at the end of each experiment, before promoting the canonical source from 0.2.6 to 0.2.7. Replays that pin an older canonical source require its recorded snapshot/commit and locally retained audio; newer product source is not substituted silently.
