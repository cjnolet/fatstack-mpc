# FATSTACK 0.2.2 Gain refinement

0.2.1 is preserved at commit `b33e6d4`. 0.2.2 adds one DSP refinement: a separate single-precision Input Gain dB state using the recovered FMA/rounding-snap smoother and public fastapprox dB conversion. Gain stays after all filters and before the linked envelope follower. The UID, parameter IDs/order/ranges, presets and root MPC/macOS shared source remain compatible.

The independently isolated Gain-step study reduces the quiet held-out-direction maximum error from 1.439e-5 to 9.934e-10 FS; RMS falls from 4.674e-7 to 6.876e-11. This is a result for those isolated probes, not an exact whole-plugin claim. Input placement before filters, combining Gain/Fatness targets, and applying Gain outside the envelope follower all fail independent tests. See [Gain evidence](gain/README.md).

The actual compiled VST3 Gain automation case improves maximum error from 0.0127914 to 0.0126255 FS and median relative waveform error from -54.78 to -55.76 dB. The previous static grid fixes Input Gain at 0 dB; all 490 complete output WAVs are byte-identical between 0.2.1 and 0.2.2. Thus its441 non-silence maximum/reference error stays 0.0632517 FS, with 0/441 passing1e-6. [Regression proof](validation/v022-static-regression.json), [reference metrics and artifact hashes](CHECKPOINT-v022.json).

The reused independent suite has 0/108 audio passes and maximum 0.2561396 FS (previously 0.2561444). That tiny change does not resolve the combined-control error. These recordings were frozen before 0.2.1 evaluation; their outliers informed new hypotheses for 0.2.2, so this is validation reuse. They were not used to fit Gain arithmetic. New Color-only tests were generated separately for hypothesis discrimination.

[Color scheduling/realization probes](color-schedule/README.md) reject per-host-call 32-sample phase resets and find no consistent improvement from alternate dynamic filter forms. Production retains global32 scheduling, DFI, and HP/HP/Color order. Earlier compiled filter-order trials also failed. Exact HP/Color coefficients/state arithmetic and remaining compressor/control interactions remain unresolved. **FATSTACK still does not match the reference sample accurately.**

Actual-source ASan/UBSan passes 3,726,800 stress checks plus 304,920 identical-input in-place checks, with zero aliasing difference. Extreme/nonfinite samples, controls/rates, and Gain settling remain covered. [Final source report](validation/native-sanitizer-v022.json).

Universal arm64/x86_64 VST3 builds and both architecture validator runs pass (presets, mono/stereo, rates/blocks, state restore, invalid state, unload), and its ad-hoc signature verifies. Native/ARM32/ARM64 MPC builds and package validator pass; representative 128-frame SDKhost simulator passes 19 checks with no warning/failure. [MPC evidence](validation/mpc-v022/results.json). No 0.2.2 installation or hardware restart occurred. Real ARM runtime audio equivalence is not established by cross-compilation/native simulation.

Source hashes and frozen local builds are retained under `dist/0.2.2/`;0.2.0 and 0.2.1 artifacts are preserved. This root comparison DSP is separate from the `mpc-skin` branch/variant's frozen-core oversampling/AGC/Mix wrapper. Its device installation/touch behavior is managed in the skin chat; do not infer validation of that wrapper from these raw reference comparisons.
