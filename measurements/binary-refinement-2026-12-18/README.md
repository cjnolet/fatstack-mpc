# Binary-informed Float and lifecycle refinement

Historical checkpoint: the [100-agent follow-up](../binary100-refinement-2026-12-18/README.md) supersedes the remaining-discrepancy counts below.

Fatstack now matches Sausage Fattener sample for sample on all 102 complete weak Color timelines and all 42 complete Gain timelines. The actual built Mac VST3 independently reproduces all 42 Gain references exactly. The former worst broad case, `v7/v7ref84/0947`, is now completely exact.

This is a measured improvement in the unreleased 1.0.1 candidate. Whole-plugin equivalence and a formal identity release remain unestablished.

## Complete timeline results

|Panel|Complete stereo timelines exact|Maximum peak difference (FS)|
|---|---:|---:|
|Weak/directional Color, source-native|102 / 102|0|
|Gain, source-native and actual Mac VST3|42 / 42|0|
|Broader regression corpus, source-native|113 / 141|0.0003910660744|
|Fresh prospective tests, actual Mac VST3|15 / 18|4.292814992e-10|

The 285 source-native replays retain 328,046,308 Float values, including startup, transitions, silence, wake and tails. Of these complete timelines, 257 are exact. The 102 weak Color timelines contain 189,628,812 exact Float values. The 42 Gain timelines contain 56,624,372 exact Float values, including the formerly failing maximum-Gain wake condition.

At the declared 1e-6 FS full-timeline peak threshold, broad passes rise from 70/141 to 121/141. Peak error improves in 140 broad cases and increases in none. Six full-record RMS errors increase; the largest increase is 7.6885e-7 FS. These increases remain failures/limitations in `NATIVE-METRICS.json`, rather than being hidden by aggregate results.

## Changes supported by the inspection and tests

- Add the reference's alternating 1e-18 Float input floor once per original nonempty host callback, before internal chunking. Both channels share its phase; empty callbacks leave it unchanged.
- Add independent 32-active-frame current-input forcing to both high-pass filters. Their input histories remain clean of each filter's local bias. Sleep pauses the clocks; resets clear histories/countdowns while preserving the forcing signs.
- Replace the calibrated Double dynamics chain and interpolated limiter table with separate Float input Gain, linked compression, Fatness makeup, limiter input/output Gain and direct Float soft clipping. Preserve the actual threshold scale, detector timing, explicit FMA order and multiplication boundaries.
- Correct the Float percent conversion for makeup and the limiter knee's independent short/long wake handling. Keep the existing Gain range, IDs, parameter order, saved-state mappings, UI and factory-program behavior.
- Contain finite Float gain overflow before it can poison the detector, and recover nonfinite state. Ordinary admitted samples retain their exact arithmetic. This recovery is a defensive extension outside the measured reference domain.

The independently written compressor/reduction and limiter equations also matched two million randomized scalar calls each against the inspected reference functions. These checks support the arithmetic attribution; the complete audio replays determine the practical equivalence results. Vendor disassembly, addresses, binaries, coefficient payloads and reference recordings are not included here.

## Actual Mac VST3, Gain and latency

The built Apple Silicon VST3 matches all 18 final native prospective outputs exactly across 13,769,748 Float values. Fifteen complete outputs also match Sausage Fattener exactly; only 192 Float values differ in the other three, with the peak shown above. The independent inputs span 19 Hz through 0.49 Fs, unequal stereo multitone/noise/transients, long silence, seven control-event groups, 44.1/48/96 kHz and 31/127/512-frame blocks. Inputs and plans were frozen before reference capture; both reference repeats are exact.

The actual Gain check covers all 42 complete recordings at 44.1/48/96 kHz, two input levels, normalized anchors spanning the current -36 to +36 dB mapping and two off-grid positions. Full, prefix, wake, live, held and tail errors are zero. These tests establish the stated conditions, not all possible Gain combinations or the reference's displayed dB labels.

Across the prospective study and actual Gain check, 512,136 public latency queries report zero with no changes. Audio stays at its original indices: no alignment, fitted delay, normalization, DC correction, sample removal or discarded startup/tails. The MPC wrapper's separately reported 32-frame latency remains unchanged and is checked independently by canonical parity; it is not included in a fitted sonic model.

## Remaining discrepancies and scope

Twenty broad cases still exceed 1e-6 FS peak. The largest is `factorial16/A/gain_held_0dB`: 0.0003910660744 FS peak and 4.279666789e-6 FS RMS. Later automation in that case first diverges in the Color frequency controller, then in its coefficients; a later interval also differs in makeup control state. A settled-target expression that helped individual cases regressed other recordings and was rejected. Other retained steady/startup cases and all numerical errors are listed in `NATIVE-METRICS.json`.

The existing 141/102/42 panels are reused regression material; only the independent 18-case suite was newly acquired prospectively for this refinement. Missing archived fixtures are not fabricated passes. This does not establish exhaustive parameter equivalence, listening-test indistinguishability, wrapper oversampling equivalence, or new MPC hardware validation.

## Build and regression evidence

Native, ARM32 and ARM64 builds pass with zero SDK validator errors/warnings. The meter-aware simulator passes 18 checks with no warnings/failures; native average CPU is 0.41% and the worst block is 0.66%, not a hardware CPU measurement. The Mac VST3 passes scan/load, all presets, mono/stereo, 44.1/48/96 kHz, 32/128/512-frame blocks, state handling and unload. Its build retains JUCE warnings for exact Float comparisons and signedness conversions; zero compiler warnings are not claimed.

All six core-check groups pass, including canonical/MPC parity at the known 32-frame wrapper delay. Native and ASan/UBSan each pass 6,386 forcing, 9,570 overflow and 1,699,894 limiter lifecycle checks. Three deliberately broken variants fail the corresponding tests. Existing Color regressions and their six negative controls pass; the desktop Gain state regression passes 593,388 checks. These owned tests require no vendor plugin:

```sh
python3 plugins/Fatstack/tests/run_dsp_regressions.py \
  --sdk-framework /path/to/mpc-plugin-builder-sdk/framework \
  --sanitizers --negative-controls
```

`VALIDATION.json` pins owned source and built artifacts. `NATIVE-METRICS.json`, `PROSPECTIVE.json`, `MAC-VST3.json` and `GAIN-VST3.json` retain the scores, exactness counts, manifests' checks and limitations. No new plugin installation, MPC restart or formal release was performed.
