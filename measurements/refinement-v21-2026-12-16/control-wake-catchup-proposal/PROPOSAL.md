# Initial short-silence control reconstruction: bounded H3 source review

This is a source/prior review of the ONE rule supplied by Root, not an
implementation, experiment authorization, selected production graph or measured
improvement. No model, compiler, plugin, numerical recurrence, waveform or new
reference was executed/read here. All files created by this review are in V21.
The closed V20 evidence, DSP source, Git state and device remain untouched.

## Exact baseline and proposed rule

The reviewed H2 source is
`V20/control-wake-recovery/control-wake-recovery/model.cpp`, SHA-256
`677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`.
Its recurrence at lines150–153 computes the Float difference, Float FMA and
intentional `next == state ? target : next` stagnation snap. Gain resets to0;
makeup and threshold reset to1 (lines273,282,284). All three smoothers still
advance on every processed sample, including dormant stage samples.

H2 accumulates dormant `quiet` frames (line175). At own-stage wake it assigns
Gain or both stage4 control states directly to their current Float targets only
if that gate was dormant for at least `E = uint64_t(sampleRate)` frames
(lines377–393). Their normal per-sample loops then run unchanged. The explicit
integer threshold E is important: a fractional sample rate must not introduce
overlapping short/expired tests by mixing integer and double comparisons.

Root's H3 proposal extends exactly those two own-stage transitions. Before
calling the respective original `begin`, snapshot its previous `awake` flag
and `quiet` count N. If it was asleep and `begin` wakes it:

* For N >= E, retain H2's direct current-target assignment exactly.
* For N < E, reconstruct Gain from reset0, and makeup/threshold from reset1,
  by exactly N inherited `smoothFloat` applications toward each CURRENT Float
  target. Earlier targets during silence are deliberately discarded.

After reconstruction, retain the existing ordinary loops and consumed
conversions. The first current-chunk sample therefore receives recurrence step
N+1, not N. N excludes the complete current chunk; it is not increased by count
before reconstruction. The current target casts, recurrence, measured decay,
stagnation handling and conversion order are all inherited. There is no power
formula, geometric skip, precision search, new fitted constant or ramp variant.

Gain and compressor snapshots must be independent and stay at their existing
stage positions. Stage4 receives Gain's processed audio, and may first wake
later than Gain. Neither raw activation time nor the other gate's counter can
replace its own N. Preserve the existing whole-chunk hot detection: even when
the first hot sample is late in the chunk, `begin` activates the stage from
chunk sample0. Reconstruction must not move that boundary to the hot sample.

Nothing else changes: no Color, knee, Output, HP, envelope, audio arithmetic,
gate threshold/flags, 64-frame chunk geometry, clocks, parameter semantics,
state format, wrapper, UI or sample-rate adapter change is part of H3.

## Why the short branch is initial-only

The baseline gate starts asleep with quiet0. Before its first wake, `end`
adds the processed chunk count while asleep, so N counts prior complete chunks.
After any ordinary awake-to-asleep transition, the original `end` has already
established quiet >= E. While it remains asleep quiet only increases. A later
hot `begin` sets quiet0, but this occurs AFTER the proposed snapshot. Thus,
before counter overflow or external corruption, `!wasAwake && N < E` can only
describe that gate's first activation. It is not an extra ordinary reentry
reset. The separate counters allow one stage to be initial while another is
already active or expired.

If N=0, reconstruction executes zero prior steps and leaves the corresponding
reset value for the unchanged first current-sample step. Missing-input/output
early returns and zero-frame callbacks must not invent elapsed steps. N is
processed own-stage history, not wall-clock sleep or editor lifetime.

## Exact fixed-target argument and its limits

For a target fixed since DSP reset, the original state just before the first
own-stage wake is the inherited recurrence applied N times to its reset value.
Replaying those same N operations with the same Float target/decay and
stagnation branch reproduces that state bit for bit by finite induction.
The ordinary current loop consequently receives the same state. This argument
does not replace a current-toolchain complete-output parity check, and does not
claim new long-wake equivalence across arbitrary rates or inputs. The long-wake
branch remains H2's existing behavior.

