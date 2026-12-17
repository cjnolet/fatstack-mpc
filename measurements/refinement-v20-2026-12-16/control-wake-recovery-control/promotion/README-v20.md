# V20: long-idle control correction — unreleased

The measured long-idle Gain and Fatness startup error is substantially reduced. Fatstack still has Color and shorter-silence automation discrepancies and is not sample-identical to Sausage Fattener.

On a stage's wake after its existing one-second quiet retention period, Gain initializes from its current target, and the compressor initializes makeup and threshold from theirs. Normal active smoothing stays in place. Initial quiet time is now counted. No audio delay, fitted alignment, normalization, per-setting correction or history lookup is introduced. The exact raw source is `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`.

The original complete 44.1 kHz long-idle recordings give these errors against the reference. Every stereo sample, prefix, setter/event position and tail is retained.

| Moving controls | Previous peak FS | New peak FS | Previous RMS FS | New RMS FS |
| --- | ---: | ---: | ---: | ---: |
| Gain, Fatness, Color | 0.9679335020 | 0.00856757164 | 0.01812930064 | 0.0003379100165 |
| Gain only | 0.3442801964 | 0.00007623434067 | 0.005685578721 | 0.000009496838776 |
| Fatness only | 0.3456543088 | 0.00006681680679 | 0.004269482745 | 0.000001089765903 |
| Color only | 0.01021569967 | unchanged | 0.0004800739742 | unchanged |

The combined case's RMS error falls about 98.14%. The new result still fails the original absolute match criterion. This is a bounded improvement, not an identity claim.

## Reference and implementation checks

All 930 existing recordings pass the prospectively fixed nonregression gates: no individual peak/RMS regression, no lost old numeric/exact pass, and no suite/cohort regression. Exactly 929 complete outputs stay word-identical to the previous implementation; the combined long-idle case improves. All 32 prospectively predicted fresh-prefix cases pass their gates. Both sets were independently recomputed in full, including channels and fixed windows, without metric discrepancies. The separately frozen eight-arm factorial union passes all 16 A/B checks, including isolated Gain and Fatness; Color-only and all-neutral remain word-identical to the previous implementation.

The built universal Mac VST3 matches the frozen native candidate across the complete 930-record, 32-prefix and 16-factorial panels: 978 actual render records and 1,353,463,992 Float32 words. Panels contain overlapping controls; this is implementation parity, not reference identity or exhaustive settings coverage. Mac audio execution used arm64; both arm64 and x86_64 were compiled.

Additional retained checks pass: all 152 extra full-record nonregression obligations, 42 exact Gain held windows, 39 exact live intervals, both exact quiet-active Gain recordings, and inherited HP/own-wake/edge/empty-call sanitizer tests. A portable public-audio regression covers nine rate/block combinations and 4,626 exact sample words. It passes the new implementation; the old implementation passes the earlier checks, then fails specifically at the new long-idle assertion. Its property and stimulus were frozen before execution.

The synchronized MPC core passes native/ARM32/ARM64 builds, the zero-error/zero-warning validator, parity (2,293,095 samples, maximum error zero), features, Auto Gain, clipping, skin, preset, meter, popup and saved-state checks. Same-core native and sanitizer meter hosts retain 54 recovery episodes and 11,624,580 exact audio samples each. All 17 parameter IDs/order, wrapper, approved Gain–Fatness–Color layout, defaults, assets, Gain/Output routing and preset semantics are unchanged. The generic SDK simulator's four known volatile-meter state assertions remain and reproduce on the complete unchanged UI21/H0 control; the established meter-aware host passes.

## Latency

Every actual render reports zero raw-plugin latency with compensation disabled. All 54 causal pulse/control onset checks remain at the known input frame. The existing MPC wrapper's declared 32-frame internal delay is retained; its parity checks account only for that known delay. Error-peak position, EQ phase and filter ringing are not treated as transport latency. Physical MPC I/O and this candidate on hardware were not measured.

## Remaining discrepancies and new controls

Shorter initial silences still expose large controlled-transient errors. A separately frozen neutral control retained all original input coordinates and eleven setter cuts, appended after the original two cases. All 48 actual outputs match the native predictions, all 32 original reference cache controls are word-exact, and all A/B controls pass. With Fatness/Color/Gain neutral, both channels match the reference word for word through the first 100 ms at all eight prefixes. Complete neutral recordings remain nonexact: maximum full-record error is 5.960464477539063e-8 FS, with RMS about 1.05e-10 to 1.57e-10 FS. Their construction-defined neutral suffixes agree across prefixes. Thus a universal neutral-audio startup error does not explain the much larger moving-control failures; no unique private Gain/HP clock is inferred.

Fixed low-Color errors remain, especially the immediate 96 kHz cases. Owned static traces have identical controls, coefficients and measured audio taps across all ten matched histories, with source-proved zero LEFT preprobe state. This constrains a basis-only explanation of the tiny settled LEFT contrast; it does not expose reference coefficients or exclude RIGHT/linked state.

A new source-pinned host delivered an extra same-value Color 25% notification at the existing Gain-noop boundary. All native/cache/metadata/repeat controls passed, and the old tiny LEFT history contrast reproduced exactly. All twelve reference original/no-op pairs are identical across 15,370,104 complete Float32 words, including every pre/post/probe/tail window. This rejects only the proposed response to that exact redundant Color notification. It does not settle Color's startup, arithmetic or state realization.

## Source and evidence

This development checkpoint changes exactly three runtime files: canonical raw DSP, mechanically generated `FatstackCore.h`, and `CORE-SYNC.json`. The fourth source change is the focused regression in `mpc-skin/tests/core_parity.cpp`. Raw/desktop version 209 / 0.2.9 and UI/package 0.2.21 remain unchanged for this **unreleased source checkpoint**. The installed MPC package remains the previously verified UI21 build. No install, restart, release or catalog update accompanies this commit.

- [Independent 930-record audit](control-wake-recovery-data-review/known-results/REVIEW.md)
- [Independent 32-prefix audit](control-wake-recovery-data-review/fresh-results/REVIEW.md)
- [Isolated-control factorial guard](control-wake-factorial-guard/REPORT.md)
- [Portable positive/old-negative regression](control-wake-regression/REPORT.md)
- [MPC software integration](control-wake-recovery-mpc/REPORT.md)
- [Color notification result](color-notification-control/analysis/results/REVIEW.md)
- [Neutral-control result](short-prefix-neutral-probe/analysis/REPORT.md)
- [Complete primary trial metrics](control-wake-recovery/RAW-RESULTS.json.gz)
- [Archive map](ARCHIVE-MANIFEST.json) and [local artifact hashes](RETAINED-LOCAL.json)

All failed experiments, source-review corrections, environment/build failures, known simulator failures and negative controls are preserved. Earlier V17–V19 evidence is unchanged. Raw audio, arrays, trace CSVs, build objects and plugin binaries remain local and are fully hash-inventoried; source/metadata is archived with exact logical hashes. Compression preserves the original bytes. No reserved response data was used for this correction; an earlier filename-only metadata-query overreach remains disclosed in the prior-realization review.
