# Bounded Float target/current/ramp prior inventory

No new Float precision composition is justified by this source and closed-report
review. Normalized Float target/current/current-origin Float-delta accumulation
was already implemented and tested. V8's Float-target/Double-absolute-ramp,
V12's retained-Double previous-target recurrence, and V16/V18's Double-target
current corrector are distinct graphs; their failures remain unchanged.

“Every RBJ intermediate is Float” is more specific than “the normalized target
and running state are Float.” The named old calculators still compute the angle
in Double before a Float cast, and some compute amplitude in Double. A calculator
that also rounds angle construction/rate arithmetic at each Float operation was
not found in these named sources. That narrow absence is not a new ramp family,
does not select a rounding order/amplitude/wake combination, and supplies no
evidence to prefer another precision grid or whole-model composition.

Only named admitted source/closed reports were opened. Filename-only navigation
was confined to named V6/V8/V12/V16/V18 prefixes; no fresh/holdout/reserved data
were searched or read. No producer module, DSP/audio library, WAV or NPZ was
loaded. No model/prediction, build, fit, rerender, production/Git/UI/device edit
or change to V19 occurred. Root owns any later experiment.

## Arithmetic ledger

F and D below mean stored binary32 and binary64. All five-coordinate tuples are
normalized `(b0,b1,b2,a1,a2)` unless the raw-six row says otherwise.

| Named executed graph | Target calculation/storage | Delta, emission, current | Initialization, clocks and stopping |
|---|---|---|---|
| V3 `calc0,mode1` | RBJ/trig/amplitude/normalization in D; normalized result cast to F target. The report/audit retain executed ordinary-pow BW1.893 direct-division and reciprocal variants. | F `D=(T-C)*(1.f/32.f)` on global32; emit C promoted to D, then F `C+=D`; old D audio expression. | Identity reset; sample0 snap to F target and zero delta. Activation variants0/1/2 separately control gain0 identity and raw0→nonzero snap. No endpoint snap or coefficient stagnation snap in mode1. |
| V3 `calc1,mode1` | Angle first computed in D then cast to F; F trig/alpha/raw terms/normalization; amplitude originates in D ordinary pow or named public alternatives, then cast to F. Normalized target/current/delta are F. | Same current-origin F delta/add and emit-before-add. | Same old clock/audio/activation rules. Modes2/3/4 are separately tested one-pole/FMA recurrences, not mode1 aliases. Mode4 alone has coefficient stagnation snap. |
| V4 eight target alternatives | D angle cast to F; F trig/alpha/raw coefficients; amplitude either D-pow→F, F-pow with `gain*.025f`, F-pow with `gain/40.f`, or `sqrt(public_db(gain))`; direct F division or F reciprocal products. Returned D fields promote already-rounded F targets. | F target/current/current-origin delta and F additions; emit before add to old D audio. | Identity reset, sample0 snap; extra raw0→nonzero Color snap; exact smoothed-gain0 identity. Global32, controls first; no endpoint/current-stagnation snap. |
| V6 `MeasuredColourRamp` current-origin | D angle/clamp/rate expression→F; F trig, `sqrt(public_db(gain))`, alpha, reciprocal and normalized products; F target. **Not every RBJ intermediate is F.** | F `D=(T-C)*(1.f/32.f)` on cached global phase0; emit C as D fields, then F `C+=D`. Float DFI/FMA measured-rate audio. | Identity current/zero delta reset. First own Color-stage wake snaps current to target and clears delta, after any same-frame epoch update. Target/current advances through sleeping stage calls too. No later reactivation reset, endpoint or coefficient-stagnation snap. |
| V6 previous-target follow-up | Same F target calculator. Adds F previous target P. | F `D=(T-P)*(1.f/32.f)` then P=T; emit-before-F-add. | Same rules, first own wake sets C=P=T and zero delta. No endpoint snap. |
| V6 one-line zero-target follow-up | Same current-origin graph, removing only `gainDb==0` identity return. | Same F target/current/delta and audio. | Same own-wake/global32/emit-before-add/no endpoint snap. This exact zero-return variant is already closed. |
| V8 H1 | Reuses the V6 F target calculator, promoted into D coefficient fields. | **D start/end absolute indexed interpolation**, no accumulated F current/delta. D audio. | Canonical207 first raw-activation snap, global32 and controls first. Endpoints get replaced each epoch; no mode1 accumulated endpoint. |
| V8 H2 | H1 target and D absolute interpolation unchanged. | Changes measured-rate Color audio dispatch to Float DFI/FMA. | H1 clocks/reset unchanged; older source has no later unity-aware helper. |
| V12 current-origin negative control | Canonical209 D RBJ target T; F C, D D. P is retained D diagnostic state. | D `D=(T-D(C))/32`; emit F C before `C=F(D(C)+D)`. | Identity C/P/T, zero delta reset; controls first/global32; first **raw** activation sets T=P, C=F(T), delta0. Continues silence. No coefficient endpoint/stagnation snap; only proven bitwise fixed-state skipping. |
| V12 previous-target loop-walk | Same canonical D target; P/D D and C F. | D `D=(T-P)/32`, P=T; emit then F-convert D addition. | Same initialization/raw-activation/global clock. No endpoint snap; distinct from V6's F target/P/delta program. |
| V16 normalized current-corrector runtime | Exact V12 current-origin program; canonical D target and D delta. | Float current emitted/promoted before D-add→F; canonical Double unity-aware Color audio. | Current209 raw activation/global32/controls and unity shortcut retained, measured-rate branch only. No endpoint/stagnation snap. |
| V18 coefficient/audio composition | Same V16 D target/D delta/F current, **not all-Float coefficient math**. | Only unity-aware nonidentity fallback becomes Float DFI/FMA. | Exact unity condition and original dispatch/raw activation remain. |
| V16 raw-six alternative | Six raw coordinates: D targets/previous target/delta and F current. | Raw previous-target double-delta history occurs before normalization; emit each promoted raw F current divided by promoted F a0, then round result once to F. | Separate raw-six program; not normalized-five F target/delta. It fails C1/loop/stability requirements and stays unbuilt as a whole-runtime candidate. |