When earlier targets changed, that proof intentionally no longer applies:
reconstruction substitutes a counterfactual history in which the PRESENT
target had been held since reset. H2 already advanced the states during
silence, so this is an initialization-law hypothesis, not recovery of omitted
computation. It is causal because it uses only a present target and elapsed
count; it does not establish the reference's private architecture.

Likewise, once H3 changes a control or output, later audio, compressor envelope
and own-stage wake times may differ. Retaining the literal H2 long-wake branch
does not prove complete later outputs equal H2 after an earlier divergence.

## Distinction from the rejected H1 prior

The exact V19 `sleep-target-snap/PHYSICAL-DIFF.patch` replaces each dormant
sample's smoother update with assignment to its then-current target. On wake
H1 resumes the recurrence from the last dormant target; it has no additional
wake reconstruction. H3 instead leaves all dormant updates intact and, only
on initial short wake, reconstructs from reset using the wake-time target and
N. These rules differ for changing targets and for a short initial interval
even with a fixed non-reset target. They must not be described as the same
experiment, or as evidence that H1's old failures have been repaired.

The pinned H1 RAW-RESULTS metadata retains rejection: strict no-regression,
suite/cohort/field means, automation improvement/group means, and both pictured
improvement gates failed. Its three old-pass preservation gates and fixed
negative-Gain word guard passed. No H1 failure or mandatory guard is removed
or relaxed by this proposal. Only that exact prior's source/diff/metadata and
the supplied H2 source/adapter pointers were inspected for this bounded task;
this is not a repository-wide novelty claim.

## Motivation is not a prediction fit

Root reports the admitted V20 prefix panel retains small errors at prefix0,
intermediate errors at256, and a different response by8192; all sixteen neutral
controls match the reference over the first100ms. Those observations motivate
an initial Gain/Fatness lifecycle question. This reviewer has not opened that
panel's audio or computed its errors. They do not identify a private reset,
time constant or unique graph. In particular raw prefix0 need not imply an
own-stage N=0: upstream filtering and existing chunk lookahead can delay a
downstream stage's first wake. No output sign, improvement percentage or exact
prefix dependence follows from the source-only argument.

## Callback cost must be checked before production

A direct exact replay is bounded but can be expensive in a single audio
callback. With Gain count Ng and compressor count Nc, the added work is
Ng + 2*Nc recurrence evaluations when both short branches trigger, at most
3*(E-1). This is a burst operation, not a steady per-second cost. Conservative
bounds, ignoring any earlier exact settling, are:

| Internal sample rate | Maximum total recurrence evaluations |
| --- | ---: |
| 44,100 Hz | 132,297 |
| 48,000 Hz | 143,997 |
| 96,000 Hz | 287,997 |
| 384,000 Hz | 1,151,997 |
| 3,072,000 Hz | 9,215,997 |

The last rate is a real adapter domain, not a hypothetical extension:
the pinned `sync_core.py` lines39–40 raises only the canonical384k rate cap
to3.072MHz for8x oversampling. The exact H2 generated core is pinned too.
Even the native384k bound is substantial serial work. A bounded loop alone
does not establish realtime safety, especially with several plugin instances.
No timing benchmark or ARM performance result is claimed here.

Exact early termination after reaching the target can preserve the recurrence,
because the inherited stagnation branch makes that target an absorbing state.
It must retain the target's exact Float word, including any signed-zero case,
and receive a separate exact proof if used. This observation is not authority
to add that optimization, cap N, approximate elapsed decay or change arithmetic.
If the selected rule cannot meet the supported callback budget, the candidate
must remain research-only rather than silently adopting another graph.

## Requirements before any later experiment

Root must select/authorize any implementation separately. A subsequent exact
diff should preserve the stated branch order, independent own counters,
N-versus-N+1 semantics and every inherited operation. Independent review must
check reset, zero-frame, fractional-rate, initial short, initial expired,
ordinary expired and delayed-downstream-wake cases, plus the3.072MHz bound.
Constant-target complete-word controls are an important falsifier of the
construction, not a reason to omit original changing-target errors.

Any later comparison must retain the existing complete-record/per-channel/
window metrics, failed models, no-regression requirements and Output/Gain
semantics. The public prefix panel is now known selection data; it cannot be
relabelled fresh validation. Any new reference acquisition would require a
separately frozen protocol and predictions first. No threshold fitting,
alternative graph, sealed-data access, deployment or claim of sonic identity
is authorized or established by this source review.
