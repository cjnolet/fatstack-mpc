# Release notes

## 1.0.1 — Unreleased

- Correct Color's fast power mapping, Q-derived peaking coefficients, Float interpolation and conditional bypass/sleep recovery. All 102 measured weak Color timelines now match completely; large steady and automated discrepancies are substantially reduced. See [Color validation](measurements/color-correction-2026-12-18/README.md).
- Match the reference callback/filter forcing, Float Gain/compressor/limiter arithmetic and limiter wake behavior. All 42 complete Gain comparisons match exactly, including actual Mac VST3 renders; 113/141 broader recordings are exact. See [binary-informed validation](measurements/binary-refinement-2026-12-18/README.md).
- Preserve the published 1.0.0 interface, 65-frame filmstrips, stable parameter IDs, 1× defaults and corrected Gain mapping.
- Whole-plugin sample identity remains unproven; the broader corpus retains documented Color/makeup control and numerical differences. The 1.0.0 hardware verification applies to that released artifact. This update is not installed or published as a release.

## 1.0.0

- Start new MPC instances and all seven factory presets at 1× oversampling. Optional 2×, 4× and 8× modes remain available; saved projects restore their explicit selection.
- Reduce native skin filmstrips from 127 to 65 frames. The largest texture is now 244×15860 pixels, below OpenMPC's 16384-pixel guideline; page geometry and touch targets stay unchanged.
- Retain the Gain–Fatness–Color layout and corrected normalized −36…+36 dB Gain mapping. Saved plain-value Gain states preserve their levels within Float precision; external normalized automation from the old range needs review.
- Add the `punch` catalog tag and retain FreqHeads as author/manufacturer, the MIT license, plugin identity and parameter IDs.

This release uses the validated main DSP. Separate experimental Wide/Color research is not promoted by this release. Reference discrepancies remain; no sample-identity or inaudibility claim is made. The user verified this exact build on MPC XL (Gen2), OS 3.11.0.12, on December 18, 2026: UI fit, 1× defaults, audio/controls, presets, both popups, Q-Links and save/reload passed. Gen1 is unverified. See the [1.0.0 release](https://github.com/cjnolet/fatstack-mpc/releases/tag/fatstack-mpc-v1.0.0).

Historical build and validation information moved from the [README](README.md). Status statements describe the builds at the time these notes were recorded.

## MPC skin build 0.2.19

The 0.2.18 skin and popup behavior were confirmed by the user on an MPC XL running OS 3.11.0.12. Version 0.2.19 changes the display name to Fatstack and the tab caption to match; this exact version is locally validated and has not been installed. CPU and Gen1 hardware remain unmeasured. OpenMPC packaging uses MIT licensing and a prerelease. See [release evidence](docs/openmpc/README.md).

The new version has been cross-compiled and tested in local hosts; installation and real-device audio checks are separate from those tests.

The other chat's layout and preset-Output changes are merged. Source reconciliation does not authorize another device installation.

## Raw DSP 0.2.6

Version 0.2.6 reconstructs both measured high-pass stages with float state, explicit FMA arithmetic and independent startup clocks at 44.1/48/96 kHz. It retains separate activity timers, measured control/gain math, linked peak compression, Color EQ and soft limiting. **Validation remains approximate; the reports document the measured limits and regressions.** The [latest validation](measurements/refinement-v6-2026-12-15/README.md) reports 72.7% lower mean raw RMS on 168 fresh main audio recordings and 94.8% lower error on 81 existing full-spectrum warm recordings, alongside remaining failures and per-case/per-rate regressions. All comparisons retain complete raw output without alignment or gain fitting.

The four parameter IDs, order, ranges, plugin UID, and seven preset names remain compatible. Color 0 is now the neutral EQ setting; the Init preset and default Color have changed from 50 to 0. Saved projects retain their explicit parameter values and will use the revised DSP.

Local versioned raw builds are saved under `dist/0.2.6/`; earlier frozen checkpoints are retained. Generated audio and binaries remain local; source, probe definitions, metrics, and reports can be versioned.
