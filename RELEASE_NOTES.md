# Release notes

## Unreleased

- Correct Gain’s normalized mapping to the measured reference response using a −36 to +36 dB processing range. Saved plain-value Gain states retain their level within Float precision; existing external normalized automation plays differently outside the center.
- Reconcile the approved Gain–Fatness–Color knob order.
- Correct Color's fast power mapping, Q-derived peaking coefficients, Float interpolation and conditional bypass/sleep recovery. All 102 measured weak Color cases now match throughout their active regions; large steady and automated discrepancies are substantially reduced. See [Color validation](measurements/color-correction-2026-12-18/README.md).
- Whole-plugin sample identity remains unproven. The broader corpus retains documented numerical errors, including an upstream input difference in its largest remaining case. This is an unreleased source correction.

New MPC instances and factory presets start at 1× oversampling. The 2×, 4× and 8× modes remain available, and saved projects retain their explicit oversampling choice.

Historical build and validation information moved from the [README](README.md). Status statements describe the builds at the time these notes were recorded.

## MPC skin build 0.2.19

The 0.2.18 skin and popup behavior were confirmed by the user on an MPC XL running OS 3.11.0.12. Version 0.2.19 changes the display name to Fatstack and the tab caption to match; this exact version is locally validated and has not been installed. CPU and Gen1 hardware remain unmeasured. OpenMPC packaging uses MIT licensing and a prerelease. See [release evidence](docs/openmpc/README.md).

The new version has been cross-compiled and tested in local hosts; installation and real-device audio checks are separate from those tests.

The other chat's layout and preset-Output changes are merged. Source reconciliation does not authorize another device installation.

## Raw DSP 0.2.6

Version 0.2.6 reconstructs both measured high-pass stages with float state, explicit FMA arithmetic and independent startup clocks at 44.1/48/96 kHz. It retains separate activity timers, measured control/gain math, linked peak compression, Color EQ and soft limiting. **Validation remains approximate; the reports document the measured limits and regressions.** The [latest validation](measurements/refinement-v6-2026-12-15/README.md) reports 72.7% lower mean raw RMS on 168 fresh main audio recordings and 94.8% lower error on 81 existing full-spectrum warm recordings, alongside remaining failures and per-case/per-rate regressions. All comparisons retain complete raw output without alignment or gain fitting.

The four parameter IDs, order, ranges, plugin UID, and seven preset names remain compatible. Color 0 is now the neutral EQ setting; the Init preset and default Color have changed from 50 to 0. Saved projects retain their explicit parameter values and will use the revised DSP.

Local versioned raw builds are saved under `dist/0.2.6/`; earlier frozen checkpoints are retained. Generated audio and binaries remain local; source, probe definitions, metrics, and reports can be versioned.
