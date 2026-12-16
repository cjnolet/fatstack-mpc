# Color verification — iteration 14

**Color has a moving peaking-EQ response, and separately affects clipping
softness.** Fresh reference measurements confirm the broad EQ family already
used by FATSTACK. The remaining mismatch is particularly important at low Color
and depends on startup history. Production remains raw/Desktop 0.2.9 and MPC
0.2.21; no DSP replacement or device operation follows this investigation.

The [plain-language Color guide](../../docs/COLOR-BEHAVIOR.md) explains the result.
The [prior-evidence review](color-evidence-review/REPORT.md) separates measured
behavior, effective fits, manufacturer documentation and unproven internals.

## Fresh experiment and preserved preflight failure

The original [experiment](color-eq-verification/REPORT.md) generated and retained
84 native predictions. Six immediate-start 44.1 kHz LOW records exceed its
conservative 0.2 FS complete-output limit, with peaks approximately 0.353–0.359
FS. It stops before any actual H2 or reference output; its source, inputs,
predictions and failed guard remain unchanged.

The separate [calibrated experiment](color-eq-lowlevel/REPORT.md) globally halves
both LOW input levels at every rate, Color and history. High-drive controls,
workers and all guards remain unchanged. This is explicitly known-native
headroom calibration before reference data, not an amplitude fitted to the
reference or a retroactive pass of the first experiment.

All 84 new native predictions pass headroom/activity checks. Actual H2 matches
their 197,135,072 sample words exactly before reference recording. Then all 84
reference captures pass metadata checks. Each product has 48 metadata manifests
and 12 successful host jobs, with block128, warmup0 and no latency compensation.
All primary scores retain complete original stereo waveforms and every prefix,
conditioning region, transition and tail, without alignment or fitted gain.

The 72 LOW conditions combine 44.1/48/96 kHz, Color0/.125/.25/.5/.75/1, separate
full/half input levels and immediate/silent-first startup. Dual-mono coherent
multisines contain 96 bins across 20 Hz–20 kHz. Two fixed late two-second periods
are analyzed after eight seconds of active conditioning. The 12 HIGH conditions
use coherent 1 kHz low/high-drive epochs at Color0/1. Fatness is zero; Gain is
the measured quarter bin, approximately −12.0413 dB.

## EQ result

These sampled reference peaks are from the predeclared 48 kHz, full-input,
immediate-start display period/channel. They are grid observations, not fitted
original center-frequency constants:

| Color | Sampled peak | Relative boost |
| ---: | ---: | ---: |
| 12.5% | 47.5 Hz | 0.996 dB |
| 25% | 120 Hz | 1.998 dB |
| 50% | 750 Hz | 3.999 dB |
| 75% | 2.70 kHz | 6.000 dB |
| 100% | 6.72 kHz | 8.000 dB |

All 27,648 common full/half-level bin tests pass. Reference maximum transfer
differences are about 9.64e-16 dB and 2.52e-15 degrees, at recorded numerical
precision. This power-of-two level check is conditional evidence, not proof of
arbitrary-input LTI behavior. Sampled half-boost width brackets span roughly
1.70–2.04 octaves. No exact bandwidth, coefficient generator or private state is
identified. Color/C0 ratios are secondary diagnostics; C0 is flat by definition
in them, not necessarily unity through the entire plugin.

![Measured magnitude and phase for all three rates](color-eq-lowlevel/plots/color-relative-immediate-full.svg)

Four SVG figures retain all 96 bins for each predeclared displayed curve across
both histories and levels. All periods/channels and failures remain in the CSVs;
the plots display period1/channel0. Local PNG previews are hash-bound and remain
outside Git. Low residual-bin power is not labeled unique distortion.

## Nonlinear behavior and exactness limits

Existing isolated limiter tests support Color-dependent knee softness under
their guarded linked-channel assumptions. The fresh high-drive 48 kHz tone
shows about 5.07% THD at Color0 and 5.47% at Color100. That interaction alone
does not distinguish direct knee control from changed EQ drive into nonlinear
stages; the separate earlier isolation provides the additional evidence.

All LOW headroom/activity/dual-mono guards pass. However, **400 of 27,648 absolute
stationarity-bin tests fail**, comprising 192 H2 and 208 reference checks around
20–30 Hz at 96 kHz. Reference maxima are 0.02455 dB and 0.16283 degrees. No
threshold is relaxed and no frequency is removed. Every failed observation is
retained.

The explicitly [post-hoc response summary](color-response-summary/REPORT.md)
compares the already frozen Color/C0 tables without changing any acceptance
rule. Reference relative-Color period variation still reaches 0.01216 dB and
0.11499 degrees, so it does not all cancel through C0. H2/reference relative
Color25 error reaches 0.258 dB and 1.516 degrees for immediate startup at 96
kHz; its maximum magnitude error falls to 0.0102 dB in the silent-first history.
The corresponding high-Color magnitude discrepancy is much smaller. This
localizes a useful next target to the low-Color numerical/state mechanism,
without proving a private cause or selecting a correction table.

Of all 84 complete recordings, 49 pass the 1e-6 FS peak-error threshold and none
is sample-identical. Worst complete peak error is 0.0016032159 FS. These counts
describe this probe set and do not measure a sonic-similarity percentage or an
improvement over a different dataset. No model law, coefficient/state algorithm,
normalization, endpoint lookup or waveform correction is selected here.

## Reproduction and storage

Original experiment freeze: `6d6498fb…`; calibrated freeze: `5817b7d5…`.
The calibrated source/inputs/workers and predictions are pinned before actual
reference output; actual H2/native parity precedes reference recording; separate
root receipts bind all 168 actual WAVs before analysis and bind the tables before
plotting. The original owned FFT controls pass. The response-localization script
is transparently post-hoc and its original inline inspection is disclosed.

The 32 reserved off-grid benchmark settings and C.067 dense recordings remain
unused for tuning. All 57 production runtime files remain unchanged. Large
JSON/JSONL/CSV evidence uses deterministic lossless archives and original-path
aliases; the [storage guide](closeout/README.md) explains exact restoration.
