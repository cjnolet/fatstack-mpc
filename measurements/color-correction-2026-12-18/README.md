# FATSTACK Color correction: final production-port qualification

The new production candidate fixes the identified Color target, coefficient-update and lifecycle discrepancies. Across all 102 weak Color timelines, the complete active regions now match Sausage Fattener sample for sample on both channels: **32,953,344 exact Float values**, including the prime, parameter transition and settled regions. This is a concrete improvement beyond the earlier 100-worker checkpoint, which correctly recorded that the issue was unresolved at that time.

The broader tests also improve substantially. Full equivalence at every setting remains unestablished, and this report does not certify a formal identity release.

## What changed

The correction replaces approximate Color target calculations and coefficient handling with shared analytical calculations and the measured Float update behavior. It corrects callback-level parameter snapshots, coefficient control timing, and state handling when processing resumes after bypass or sleep. The unsupported identity shortcut is removed; finite-overflow recovery remains. These are general runtime equations and state rules, with no measured coefficient lookup or per-record correction.

The existing **72 dB Gain span, −36 to +36 dB**, and its saved-state compatibility are preserved. Color updates are evaluated at their original sample positions. No fitted transport delay, waveform alignment, primary gain normalization, DC correction, or discarded startup/tail is used to improve the comparisons.

## Measured improvement

The exact final production-port source rendered **243 complete native stereo timelines**: 102 weak/directional Color cases and all 141 available broader regression cases. Comparisons use matching physical requests and a separately rendered frozen-main baseline. These are source-native comparisons, not claims about an installed VST3 or MPC package.

|Complete 96 kHz case|RMS error: main → corrected|Peak error: main → corrected|
|---|---:|---:|
|Fatness100 / Color25 / Gain0|0.01026799 → 0.000000633469|0.07713325 → 0.0000219345|
|Combined parameter automation|0.02000057 → 0.00000314638|0.19447032 → 0.0000400543|

These reduce RMS error by approximately **16,200 times** and **6,360 times**, respectively. The complete waveforms, rather than selected settled windows, determine these numbers.

All 102 weak timelines reproduce the contiguous active interval `[672017, 833553)` exactly at 96 kHz. First-100-ms checks are exact too and are already included in the transition count. Complete startup and tails are retained: the maximum full-timeline difference is **2.8218e−12 FS**, outside the exact active region. No entire weak timeline is claimed word-identical.

Across the broader 44.1/48/96 kHz fixtures, full-timeline peak-error passes at a declared **1e−6 FS** threshold rise from **49/141 to 70/141**, with no previously passing case lost. RMS improves in 94 cases; peak improves in 76. All 141 final broad output hashes also match the preceding qualified candidate's outputs exactly.

## Material remaining differences

The largest retained full discrepancy is case `v7/v7ref84/0947`: 96 kHz, Fatness79.3%, Color73%, Gain about +6.29 dB. Peak error is **0.00241917372 FS** and full RMS is **0.000165407313 FS**. A dense automation case, `factorial16/A/gain_held_0dB`, retains **0.000665962696 FS** peak error. Neither is counted as a pass.

Root's runtime handoff reports **7,090 matching Color control/coefficient snapshots** for the worst case while the left-channel signal entering Color already differs. This directs the next investigation upstream. It is a count-level handoff finding; private runtime fields are neither copied nor required to read this report, and the observation does not classify every remaining failure.

Strict numerical nonregression is also incomplete. One 44.1 kHz case, `v7/v7ref84/0878`, increases peak error from 4.11868e−5 to 5.46575e−5 FS while its RMS improves. Twenty-eight RMS increases remain; the largest absolute increase is only 2.34423e−13 FS. They remain recorded as increases rather than being relabeled exact matches.

The former low-Color case `0869` is Fatness13.7% / Color8.9% / Gain about +3.73 dB at 44.1 kHz. Its corrected after-one-second peak is 1.19209e−7 FS; a 6.13928e−5 FS startup peak remains. This corrects an earlier prose misidentification of that case; waveform joins and numeric scores were unchanged.

Eighteen additional short-wake manifest cases have unavailable input/reference audio. They are excluded, with no fabricated passes or claim of 159 completed comparisons. The scored recordings are existing training/regression material, not prospective holdouts. Exhaustive settings, wrapper oversampling, real-host behavior and listening indistinguishability require their own admission checks.

## Build and integration checks

Root reports successful native, ARM32 and ARM64 SDK builds with zero errors and validator warnings; all six core-check groups pass, including 2,293,095 canonical parity samples with maximum error zero. The Color regression performs 1,167 checks per native and ASan/UBSan build; both headers compile independently and all six deliberately faulty mutants are rejected.

The signed Apple Silicon macOS VST3 passes scan/load, all presets, mono/stereo, 44.1/48/96 kHz, 32/128/512-frame blocks, valid/invalid state and unload checks. The desktop Gain state test passes 593,388 checks. Five native host programs pass again with ASan/UBSan, including 54 idle recoveries per build. The SDK simulator reports 18 passes, zero warnings and zero failures, at 0.36% average native CPU.

The actual signed VST3 also completes 54 reference comparisons, independently of the 243 source-native timelines. All twelve Color focus outputs have the same complete hashes as the qualified native model, and all three weak Color focus cases match the reference through prime, transition and late intervals. The 42 Gain cases preserve 41/42 full-record and 42/42 held passes at 1e−6 FS; the known 44.1 kHz maximum-Gain wake error remains 6.18696e−5 FS. All 265,827 public latency queries report zero. No audio is aligned or shifted. The MPC wrapper retains its separately reported 32-frame latency, checked by canonical parity; that wrapper delay is not fitted into the Color model.

No new MPC installation, restart or formal release is claimed here.

`METRICS.json` contains the compact independently recomputed summary and per-case full metrics/hashes for these 243 comparisons. `VALIDATION.json` separates direct result-file checks, Root's handoff evidence and actual built-artifact checks. `EVIDENCE-SHA256.json` identifies only the three public qualification documents used here. Vendor listings, binary payloads, measured coefficient arrays and private inspection folders/pins are excluded.

The [actual Color artifact report](ACTUAL-VST3-COLOR.md) and [Gain regression](ACTUAL-VST3-GAIN.md) retain separate artifact-level results. Their JSON reports contain full window/channel metrics and output hashes, with no audio payload.

## Reconciliation with the published release

The Color audio qualification above describes commit `586fab4f`. Main subsequently reconciles the other session’s published 1.0.0 release and its 65-frame filmstrips. The combined source is marked **1.0.1, unreleased**. Its canonical and wrapper processing sources are byte-identical to the qualified Color source after substituting only their version field; all four math headers are unchanged. The published 1.0.0 tag, packages and Gen2 record stay version-specific. The combined build and state checks are recorded in RECONCILIATION.json; no new hardware verification or publication is inferred.

The reconciled 1.0.1 native/ARM builds, all six core groups, Color regressions, desktop state checks and native UI/state/meter hosts pass. Its 54 actual Mac VST3 timelines are sample-identical to the qualified Color build, and all 265,827 public latency queries remain zero. Skin assets match the published 1.0.0 release byte for byte.
