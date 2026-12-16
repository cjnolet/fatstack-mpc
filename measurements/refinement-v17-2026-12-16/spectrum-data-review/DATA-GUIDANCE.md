# Retained V14 spectrum data for new descriptive charts

This note reviews completed retained data only. It creates no plot, input,
render, fit, normalization, alignment or rewritten scientific table. The new
charts are post-hoc views of V14, not new validation. V17 interpretation files
and active V18 are untouched. Exact source/data digests are in `SOURCE-PINS.json`.

## Measured coverage

Use `refinement-v14-2026-12-16/color-eq-lowlevel`, the separately frozen
headroom-calibrated successor. Do not substitute the earlier
`color-eq-verification` experiment: its six native headroom failures remain
failures and it has no actual/reference captures.

The LOW set has 72 conditions per product: rates 44100/48000/96000; Color
0/.125/.25/.5/.75/1; full/half input; immediate/silent-first startup. Every
condition retains two late two-second periods and both channels, at 96 fixed
coherent frequency bins from 20 Hz through 20 kHz. Fatness is 0 and Gain is the
measured quarter bin, normalized .3327597677707672, word 1051352957 (about
-12.0413 dB). Own Output is nominal 0 dB. Full/half describe fixed input levels,
not full scale: the declared full per-tone amplitude is 2^-12 FS, half 2^-13 FS.
No post-output amplitude normalization was used.

The measured windows are active seconds 8..10 (period 0) and 10..12 (period 1),
after eight active seconds of conditioning. Silent-first additionally prepends
the declared literal-zero history; do not pool it with immediate. Channels are
dual-mono and all complete output word-identity guards pass. Channel 0 can be the
displayed channel if explicitly labeled; all channels stay in exports.

## Exact tables and labels

`analysis/absolute-response.csv` has 55,296 rows: 576 complete 96-bin product
curves. It is actual complex Y/X computed against the quantized input in the
same whole period, without fitted gain. Use this for the primary spectrum plots.
Its fields are:

```
key, role, rate, history, color, level, kind, window, period, channel,
frequency_hz, real, imag, magnitude_db, phase_degrees, defined
```

Valid labels are “Measured full-chain magnitude Y/X (dB)” and “Measured wrapped
full-chain phase Y/X (degrees).” “Absolute” means relative to actual input and
includes the plugin's gain/filter/nonlinear interaction under the tested signal;
it does not mean an isolated Color node or a fitted LTI transfer function.

`analysis/transfer.csv` has the same 55,296 response rows and the same condition
fields except key/kind/window. It stores each product's matched Color/C0 ratio,
not absolute response. Label it “Measured Color / matched Color 0 response.”
Its C0 is flat by definition; a C0 match in that view says nothing about the
whole plugin's C0 match. The existing four SVGs use this table, omit C0, and show
only period 1/channel 0. New absolute views must read `absolute-response.csv`.

For each matched rate/history/level/Color/period/channel/frequency, join the two
products and retain both complex responses plus:

- `signed_magnitude_error_db = FATSTACK.magnitude_db - reference.magnitude_db`.
- `circular_phase_error_degrees = arg(H_FATSTACK / H_reference)` in degrees.
- Both original `defined` flags and each product's stationarity flags below.

This direct error calculation is a descriptive comparison, not output gain
matching or delay fitting. Do not subtract a phase slope or force phase curves
to overlap. Wrapped absolute phase can jump at +/-180 degrees; the circular
error prevents a spurious +/-360-degree mismatch. No unwrapped-phase column
exists in the retained data.

Suggested exported error-table key is
`rate,history,level,color,period,channel,frequency_hz`. Export all 27,648 matched
points, both product complex/magnitude/phase values, signed magnitude error,
circular phase error, defined flags, and product-specific/combined stationarity
marks. Plotting channel 0 does not remove channel 1 from the export.

## Keep stationarity failures visible

All 55,296 absolute observations and all 55,296 relative observations are
defined. There are no undefined transfer bins to drop or replace. This differs
from the stationarity result: 400 of 27,648 absolute period-comparison rows fail
the declared 0.01 dB / 0.1 degree limits (192 FATSTACK, 208 reference).

All failures are at 96 kHz, across both histories, both levels and all six Colors.
The exact frequency union is 20, 20.5, 21.5, 23.5, 25.5, 27.5, 29.5 and 34.5 Hz.
Do not mark only an approximate 20..30 Hz range. Join `stationarity.csv` by
`role,rate,history,level,color,channel,frequency_hz`; its period 1 row describes
the period 1/period 0 pair and should mark both displayed period observations.

An orange cross should mean “absolute response changes between late periods
beyond the declared stationarity limit,” not “undefined” or “invalid sample.”
The any-product failure union has 208 bin/setting/channel combinations, 104 for
displayed channel 0. Both periods may have a cross at the same marked bin. Keep
values and errors in all maxima and exports. Relative Color/C0 curves may partly
cancel drift but do not erase a failure; if marked, propagate the union of the
Color and matched C0 component flags and label that interpretation explicitly.

All 27,648 full/half transfer comparisons pass their declared 0.05 dB / 0.5
degree limits. All 1,848 observation guards pass. These facts do not establish
arbitrary-input linearity or a uniquely settled private state.

## Raw closeness evidence stays alongside spectra

`RAW-RESULTS.json['rows']` contains 84 complete-record comparisons; `['records']`
is the integer count 84. There are 72 LOW rows plus 12 separate HIGH tone-drive
controls. Join LOW rows to settings by `rate,history,color,level` with kind=low.
Each row's `metrics.all` preserves complete original stereo peak/RMS error,
reference RMS, equal-word count, word count, exactness, count above 1e-6 FS,
pass/fail and maximum-error frame/channel. `metrics.windows.settled` is a
different, explicitly late-only comparison; do not substitute it for complete
record errors. Prefix, active and tail scores remain separate.

The complete set has 49 of 84 records below the 1e-6 FS peak threshold and zero
byte-exact records. These are probe-set counts, not a sonic-similarity percentage.
`relative_RMS_db` can be null for an exactly zero error; retain the underlying
RMS/peak/word fields instead of treating every null as invalid data.

The 12 HIGH controls and `high-thd.csv` concern coherent 1 kHz low/high-drive
interaction, not a 96-bin frequency response. Keep them separate if shown.
Unexcited-bin residuals in `low-unexcited.csv` can contain time variation,
quantization and intermodulation; they are not unique distortion measurements.

## Root's new chart coverage

The proposed 12 absolute figures (3 rates x 2 histories x 2 levels), each with all
six Color panels, cover all 72 LOW settings. Each panel can show both products'
magnitude above and signed dB error below, with period 1 bold and period 0 faint.
A common signed-error axis across all settings and explicit extrema will reveal
differences concealed by overlaid magnitude curves. A phase-error view and a
clearly labeled secondary Color/C0 overview complement those full-chain plots.

The existing analysis summary binds all CSV hashes and its calibrated freeze;
the chart source should verify these before reading. The response-summary
`RESULTS.json` is transparently post-hoc and only a grouping of the frozen
Color/C0 table, not a new acceptance rule. Use the CSVs for exact points and
flags. This chart review covers the V14 Color dataset only, not every Fatness,
Gain, sample rate, signal or possible startup history.
