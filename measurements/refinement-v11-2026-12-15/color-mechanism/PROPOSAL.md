# Color mechanism audit, iteration 11

The broad idea “double target calculation, float coefficient accumulation,
double audio” has already been executed. A retained-double-target/delta variant
is a missing precision interaction in the audited sources, but it is not a new
well-supported general mechanism. Keeping the canonical target and a continuously
self-correcting 32-sample update also conflicts with the supported conditional
C1 coefficient endpoint. Do not spend another whole-plugin render on this graph
without resolving that constraint or declaring a different, independently
motivated transition law.

This is source/report inspection and a proposal only. No model or reference
output, candidate source, compiler, audio host, product/UI edit, Git mutation,
installation or device action occurred. The current reference-history objective
supersedes the old own-static requirement; the conclusions below do not reject a
candidate for reproducing a measured history difference.

## What was already executed

`tools/research_sample_linear_v3.py` is stronger prior coverage than the v6/v8
summary labels imply. Its `calc==0` computes the RBJ target in double, then does
`target[k]=float(end[k])`, a float subtraction/division for `delta`, repeated
`float state += float delta`, and a double audio recurrence/state. The saved
results retain two such mode-1 configurations in the first history-noise
selection, twelve in the activation extension, and four in `schedule16`.

The exact old standard-amplitude/reciprocal-multiply/BW1.893 configuration is
present in the full anchor results and the noise history results. Its 96 kHz C1
held vector is `[1.2481098175048828, -1.512674331665039,
0.42367446422576904, -1.512674331665039, 0.6717853546142578]`. This is an old
prediction, not a newly calculated target or endpoint. The older program used
first-frame activation, old arithmetic and a reference-C0 input approximation;
it does not establish what an unchanged-source raw209 composition would output.
Those differences require honest qualification, not a claim that float
accumulation with a double formula is untested.

The earlier `control_float_helpers/helper.c` also evaluates double formulas into
float target storage before float accumulation. v4 reserves `amp<0` for double
absolute interpolation, while its accumulated branch uses float target math.
v6 RAMP uses float targets/deltas/current plus float DFI/FMA audio; its separate
previous-target-difference trial uses the same float target calculation. v8 H1
changes only to float targets while keeping double absolute interpolation/audio;
H2 adds float audio state to H1. None of these stores a double target and a
double delta while rounding only current coefficients after each addition.

`AUDIT.json` pins those sources, executed configurations and reports. The audit
is bounded source inspection and text search, not a proof against every
semantically equivalent program.

## The narrow missing interaction, stated without implementing it

If the parent deliberately elects a bounded falsification trial, the narrow
variant should start from raw209, retain its literal `colorFilter` double
operation order/functions/constants, and change only Color coefficient
interpolation at the three identified rates:

1. Keep current coefficients `C` in float, target `T` and delta `D` in double.
   Reset `C` to identity and `D` to zero.
2. After the unchanged per-sample float control smoothers, at unchanged global
   `frameCount & 31 == 0`, calculate `T=colorFilter(rate, frequencyState,
   gainState)` and `D=(T-double(C))/32` in double. Do not first round `T`.
3. On the exact existing first-raw-activation branch, snap `C=float(T)` from a
   newly evaluated target and clear `D`, including when activation is detected
   by a later hot sample in the current raw chunk. Do not substitute first
   positive Color, first Color-stage wake, first nonzero sample or host-call
   start.
4. Emit `double(C)` for this sample, then do
   `C=float(double(C)+D)` once, without endpoint snapping. Keep the delta fixed
   for its ordinary 32-frame interval. This is a double addition followed by a
   float assignment, not `float C += float D` or a hidden fused multiply-add.
5. Controls and coefficient target/current clocks continue through sleep exactly
   where raw209 prepares `p[n]`; filter audio state advances only through the
   unchanged stage gate. Preserve double audio FMA order and `processUnityAware`,
   all measured HPs/scalars, detector, rate fallback and first-activation logic.

