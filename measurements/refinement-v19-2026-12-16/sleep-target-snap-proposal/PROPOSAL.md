# One conditional sleep-target-snap graph — source design only

This proposes exactly one physical state policy against accepted209: while an
audio stage is asleep, its associated Gain or Fatness control states track the
current public targets directly; while it is awake, they use the unchanged
accepted smoothing recurrence. Gain belongs to stage3. Fatness makeup and
threshold belong together to stage4. Color, knee and Output are untouched.
This is **not selected or implemented** and is not an improvement claim.

The hypothesis differs from freezing controls at reset or last-awake values.
Fixed-negative-Gain silent-first controls strongly constrain that freeze. They
are compatible in principle with a dormant stage tracking its nondefault target,
then smoothing normally on later active requests. Compatibility is motivation,
not proof of this policy or a license to change more than the specified graph.

## Baseline and relevant premises

Accepted source is canonical209, SHA256
094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b.
It precomputes all smoother samples before running the audio stages and their
own gates. Input Gain dB, makeup dB and the linear threshold presently update on
every processed sample, even during literal silence while their audio stages
bypass. Own-stage gate.begin scans the full input chunk, whose length is at
most64 within the actual callback; end can sleep only after its quiet timeout.

Root's held-control localization makes Color a poor main early-transient target.
It does not establish this new policy. Gain/Fatness held changes alter drive and
nonlinear activity as well as their control trajectories. The exact measured HP
kernels, startup additions and independent own-wake clocks remain constraints.
A possible explanation is that some very short event-split chunks still leave
Gain or compressor asleep, so a public target change reaches that dormant stage
by assignment rather than by running the ordinary smoother. Whether the
pictured timeline actually exercises the differing branch is not established
here. No owned stage trace or reference internal state was calculated.

## Exactly one declared state transition

At the start of each existing audio stage, first evaluate its unchanged
`awake = idleGates[stage].begin(stage_input_left,stage_input_right,count)`.
This status applies to **every sample of that complete chunk**.

| Stage / retained control | Awake for this chunk | Asleep for this chunk |
| --- | --- | --- |
|3 / inputGainState, dB|Existing smoothFloat(state,Float(targetInputGain),controlDecay)|Assign Float(targetInputGain) exactly|
|4 / makeupDbState, dB|Existing smoothFloat(state,targetMakeupDb,controlDecay)|Assign existing Float targetMakeupDb exactly|
|4 / thresholdState, linear amplitude|Existing smoothFloat(state,targetThreshold,controlDecay)|Assign existing Float targetThreshold exactly|

Both Fatness states always use the same stage4 status. There is no independent
selection of state, stage, precision, threshold coordinate or snap direction.
No new target mapping, decay, rounding, threshold, per-event flag or fitted
constant is introduced. The existing target expressions and Float casts remain
exactly as in209. The assignments are per processed sample under the declared
chunk status; targets are the same callback snapshot already used by209.

A quiet input chunk is not necessarily asleep: while the gate's retention is
awake, normal smoothing continues. If end() falls asleep after a chunk, that
whole preceding chunk used awake smoothing. Only the next asleep chunk uses
target assignment. If a hot sample later in a chunk wakes the stage at begin,
all samples of that chunk use awake smoothing, including leading quiet samples.
No per-sample threshold crossing is substituted for the existing chunk rule.

Wake adds **no extra snap or reset**. It resumes the normal recurrence from the
state retained by the preceding asleep chunk. If a new public target arrives
exactly at the first awake chunk, normal smoothing begins from the old dormant
target toward the new one. It does not jump to that new target. If the first
chunk after reset is awake, the original reset state and original smoothing
apply; no first-instance special case is added.

## Minimal structural move and required refactor control

The existing p[] control records are prepared before the inputs to stages3/4
are available. An old cached awake flag would produce a different graph. The
minimal structural refactor must move only these three state updates and their
own consumed conversions to the corresponding stage loop:

- Leave the initial target snapshot and target expressions in their current
  callback scope. Leave Output, knee, Color frequency/gain updates and Color/HP
  coefficient scheduling in the original precompute loop and original order.
- Remove only inputGainState's advance and its inGain conversion from that
  precompute loop. After stage3 begin, fill the per-sample inGain records from
  the declared state transition, then perform the original two-channel Gain
  multiplication/bypass in the original channel/sample order.
- Remove only makeupDbState/thresholdState advances and the rawMakeup/fatGain/
  threshold record fields from the initial precompute. After stage4 begin,
  update makeup then threshold in their original relative order for each
  sample; perform the same decibels/rawMakeup/fatGain conversions and threshold
  record assignment, then execute the original level/envelope/reduction and
  audio operations. No envelope update is skipped, reset or retimed.
- Preserve each arithmetic expression, explicit FMA, cast and multiplication
  order. The independent state trajectories are moved in execution time, not
  resampled, doubled, shared across channels or consumed at another index.
  Existing per-sample values must be produced once and used for both channels.
- Keep stage begin/end location and expressions, gate threshold/retention,
  buffers, copies, raw activated flag, HP own counters, global counter, filter
  state, Color unity shortcut, gain mapping and output emission unchanged.

Before the physical variant is interpreted, a separately compiled canonical
**unconditional refactor control** must use the moved loops but always smooth,
exactly as209. It must reproduce all930 admitted accepted outputs word for word,
including signed zeros and tails. This is a positive refactor control, not a
second physical candidate. If it fails, fix/refreeze the refactor before any
variant output; do not attribute a refactor error to the new sleep policy.

