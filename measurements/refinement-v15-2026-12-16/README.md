# Low-Color arithmetic and measured latency

Neither tested Color change is accepted. Raw/Desktop remains **0.2.9**, MPC
remains **0.2.21**, and all 57 protected runtime files match commit
`9d4eb9c531ce8bffb8792ae0085941b860bc9051` byte for byte. No installation,
restart, release or other-chat message occurred.

The user requested continued work on the low-Color/startup discrepancy and
explicitly required measuring latency rather than absorbing a timing error into
the model. Every primary score below retains the complete original stereo
samples, including startup, idle boundaries and tails. No alignment, fitted
shift, padding, trimming, normalization, fitted gain or delay correction is used.

## One production-shaped arithmetic candidate

The candidate changes only the non-unity Color fallback to the existing Float
DFI/FMA kernel, preserving the exact unity-subspace shortcut. This combination
was distinct from earlier Float variants. It was frozen and compiled before
any candidate output, then tested against all 930 known recordings:
**1,310,264,056 raw stereo words**. Old native/actual baseline proofs were reused
explicitly and all baseline/reference raw metrics were freshly recomputed.

It fails eight of nine fixed gates: 203 per-record guards fail, one prior accuracy
pass is lost, and mean complete RMS increases from 0.000299383874358 to
0.000301442011105 FS. In the declared 96 kHz immediate-start targets, Color 25% improves slightly
but Color 12.5% worsens. The
maximum target Color/C0 magnitude error worsens from 0.257982399255 to
0.258544306552 dB. The tiny phase-error improvement cannot justify promotion.
All 930 full candidate WAVs remain local and their hashes, full errors and
regressions are retained. See [the report](broad-checks/REPORT.md).

The first baseline attempt stopped at a provenance-path KeyError before sample
decoding. Its original source/freeze/failure are preserved. A separately pinned
metadata-only resolver corrects the two original copied bridge aliases while
retaining the independent actual bridge hash check. It changes no numerical
metric, input, model, compiled candidate or acceptance gate.

## Exact conditional filter-family test

A separate owned exact-rational/native microkernel tests one fixed two-state
Float transposed-DFII graph with five independent coefficients. Two complete
synthetic families uniquely contain their known truth; signed-zero state,
full-tail replay, inverse-neighbor and FP-environment controls pass. Independent
source and synthetic audits precede the reference-data authorization.

The necessary denominator region becomes empty at cold positive impulse sample
46. This rejects that particular constant-coefficient, unforced conditional
graph; it does not establish a private implementation, literal internal input,
zero initial state or a replacement mechanism. No scoring or endpoint selection
follows the failure. See [the report](exact-color-tdf2/REPORT.md),
[the independent review](color-mechanism-review/FINAL-TDF2-SYNTHETIC-AUDIT.md),
and [the limited one-step witness](feedback-order-witness/RESULTS.json).

## Measured latency

The new study uses 44.1/48/96 kHz, host blocks 64/127/128, Color 0/25/100%,
and warm/cold startup: **54 conditions, 108 probe/control recordings per role**.
All 108 actual FATSTACK VST3 recordings exactly reproduce the accepted native
model before any reference comparison. Current actual VST3s, accepted native
and rejected candidate-native are measured separately.

Both actual VST3s report **0 latency samples**, with compensation disabled.
All four roles have **0-sample signal-significant onset offset in all 54
conditions**, using the frozen 6.25e-9 FS threshold. The candidate adds no measured
causal-onset delay in this scope; an actual candidate VST was not built.

The reference's 27 cold cases change tiny prefix words before the impulse,
with maximum difference 5.03901569675457e-16 FS. These differences remain in the
complete raw scores. They are far below the onset threshold and are not used to
infer anticipatory audio transport. The accepted/candidate native and actual
FATSTACK prefixes are exact to their matched controls.

Impulse peaks can occur hundreds of samples after onset, and the 44.1 kHz cold
reference/FATSTACK peak positions differ by one sample at Color 100%
(330 versus 329 samples, all three blocks).
Peak timing and frequency-dependent phase/group delay are retained as filter
response diagnostics; neither is substituted for transport latency or explained
away by shifting a waveform. All frequency bins and undefined crossings are
preserved in the complete compressed CSV tables. See [the latency report](latency-check/REPORT.md).

The first analysis invocation was interrupted by an external 60-second tool
timeout. Its complete partial inventory remains in place. The corrected run
changes only the output directory and provenance guard, uses the same inputs,
outputs, formulas, thresholds and raw comparisons, and finishes successfully
with a longer execution limit. No plugin rerender or numerical retune occurred.

The MPC wrapper separately declares 32 samples and contains direct/dry delay
paths. That source audit is not a hardware, physical I/O or oversampling-path
latency measurement. No device operation was performed.

## Evidence and limits

The reference is installed Sausage Fattener 1.4.1.0, accessed through public audio
and parameter interactions only. No proprietary binary/source inspection is
used. Color remains a moving EQ-like boost with a separately supported clipping
interaction; the low-Color startup discrepancy remains unresolved. The [next probe proposal](exact-color-tdf2/NEXT-STEPS.md) keeps the remaining
input/state assumptions explicit. No per-setting
correction table, trace forcing or fitted delay is added.

Sources, frozen protocols, hashes, original failures, full score tables and
scientific frequency tables are retained. Audio, libraries and intermediate
arrays stay local. Large text has lossless storage aliases; the already
compressed frequency tables preserve their exact original bytes and metadata.
See [storage notes](closeout/README.md).