This explicitly separates four clocks: controls every sample; target/delta at
the global 32-frame epoch and first raw activation; current addition once after
coefficient emission; audio activity at the existing up-to-64-frame stage gate.
No target rounding, control stagnation change, previous-target accumulator,
zero-gain shortcut, new sleep behavior or clock reset is bundled into it.

This is a precision interaction within the already tested target-minus-current
family. Merely redoing the float-target or previous-target-delta trials with a
new name would not establish a new mechanism.

## Existing conditional falsifier before any audio

The saved v7 target inspection gives canonical C1/96 kHz target-minus-held
distances of `[11.90258, -35.30339, 70.05981, -35.30339, 72.83506]` float ULP.
Canonical controls reach exactly 6720.05078125 Hz and 8 dB long before the
conditional C1 endpoint is observed. The Color target implementation/control
path remains literal in raw209.

For continuously refreshed `D=(T-C)/32`, a held float current in the same binade
can stall only when the change is at most half an ULP, hence target distance at
most about 16 ULP. Keeping `T` and `D` in double does not create a 35–73 ULP
stable held error. Four coordinates of the supported conditional vector lie
outside this radius. The graph therefore cannot reproduce that vector while
retaining the specified target, smoothers and clocks. Changing target math,
freezing updates before controls settle or using a previous-target difference
would each be another graph, and each needs its own prior audit/justification.

This is a conditional coefficient result. The C1 words were established under a
chained-float-FMA audio realization; the proposed model deliberately keeps
double audio. It is not a mathematical proof that every public output word or
useful approximate response is impossible with different double-audio
coefficients. Conversely, a possible approximate fit is not evidence that this
graph explains the measured mechanism. The conditional result is enough to
avoid presenting this narrow interaction as the missing explanation.

The v6 16/17-ULP algebraic target boxes must not be applied to an arbitrary
previous-target-difference accumulator. Their relevance here follows only from
the explicitly stated self-correcting recurrence. No arbitrary bandwidth or
per-coordinate endpoint is selected.

## Discriminating existing cohorts if the parent proceeds later

Use the simultaneous constraint inventory from
`refinement-v8-2026-12-15/coefficient-history-feasibility/TEST-PROPOSAL.md`, with
the high-Color silent-first supplement. A useful small constraint screen is:

- C1/96 kHz canonical held vector and the four immediate/delayed/one-loop/four-
  loop histories. Their full-vector response is required: equal b0 does not
  imply equal retained state. The 40 complete closed-loop recordings retain
  scalar, sign and zero controls.
- C=.11/48 and 96 kHz immediate versus eight-second-silent-first histories.
  Their effective DC cancellation pairs are respectively about 586/618 versus
  592/593, and 114/84 versus 149/149 in units of 2^-24. The effective fits are
  conditional envelopes with covariance/time/channel variability, not exact
  private words. C0 matched live suffixes are exact timing controls.
- Dense C=.04/.11/.23 at all three rates, including full/half pairs and the
  complete failed 44.1 kHz startup/impulse isolation guards. This blocks an
  explanation tailored to the accidental .11 OLD-RAMP match.
- High C=.5/.75/1 at 48/96 kHz, cold and silent-first. The 16 actual baseline
  silent-first outputs already match native bytes, and 15/16 reference
  comparisons pass 1e-6 FS, so global target changes face strong preservation
  evidence.

These are existing identification/selection data, not unseen validation.
Maintain the declared entire raw stereo recordings in primary scoring. Held
transfer or cancellation comparisons remain diagnostics; no trim, alignment,
gain fit or reference-static substitution enters raw scores. If a complete new
graph survives a predeclared joint screen, freeze one source/build and all
bindings before prediction, then use all 444 history conditions and the separate
943-reference catalogue, augmented by the high-Color supplement. Keep groups
separate and all regressions visible. Genuine new validation needs its own
frozen inputs and plan before any output. Reserved C=.067 remains sealed.

The present audit supports a better distinction between old and missing
precision interactions. It does not support another coefficient arithmetic
grid or a new production candidate. Causal identification of conditioning,
first-wake and audio-state effects is the useful next source of information.
