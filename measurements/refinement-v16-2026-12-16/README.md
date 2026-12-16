# Color response stability and rejected coefficient ramps

No replacement DSP is accepted. Raw/Desktop stays **0.2.9**, MPC stays **0.2.21**,
and all 57 protected runtime files still match `b2138cb7b82fa6d339c9c4dabdfe927cffc7c76b`.
No installation, restart, actual candidate VST3 build, release or other-chat
message occurred. The next research step measures Color transition motion
directly; the failed models below are not retuned or promoted.

## The measured held response is stable in this local test

One 96 kHz, block128, Fatness0, Color25%, quarter-Gain history uses four matched
inputs: no pulse, an early pulse, a late pulse two seconds later, and both.
Two independent repeat batches yield eight complete files per role. All native,
actual FATSTACK and reference repeat, right-invariance, headroom, conditional
activity and quiet controls pass; all eight actual FATSTACK files match native.

The isolated early/late perturbation relation is exactly equal over all 32,842
stereo sample positions in both repeats. The reference LEFT pulse windows and
matched-zero LEFT windows also match raw words exactly across the two ages.
RIGHT backgrounds differ as designed. This supports a stable tested local
response; it does not establish a globally linear filter or static private
coefficients under every setting/history.

The reference retains a tiny closure difference after the earlier intervention:
maximum 5.927576269554996e-21 FS, RMS 3.505793143128564e-22 FS. Per repeat,
13,880 rows have positive separation outside the final-output rounding envelope
and two are open-boundary-only exclusions. These observations leave internal
rounding, forcing and state carryover unresolved. They do not justify adding
ongoing coefficient drift. The two-second pulse spacing limits sensitivity to
instantaneous nonlinear effects.

Complete FATSTACK/reference errors remain: peak 0.00026293090922990814 FS and
RMS about 2.4980375e-5 FS in these longer files, dominated by the shared RIGHT
history. The smaller RMS than a shorter earlier file is not an improvement:
record lengths differ and production is unchanged. No samples were removed,
shifted, normalized or corrected. Exact dyadic secondary diagnostics are
separate from primary full original stereo scores.

All 12 early/late timing pairs across roles/repeats have zero exact and
signal-significant onset offset, zero peak offset and exact prefixes. The
fixed threshold is 1e-12 FS. Host-reported latency remains separate from causal
onset, filter phase and peak timing; MPC hardware I/O was not measured.

See the [producer report](color-time-history/REPORT.md),
[independent audit](color-time-history-review/DATA-AUDIT-REPORT.md) and
[audit receipt](color-time-history-review/DATA-AUDIT-RECEIPT.json).

## Rejected mechanisms

A three-coordinate coupled-current proposal reconstructs `b0=1+K,b2=a2-K`.
Its final Float reconstruction residual cannot reach the earlier supported
conditional C1 vector's residual under the declared arithmetic. It was closed
by source/symbolic review, without a numerical or audio trial. An earlier
witness attribution in that review is explicitly corrected; use the
[corrected report](color-mechanism-review/REPORT-CORRECTED.md).

One new raw-six Float-current/Double-previous-target graph is source-frozen and
tested with mandatory canonical-target/control checks, all eleven histories,
a source-faithful current209 baseline and exact safety accounting. It fails
C1, loop-walk and stability requirements: 25,352 evaluated frames are unstable,
with every context retained. Its concrete C++ source remains unbuilt. See the
[report](color-raw-six/RESULTS-REPORT.md). Structural startup-history capability
alone is not sonic improvement.

The existing V12 normalized-five current-corrector had promising *partial*
feedthrough predictions relative to accepted current209, while retaining its
old exact-vector failures. An unchanged-helper replay reproduces all eleven
old inspection/skip objects bit for bit. All 213,164 evaluated and 5,160,147
proved-fixed frames are finite and strictly Jury stable. That safety result
justified a separately frozen whole-model trial; it did not establish a match.

The one compiled candidate changes only measured-rate Color coefficient state,
retaining current209 audio, unity shortcut, controls, Gain, target formula and
fallback behavior. Across 930 complete recordings (1,310,264,056 stereo words),
it fails **all nine** prospective partial-improvement gates:

| Result | Baseline | Candidate |
| --- | ---: | ---: |
| Mean complete-record RMS, FS | 0.000299383874358 | 0.000552058504831 |
| Maximum low-Color target magnitude error, dB | 0.257982399255 | 0.540581405586 |
| Maximum low-Color target phase error, degrees | 1.51612025222 | 3.17994700787 |

There are 313 per-record guard failures, 400 strict peak regressions, 461 strict
RMS regressions, four lost peak-tolerance passes and two new passes. Every one
of the four mandatory immediate96k low-Color complete-RMS targets worsens.
The EQ84 suite's aggregate mean improves, but does not override those failures.

The original DC-ratio motivation did not establish the correction direction.
At the worst 20.5 Hz C25 point, accepted-source error was already **positive**
0.257982399255 dB; the candidate increases it to positive 0.540581405586 dB.
No opposite-tilt correction is selected after this result. The report retains
all regressions and the prospective 1e-9 FS group-mean allowance explicitly;
no V15 gate or failed outcome is relabeled.

See the [safety replay](current-corrector-safety/REPORT.md),
[reused-data rationale](current-corrector-review/RATIONALE.md), and
[complete rejected audio trial](current-corrector-broad-checks/REPORT.md).
All 930 candidate WAVs remain local with hashes. Complete raw prefix, prime,
automation, idle and tail samples stay in primary scores without fitted shifts,
gain, delay, trace forcing or correction tables.

## Fresh validation remains sealed

Before candidate audio, six new synthetic stereo inputs and 72 conditions were
fixed across three rates, two histories, six Color positions and two Fatness
positions. They are [hash-locked](fresh-validation/INPUTS-PLANS-LOCK.json), but
have **not** been rendered or evaluated because the known-data candidate failed.
No fresh-validation success or actual candidate artifact match is claimed.
The reserved .067 and 32 off-grid reference datasets remain unread.

The next public experiment samples the first-output trajectory immediately
after a Color25→100% change at host blocks64/127/128, including a pre-step
anchor and dense first128 samples. Its purpose is to identify transition motion
before another general model, without inferring a private implementation or
fitting a correction from these failed endpoints.

Sources, licenses, frozen protocols, original drafts/corrections/failures,
complete scores and exact scientific CSV bytes are retained. Large text is
stored losslessly with path aliases; audio and libraries stay local. The
[storage notes](closeout/README.md) describe recovery and verification.
