# One same-history Color pulse experiment — preparation only

This is source/input preparation for one public-audio intervention. No model,
plugin, compiler, prediction, mathematical diagnostic or reference output has
run here. The source freeze and stage authorizations are still pending. Existing
production raw/Desktop 0.2.9 and MPC 0.2.21, all 57 protected runtime files, Git,
UI, device state and prior experiments remain untouched.

At 96 kHz, block128, Fatness 0, Color 25% and the existing public quarter-Gain
bin, four inputs share the same continuously guarded cold timeline. LEFT has
no pulse, a +2^-17 pulse at frame240000, the same pulse at432000, or both. RIGHT
uses the V12 117.04457092285156 Hz guard: .03125 for24000 frames, then9.8e-6.
The same-Gain no-op remains at168000. Every record ends at448421, retaining
16384 response frames and37 extra frames after the late pulse. The first256421
zero/early input words reproduce V12 exactly; only source inputs were decoded
for that check. No prior output was decoded for preparation.

Two independent repeat batches include all four files. Each actual batch gets
a separate host process, with a fresh plugin instance per file. Native batches
also run in separate processes, with fresh DSP instances per render call. This
means eight outputs per role, not a setting/precision/rate grid. Repeats must
match in all raw words; no averaging or winning repeat is permitted.

Complete original stereo H2/reference recordings remain the primary scores.
They retain prime, startup, no-op, quiet intervals, floor, zero signs and both
tails at their original levels and positions. No alignment, normalization,
fitted gain, shift, latency compensation, trace correction or fitted endpoint
is used. Metadata, full native/actual parity, repeats, RIGHT invariance,
headroom, inherited conditional activity and observed downstream quiet are
separate technical gates in [PROTOCOL.json](PROTOCOL.json).

Two labeled secondary relations are tested: full-record closure
`B-E-L+Z`, and the late-versus-early perturbation response over the known
16384+37 sample offset. Every Float32 value becomes an exact integer in units
2^-150. Adjacent-Float midpoint cells retain endpoint ties; zero receives a
sign-agnostic conservative underflow outer envelope. Every row's original
words, residual, interval and ambiguity flags are retained in compressed CSV.
Positive-gap exclusions, open-boundary-only exclusions and compatibility are
reported separately. No fitted epsilon is introduced.

Those cells describe only a conditional final-output rounding operation. They
do not bound hidden feedback rounding or accumulated error, observe an internal
Color input, or identify a private state/precision graph. Native209 residuals
are calibration controls, not a universal reference-rounding tolerance. An
observable age-dependent perturbation response would still leave changing
coefficients, right-guard phase, background state, forcing and rounding effects
unresolved. Two seconds between pulses may leave little tail overlap: closure
then tests long-memory carryover and cannot exclude instantaneous nonlinearity.
Only one Gain bin is remeasured; old quarter/eighth, C0, signed and half-level
isolation evidence is supporting context, not a fresh pass here.

Early/zero and late/zero pairs also retain exact onset, all pre-pulse differences,
signal-significant onset at the fixed1e-12 FS threshold, and peak offset
separately. Unexpected offsets are flagged for investigation and never absorbed
into the model. Tiny exact prefix changes are not assumed to be audio transport.
This does not measure MPC hardware I/O or wrapper latency.

This extends old paired-pulse work contextually. V8's .04 history-specific paired
LTI fit failed; V11 changed cold/silent first-wake history; V12 tested one late
impulse and specified clocks/kernels; V13 changed one floor composition; V14
tested repeated multisine periods. None of those failures is relaxed here.
The distinct question is four-record closure and local translation within one
continuously guarded public history, without fitting another filter to it.

The runner reuses pinned native209 and actual 0.2.9/public-host artifacts. It
never builds. After independent source review and freeze, Root must separately
authorize synthetic math controls, native preflight, all-eight actual-H2 parity,
reference recording, and raw/secondary analysis. Reference output is blocked by
any native/actual-H2 preflight or parity failure. Reference control failures
remain recorded and make isolated-response interpretation inconclusive; a later
Root authorization may still request complete descriptive raw scores.

Source/input commands already used: `prepare.py prepare`. Future `prepare.py
freeze` refuses an unreviewed protocol. All `run.py` stages require a hash-bound
Root GO and prior-stage receipts. No stage beyond input preparation is currently
authorized. The independent [method review](../color-time-history-review/METHOD-REVIEW.md)
and [declaration](../color-time-history-review/METHOD-DECLARATION.json) are pinned
in the protocol. Existing licenses and SDK notices remain in `LICENSE` and
`source-snapshot/`; [copy provenance](SOURCE-COPY-PROVENANCE.json) records their
original paths and hashes.
