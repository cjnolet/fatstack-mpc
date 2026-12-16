# Conditional continuous Color event-epoch design — not selected

This is a source-only design, not a candidate implementation or authorization.
Root's subsequently supplied held-control localization leaves the conspicuous
44.1 kHz delayed transient almost unchanged with Color held zero. Gain-held and
Fatness-held controls reduce it far more. Therefore this Color epoch graph is
**not selected as a repair for that transient**. Do not implement or render it
on the strength of the earlier Color-associated static results. The separate
early HP/guard/Gain/compressor wake question takes priority.

The proposed graph is retained here to make its trigger and continuity contract
reviewable without creating numerical predictions. No code/model/patch, trace,
coefficient target, build, render or runtime change is produced.

## Exact baseline and bounded question

Baseline is accepted raw209, source SHA256
`094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`.
Only the Color coefficient interpolation epoch may change after an effective
public Color value change. All existing control smoother updates, target math,
coefficient precision/interpolation arithmetic, audio memories, idle gates,
HP startup clocks, global frame counter, Gain, compression, limiter, parameter
mapping and latency behavior stay as in accepted209.

This is not V12's callback-local graph: callbacks/no-op setters do not reset its
phase, and the start is the old segment's coefficient at this frame, not its
previously stored endpoint. It is not a Float recurrence or a different target.
The prior bounded inventory and failed V12 gates remain unchanged.

## Public value identity at the available boundary

The native209 bridge/desktop route receives public normalized Float words,
maps to plain Float percent, then uses SDK plain-to-normalized storage. The
core's `value(2)` decodes the stored normalized Float with the existing Float
FMA before returning Double. Thus the original incoming normalized word is not
recoverable in general from the core's plain request; roundtrips can collapse
distinct inputs.

For this minimal core-only design the detector compares the **effective
clamped decoded plain Color percent returned by the existing `value(2)` path**.
This is the public value visible at that boundary, not the displayed rounded
integer label, smoothed frequency/gain, callback identity or setter-call count.
Use exact numerical equality of the already mapped Float-valued result; do not
add an epsilon or new quantization. Positive/negative zero are the same value.
Existing invalid-value fallback/clamping remains unchanged. A request that maps
to the same effective plain value is a no-op even if its original normalized
word differed. A request that displays the same rounded percent but maps to a
different effective plain value is a change.

This visibility limitation must appear in any later implementation/report.
An original-normalized-word detector would require a separate bridge/ABI change
and constitutes a different graph, not a silent substitution. It is not needed
for no-op callback suppression in this defined proposal.

The first valid process sample after reset latches the then-current request
without an event. Initial parameter loading is not a Color change. Subsequent
changes are observed at the first actually processed sample of a process call,
using the current parameter snapshot already read by accepted209. Invalid I/O
returns and zero-frame calls advance neither the detector nor Color phase.
Multiple requests before any intervening processed sample collapse to the final
visible value, as in the existing bridge. A return to the old value within that
same unprocessed interval is not a processed value change. Requests at different
processed samples remain distinct, including consecutive-sample changes.

## State and operation order

Additional state is only a Color phase in0..31, a detector-initialized flag and
its last effective plain request. Reset initializes phase0 and clears the flag.
The existing Color start/end tuples remain Double. The original `frameCount`
and all HP/activation state remain untouched.

For every sample, in the original order:

1. Run every existing smoother exactly once using the current public targets.
   Do not smooth the detector value or advance a smoother to obtain an anchor.
2. Form the Color coefficients the **old segment would emit at this very
   sample** if no Color-event rebase were applied. Follow the ordinary
   phase-zero endpoint/target update first when due, and the accepted indexed
   interpolation arithmetic/rounding order. Call this complete five-component
   tuple C_now. Do not use the last sample, the old endpoint or unsmoothed target.
3. If the existing first-raw-activation snap applies at this sample, preserve
   exactly its original newly smoothed target snap and emitted tuple. This
   existing activation behavior has priority over event continuity. Never add
   an activation-triggered phase reset. A coincident real Color event may reset
   the Color phase to0, but it must not replace or duplicate the activation snap.
4. Otherwise, on an effective public Color change, set the new start to C_now,
   new end to the canonical target calculated from the current already-updated
   smoothed Color states, and the separate Color phase to0. Emit C_now directly
   at this event sample, preserving all component words/signs rather than
   relying on algebraic phase-zero equality. Do not modify audio state.
