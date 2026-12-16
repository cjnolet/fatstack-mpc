# Bounded static Color hypothesis review

The useful next physical question is whether startup leaves a reproducible
**history-conditioned local Color response**, rather than merely an additive
startup background under one common local response. A retained control or
coefficient bank is one possible mechanism. The existing evidence justifies
this discriminator, not a numerical bank implementation, precision choice,
coefficient vector, target correction or declaration of the reference's private
architecture. No new DSP candidate is recommended from the available evidence.

## Selected falsifiable hypothesis

At 96 kHz, Fatness zero and held public Color25, the immediate/cold and
silent-first startup paths leave different local responses to the same small
LEFT perturbation after their common guarded suffix. The contrast is not
explained solely by adding a different matched-zero background to one common
local response. A startup-acquired control/coefficient state that remains after
ordinary audio settling is a physical realization of this hypothesis.

This deliberately distinguishes a retained local-response hypothesis from a
claim of continually drifting coefficients. It also does not claim that all
memory is a coefficient bank. State-dependent feedback rounding, forcing
interaction, lifecycle/activity differences or a different observation/input
coordinate can violate the simple additive-background description. Unknown
hidden states cannot be proved equal merely by waiting or observing small
outputs. Passing a public test will narrow an input-output premise, not expose
private state.

## Closed evidence supporting the question

| Evidence | Bounded consequence |
| --- | --- |
| V19 accepted-core static localization: at 96k immediate/F0/Gainnorm.5, Color0 RMS error is about 1.07e-10 FS and Color25 about .00521920 FS | The large static error already exists without Fatness; prioritize the Color-associated path |
| Pictured F50/C25 post100ms error is .00799932 immediate versus .000237031 delayed, while reference RMS is .471000/.471012 | History dependence survives the saved comparable suffix window; it is not explained only by the delayed full-record denominator |
| V14 quiet Color/C0 error at C25 is at most .25798240 dB immediate versus .01015125 dB silent-first; full/half level tests pass | The history contrast appears in quiet effective frequency weighting, not only loud nonlinear drive; a relative transfer is still not a private Color node |
| V17 cold C25 pre-step first-output proxy is 1.0012364387512207 reference versus 1.0012388229370117 H0 | A bounded public local first-output difference exists before the C25-to-C1 transition; this is not solely a large-output macro observation |
| V16 same-history C25 early/late perturbation translation is exact across all 32842 compared scalar rows, both repeats | There is no observed ongoing local-response drift between those two ages in that one guarded history; do not infer drift from held knobs or spectral period differences |
| V16 reference closure is not exact, with maximum about 5.93e-21 FS and positive final-output-envelope gaps | Simple final-output rounding alone does not explain every closure word; feedback/state/forcing effects remain possible, so no exact linear private kernel is proved |

V17's first-output sequence is an ensemble of separate fresh instances at 147
sampled ages, not a continuous trace of one private coefficient. Its raw proxy
includes background. All causal/scalar/activity gates pass, but those are
conditional public instruments. Its Color25-to1 event is phase zero and its
constant word runs do not prove Float coefficients, a global clock, literal
internal input, zero internal state or a stationary five-word filter. The
largest complete V17 error is mostly inherited Color25/prime history; small
post-step error does not repair that primary complete-record failure.

Likewise, the V16 exact early/late translation is within one public history.
It cannot establish equality across cold and silent-first states or all inputs.
The V14 stationarity failures remain failures, and V16 does not reclassify them.
These experiments have different inputs and metrics; their absolute errors are
not interchangeable improvement scores.

## Relevant accepted source facts

The authoritative accepted source is byte-identical to V12's canonical209
snapshot (SHA256 094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b).
Source alone shows:

- Reset starts Color frequency/gain controls at 40 Hz/0 dB and identity
  coefficient endpoints, with zero audio memories.
- Float control smoothers update before the Color coefficient update and use
  an explicit `next==state` snap to the exact target.
- At the global 32-frame phase zero, the previous endpoint becomes the start
  and a new absolute Double coefficient target is calculated. Double indexed
  FMA interpolation emits coefficients between those endpoints.
- First raw input activation snaps both Color endpoints to that sample's target.
  Controls and coefficient scheduling otherwise continue through silence;
  Color audio memories are processed only while its own idle gate is awake.

This separates four kinds of state: control smoother, coefficient interpolation,
audio filter memory and stage activity. The accepted graph intentionally
converges absolute targets rather than retaining a coefficient endpoint acquired
through the knob path. That is a useful contrast with the physical hypothesis,
not proof that the reference implements any specific alternative.

A value-change-only event-clock candidate with unchanged initialization/no-change
semantics cannot explain static Color25 records that contain no Color events.
Do not conflate the independent rapid-automation question with this static one.