The physical variant differs from that proved refactor only by the three
specified asleep assignments. Source containment must explicitly audit all
three moved expressions and both branch sites. No pseudo-private reference
state, coefficient table or measured trace enters the code.

## Reset, parameter and callback semantics

Reset values remain inputGainState0dB, makeupDbState1dB, thresholdState1. No
setter callback modifies these states. At least one actually processed asleep
sample is required to assign its target. Invalid input/output early returns and
zero-frame calls perform no control advance, target assignment or gate change,
as in209. Existing prepare/reset order and public initial synchronization stay.

Targets are read from the existing mapped public value snapshot. SDK/desktop
plain-normalized Float roundtrips are unchanged. Repeated identical setters,
same-value callback cuts and other-knob events do not create a special event;
the gate state and actual processed samples determine which transition applies.
Multiple public requests without intervening audio collapse to the final
visible value as in the current bridge. Preserve every original callback cut
and setter order; do not elide calls for held fields or same-value events.

Unlike the separate Color-epoch design, this graph may change static first-wake
outputs when a stage processes asleep samples at a nondefault target. Therefore
static identity is not a blanket predicted invariant. The applicable checks
are exact known controls and every broad before/after score. HP inputs/outputs,
HP phases and all pre-Gain Color/control trajectories in the owned graph should
remain word-identical under identical public timelines; any changed upstream
state indicates a refactor/containment defect, not the intended policy.

Although gate code stays unchanged, changed Gain output can legitimately change
a downstream gate's activity. Do not claim every gate flag must remain equal.
The new stage4 branch must use its own newly evaluated gate, not stage3/raw/HP
activity or a flag taken before modified Gain audio was produced.

## Prospective necessary controls and acceptance

No execution is authorized by this document. If Root independently selects the
one graph after source review, freeze complete source/artifact/input/plan pins
and the exact gates before predictions. Proposed fixed gates:

1. Canonical/refactor all930 exact-word parity must pass before any variant
   interpretation. Source invariants and finite outputs preserve the original
   full formats and sample counts.
2. Preserve exact reference equality of admitted quiet active Gain automation
   (both48/96k recordings), their initial/default/control mapping, and every
   previously exact complete reference recording. Preserve the original stage
   first-wake/kernel fixture checks and all original no-op/reset semantics.
3. The fixed-negative-Gain C0 silent-first quarter/eighth whole outputs are a
   mandatory countercheck: preserve their accepted words and very small complete
   reference errors. Include the full42 Gain-confirmation records, especially
   their first-wake samples and the known44.1k +36dB startup failure, as extra
   existing-data guards if not already in the930 set; do not replace their
   complete scores with held-window equality.
4. For the pictured44.1k delayed jumps case require at least1% improvement of
   both **complete raw peak and complete raw RMS error** relative to accepted209
   (each at most.99 times baseline). No first20ms/post100ms-only gain, clipping
   coincidence or strict epsilon reduction substitutes for this rule.
5. Across all930 original admitted complete records require no strict increase
   of peak or RMS error and no lost1e-6FS peak pass, combined numeric pass or
   exact-to-reference recording. All broad suite/cohort/field means must not
   increase, and overall automation mean complete RMS must strictly improve.
   Keep every tie/regression and every original failed instrument guard visible.
6. Preserve original input levels/positions, callbacks, parameter cuts/order,
   all prefixes/startup/automation/backgrounds/tails and both channels. No audio
   alignment, compensation, fitted gain, normalization, padding, trimming,
   waveform correction or selected point omission. Keep known-input significant
   onset, response-peak time and host-reported latency as distinct diagnostics.

These are source-stage proposed gates, not a statement that the graph will
satisfy them. Root must fix the final exact corpus/count definitions in an
executable plan before any model output. Existing42 Gain guards may enlarge
that corpus; they cannot silently be substituted for an original930 condition.
All generated variant outputs and failure evidence would remain retained.

## Falsifiers and stopping rules

If the only differing branches are never reached under an admitted timeline,
that graph predicts no benefit there; do not invent a wake reset to make it
move. If the unconditional refactor differs, stop at the refactor. If quiet
active Gain or isolated HP constraints fail, stop and retain the exact failure.
If whole-record/cohort guards or either pictured metric gate fail, reject this
one graph without a stage subset, wake snap, alternate target, threshold-domain
change, gate-clock change or retuned margin under this proposal.

Even a passing known-data trial would not prove this is the reference's internal
state policy or establish sonic identity. Independent actual-plugin containment
and genuinely unseen validation would require separate declarations after the
model is fixed. The pending held-factorial context and source-only prior review
are evidence, not authorization to fit control state to one macro.

## Evidence and scope

The adjacent prior review pins the relevant canonical source, V6 HP block1 and
irregular scheduling evidence, V9 Gain constraints, V12 startup context and C0
silent-first controls, V15 latency defaults and retained failed dynamics graphs.
No exact executed own-stage smoother-snap candidate was established in that
bounded review; that is not proof of universal novelty. A dormant-target policy
is a new physical question here, not a rebranding of frozen-at-reset controls,
filter-audio reset/keep, a Color epoch or previous-envelope delay.

Only source/report text and metadata were read. No reserved offgrid32/C.067/
fresh72, new experiment output, candidate PCM or proprietary code was accessed;
no DSP math/helper import, prediction, audio decode/render, build, runtime/Git,
publication or device action occurred. Only this proposal directory is written.