All listed control smoothers retain their declared Float FMA stagnation snap.
That control-state snap must not be conflated with coefficient endpoint snapping
or a coefficient-current stagnation shortcut. The canonical209 target uses
explicit D numerator FMAs; the older F targets use ordinary Float numerator
products/adds with contraction disabled in the named source.

## Retained outcomes

- V3 selected Float-linear32 improves some reused dynamic cases but regresses
  several96k endpoints. Its candidate is rejected for marginal/unstable
  raw/internal-rate endpoints4/24. C100 anchor pruning, selected noise scoring,
  diagnostic reference-static cancellation and broader production accuracy
  are different evidence tiers; defined source alternatives are not all broad
  audio trials.
- V4's eight bounded amplitude/normalization alternatives all fail per-sample
  Jury stability in30/69 rate/history cases. The guarded-band candidate passes
  a finite stability precondition but the compiled coupled trial regresses
  overall. Neither result picks an all-Float standard calculator.
- V6 current-origin RAMP is rejected. Stored549-audio complete mean RMS changes
  pairedHP0.00011192154477508133→RAMP0.000205581847777731 FS; worst peak
  0.25592947006225586→0.266140878200531 FS. The previous-target follow-up
  mean is0.005352663198994078 FS, maximum1.9771041870117188 FS. Those are
  already stored aggregate rows, not new PCM reductions.
- The V6 zero-return removal worsens all135 changed audio RMS scores, loses
  most raw tolerance passes, and remains rejected.
- V8 H1 and H2 both fail the predeclared1056-case broad gates. H2 additionally
  fails47/234 meaningful matched-time history windows; changing audio precision
  did not rehabilitate the target/ramp family.
- V12 current-origin misses the supported C1 vector. The D-previous-target
  variant predicts b0 loop drift+256/+1024 Float words after one/four loops,
  whereas the direct reference b0 differences are0. No whole-model trial was
  supported for that previous-target graph.
- V16 current-corrector with Double audio fails all9 broad930 gates, mean RMS
  0.000299383874358→0.000552058504831 FS, and worsens all four mandatory
  low-Color complete-RMS targets. V18's Float-audio composition also fails
  all9 gates and all four targets. The old C1 coefficient failures are not
  repaired by a downstream audio-precision change.
- The separate V16 raw-six calculation fails C1, loop-walk and stability
  requirements, including25,352 evaluated unstable frames; it is not evidence
  supporting another all-Float normalized-state graph.

## Consequence

“Use Float coefficients and Float deltas” cannot motivate a new candidate: that
architecture is already tested. The narrow not-found expression of a wholly
Float angle/calculator does not have a measured proxy result favoring it over
these failed graphs. Nor do the reports support selecting a standard amplitude,
rounding order, add phase, or wake-reset composition after their scores.

Any independently motivated future general graph would first have to confront
the existing conditional C1 full-vector constraint, the direct immediate/
delayed/one-/four-loop b0 facts, zero-gain/history controls, public transition
motion and complete-trajectory safety. These are necessary proxy/eligibility
constraints, not proof of a proprietary realization or permission to fit their
endpoints. The C1 algebraic16/17-ULP bounds are conditional on their stated
self-correcting normalized-RBJ/rounding assumptions; they are not universal
exclusions of every Float graph.

The next useful work is Root's public/owned startup-trace discriminator, with
actual trace-on/off word parity established before export. This inventory
authorizes no implementation, prediction, grid, rerender or failed-graph
resurrection. Source hashes and literal source excerpts are retained separately.