## Use the already admitted discriminator first

V12 `color25-direct-ftz` already contains cold and eight-second-silent-first
C25 signed/full/half impulses and matched-zero controls, at both public Gain
bins. Their decoded input suffix words are identical. The shared suffix has
256421 frames; the pulse is at relative240000, followed by 16384 probe frames
and37 extra frames. There are no Color events. Both histories retain the same
relative168000 Gain no-op, and the 768000-frame silent prefix is an even6000
128-frame callbacks. Those are planned input correspondences, not fitted output
alignment. All ten original causal/metadata/parity gates pass. The earlier
gradual-only predecessor failure remains retained separately.

The bounded next diagnostic should use these **existing admitted records**,
under a separately reviewed no-new-audio plan:

1. Preserve every complete original raw stereo recording and original accuracy
   result. Reverify immutable source/input/output pins and exact public metadata.
2. Describe each history's raw first-pulse words, zero-at-onset backgrounds and
   full impulse/tail observations separately, with both gains, both signs and
   both amplitudes. Do not choose a favorable gain, sign, age or tail cutoff.
3. Compare the declared cold/silent suffix correspondence. Treat any
   pulse-minus-zero and cross-history contrasts as labeled public diagnostics,
   never as a private input, coefficient observation or prediction correction.
   Use a prospective exact/cell-aware rule and keep underflow, zero signs,
   rounding ambiguities and failures visible; no outcome-tuned tolerance.
4. Ask whether history changes only background, or also the signed/level-
   compatible local response. Keep the first-output and full tail questions
   distinct: equal first outputs would not exclude different denominator or
   state evolution. A raw first-output difference alone can still contain
   background/rounding contamination.

Agent12 now owns the exact source/metadata-only diagnostic proposal, including
appropriate metrics and controls. This review does not implement or execute its
reducer, choose numerical predictions or calculate new diagnostic values.
No fresh acquisition is justified merely because the existing files have not
yet been reduced under this particular question.

If the local response is indistinguishable across histories while only the raw
background differs, the retained-response hypothesis loses support in this
instrument; prioritize input/audio-memory/forcing or drive premises instead.
If a reproducible response contrast survives the declared controls, a single
history-independent additive-background model is insufficient. That supports
investigating retained control/coefficient state, but does not uniquely prove it
or identify the arithmetic needed for a runtime candidate. If eligibility or
rounding uncertainty prevents the distinction, report it as inconclusive.

## Failed graphs remain closed

| Tested graph | Retained disposition |
| --- | --- |
| V8 Float targets with absolute Double interpolation, optional Float audio | Broader raw-reference gates failed; a narrow low-Color improvement is not acceptance |
| V11 own-first-Color-wake snap | Rejected; all 750 static-grid outputs unchanged |
| V12 callback-local coefficient phase | All five broad gates failed; callback endpoint jump is not continuous rebasing |
| V12 independent five-current previous-target ramp, including shared-K target algebra | Predicted C1 direct-feedthrough loop walk absent in the reference; no whole-model promotion |
| V12 fixed unforced Float DFI/FMA family | Cold recurrence fails at relative134; silent-first was not attempted; no extracted vector |
| V13 callback-alternating Float ingress floor | Failed fixed cohort nonincrease despite quiet-word gains |
| V15 fixed unforced Float TDF2 family | Necessary cold denominator region empty at relative46 |
| V15 Float non-unity Color fallback | Eight of nine broad gates fail over930 complete records |
| V16 coupled `(a1,a2,K)` current reconstruction | Closed by its conditional C1 reconstruction bound; no trial |
| V16 normalized Float-current current-corrector | All nine broad gates fail over930 complete records, including all four low-Color targets |

A general state-memory question does not resurrect any of these implementations.
The empty fixed families are conditional on their literal-input, forcing,
observation/state and rounding premises; they do not prove changing coefficients.
Conversely, a different target formula alone cannot repair their failed fixed
recurrence under unchanged premises. Do not select an unnormalized coefficient
bank, filter topology, stop rule, dirty flag, endpoint table or precision family
without further evidence and an independent pre-output declaration.

## Scope

This review reads admitted closed reports, accepted source text and small
preparation/metadata sources only. One overbroad text search also traversed the
large admitted V12 closed results JSON; it produced no new reduction and no
numeric values from that search are used here. It does not read any reserved
offgrid32, C.067 or fresh72 content, execute/import DSP or numerical helpers,
calculate coefficient/control/audio predictions, decode PCM, build, modify
runtime/Git/UI or contact a device. V18 candidate outputs were not read.
Only this new review directory is written. Absence of a selected replacement
algorithm is intentional: the next actionable artifact is a discriminating
existing-data test, not another failed precision grid.