5. With no event, emit the ordinary tuple. Advance the Color phase exactly once
   modulo32 after emission, just as the existing global phase advances once.
   Keep the original global counter increment and every other operation in place.

At ordinary Color phase0, retain the accepted update: old end becomes start,
new end is the current canonical target. At a Color event already on that
boundary, this gives the same C_now as the ordinary boundary output; reuse the
same target calculation. A non-boundary event starts a new32-frame interpolation
horizon from its current coefficient. At a new event before that horizon ends,
rebase again at the tuple that would emit at that new sample. No endpoint snap,
new precision, target correction, worker timer, elapsed-wall-time clock or
cumulative coefficient addition is introduced.

This specifies an emitted-coefficient continuity condition at public events
except the explicitly preserved first-activation snap. It does not guarantee
waveform smoothness, derivative continuity, nonlinear-path equality or better
reference accuracy. Target/control jumps, natural filter memory and existing
activation discontinuities are separate effects.

## Static and no-op invariants

Before the first effective runtime Color change, the separate phase equals the
old global phase modulo32 and uses exactly the old schedule. All static records
and all repeated same-value Color requests must remain byte-identical to209,
including delayed startup, zero signs, quiet tails and raw first activation.
This is a hard control, not an expected sonic improvement. Any non-identical
static output indicates an initialization/arithmetic/scheduling regression or
implementation mistake and stops the experiment before interpreting accuracy.

Color0 does not justify clearing/reinitializing filter memory. The original
unity shortcut, gate sleep/wake and control evolution through silence remain.
Other knobs changing while Color is held must produce no Color event.

## Prospective gates if this design is ever independently selected

No source or candidate is selected now. A future selection needs Root's explicit
source-freeze decision after the held-control evidence is reconciled. The
following acceptance rules are proposed now, before any candidate output; they
must not be weakened to obtain a success after execution.

- Prove source containment and exact canonical/native/actual baseline parity on
  the complete already admitted corpus before a variant is scored. Test the
  detector's mapped-value/no-op/same-frame/zero-frame/reset semantics and exact
  event-frame C_now continuity without a reference-output-derived expectation.
- Require byte-exact209 output for every case with no effective runtime Color
  change, including the750 static grid and the other static/no-op controls.
- Keep all72 existing joint-control automation macros at44.1/48/96k, both
  startup histories and blocks128/63. Include all930 already admitted complete
  stereo records as broad guards; no reserved offgrid32/C.067/fresh72 is opened.
- On the pictured `main-r44100-delayed/automation_jumps/probe.wav`, require at
  least1% improvement in **both complete raw peak and complete raw RMS error**:
  each metric must be at most.99 times its accepted209 value. Strict epsilon
  improvement or a secondary post100ms-only benefit is insufficient. This is
  a prospective materiality rule, not a claim of likely success or audibility.
- On every full record require no strict peak or RMS regression, no lost old
  1e-6FS peak pass or combined numeric pass, no lost exact-to-reference record,
  and finite original-sized outputs. Keep every tie/regression in the report.
- Require strict improvement of overall automation mean complete RMS and
  nonincrease for every automation rate/history/block/macro grouping. Broad
  suite/cohort and individual-field means must not increase. Do not let static
  identity dilute the automation mean or mask a failed automation cohort.
- Keep original sample positions/levels, prefixes, every event, backgrounds,
  both channels and full tails. No alignment, delay/latency compensation,
  trimming, padding, fitted gain, trace correction or selected frame/gain/sign.
  Preserve measured onset separately from peak timing and host latency.

If any required gate fails, reject the exact graph and retain its complete
failure. Do not choose another epoch, endpoint, precision or improvement window
under this declaration. Success on known data alone would still require a
separately approved independent actual-plugin and genuinely unseen validation
plan; it would not establish sonic identity.

## Root-supplied localization that limits selection

These approximate values were supplied directly by Root after its completed
frozen held-control diagnostic; this reviewer did not read new outputs or audit
them. Original pictured peak/RMS .9679335/.0181293; Colorheld0
.9631117/.0180596; Gainheld0dB .3575016/.00441578; Fatnessheld0
.3472195/.00572916. Color0's post100ms max/RMS are7.8678e-5/7.156e-6 versus
original .00856757/.000498. First20ms original RMS/referenceRMS
.48763/.14912 versus Color0 .48575/.15026.

These observations leave Color a possible later-remainder question while
arguing against selecting a Color-only epoch as the large early-transient fix.
They do not prove a private HP/Gain mechanism or waive the main complete-record
gates above. The graph remains conditional and unimplemented.
