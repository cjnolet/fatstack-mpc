# Bounded prior inventory: current-corrector plus Float Color audio

The exact requested complete composition was not found in the named prior
sources reviewed. This is a bounded source distinction, not evidence that the
combination improves audio, matches the reference, or should become the next
candidate. No combined source, coefficient/audio prediction, build or render
was created. All previous exact and broad failures keep their status.

## Exact requested graph

The question combines canonical raw 209 controls/targets/global 32 scheduling with
V16's normalized-five current-origin corrector: Float current C, canonical Double
target T, Double D=(T-Double(C))/32, current emitted before C=Float(Double(C)+D),
first raw activation snap and zero delta, measured-rate guard only. Color audio
would use the existing Float DFI/FMA recurrence while retaining the complete
exact-unity condition/shortcut. Other rates and processing remain canonical.

“Float Color” here requires a wiring distinction. A literal dispatch change
`stage<2` to `stage<3` routes Color into the first Float branch and bypasses
`processUnityAware`. That does not preserve exact unity handling. The requested
unity-preserving audio behavior is described by V15's one-line fallback change
inside `processUnityAware`, with the original stage-dispatch guards retained.
This note does not implement that composition.

## Named source comparisons

| Prior source | Coefficient graph | Color audio / wake distinction | Complete requested composition? |
| --- | --- | --- | --- |
| Canonical 209, SHA 094ab6ad… | Canonical Double target, absolute Double indexed FMA interpolation | Double unity-aware fallback; first raw activation | No |
| V16 current-corrector, SHA 0987871d… | Exactly the requested normalized Float current / Double target-and-delta corrector, global 32, first raw activation; fallback rates unchanged | Existing `processUnityAware` falls back to Double `process(x)` | No: requested Float fallback absent |
| V15 Float Color, SHA 1aad3590… | Canonical 209 Double absolute interpolation unchanged | Exact unity condition/shortcut retained; only fallback becomes `processMeasured(float(x))` | No: current-origin corrector absent |
| V8 OLD-RAMP / original V6 RAMP, SHA 3d5e852e… | Float target calculation, Float delta/current; Float `(target-current)/32` and repeated Float adds | Float measured-rate audio, own first Color-stage wake, no later unity-aware helper | No: target/delta math, activation, baseline and unity behavior differ |
| V8 H2, SHA 63b0cd8d… | Float target calculation, Double absolute interpolation; no accumulated coefficient current | Literal measured-rate dispatch `stage<3`; no later unity-aware helper | No: corrector and unity handling absent |
| V12 `CoefficientProgram`, SHA 8599e92d… | Existing `double_target_minus_float_current` scalar recurrence supplies the V16 control program | Coefficient-only calculation, not a complete canonical 209 audio graph | No complete audio composition |

V15's difference from its canonical 209 snapshot is exactly the one fallback
line; source comparison confirms no coefficient-control change. V16 retains the
canonical Biquad/audio methods, including Double fallback, while its three edit
blocks add/reset/use the normalized corrector. V8's retained OLD-RAMP is
byte-identical to the original V6 `paired_hp_colour_ramp.cpp` source.

The older RAMP target is also substantively different: Float trigonometric and
amplitude/normalization calculation, Float delta, older non-FMA numerator
expressions and older baseline control arithmetic. It updates in Color-stage
processing using the cached global phase and snaps at that stage's first wake.
It cannot be treated as V16's canonical Double target/current-origin delta merely
because both retain Float current coefficients.

## Previous failures remain constraints

V15's fallback-only Float audio trial failed eight of nine broad gates over 930
complete recordings. V16's corrector with Double audio failed all nine over the
same 930 records, worsening all four mandatory low-Color targets and losing four
old peak-accuracy passes. V8 H2 failed its broad 1056 gate and a matched-time
history guard; OLD-RAMP remains the rejected earlier graph. The reports are
retained, not rescored or reclassified by this inventory.

The proposed combination would retain V16's coefficient program, so changing
its downstream audio recurrence does not repair that program's already failed
coefficient-level C1 constraints. Conditional C1 Float-DFI observations and V17's
constant public output-word runs do not establish a unique private coefficient
graph, precision, update clock, forcing model or general audio realization.
Their limited motivation cannot override any prior whole-model failure.

The earlier V16 prior inventory also identifies older current/previous-target,
Float-target, wake and absolute-interpolation trials. This review reads those
closed source/type ledgers in addition to the concrete sources above. It is not
a universal proof against all semantically equivalent programs, nor a precision
or topology grid. Exact file hashes are in `SOURCE-PINS.json`.

No V17 transfer/check-in files or other active V18 preparation were inventoried
or changed. Only this new source-review directory was written.
