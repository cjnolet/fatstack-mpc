# Floor-aware scalar compatibility before a direct Color25 experiment

This is a new finite-precision feasibility study, not a continuation that changes V11's acceptance. V11 C1 extraction eligibility remains false: the matched-zero sign statistic exceeded its frozen2e-17FS limit at seven positions. No coefficient extraction follows from those recordings.

## Small predicate derived from the scalar graph

Let `q=RN32(z/4)` and `e=RN32(z/8)`, where `z` is a common pre-Gain value for one sample in two otherwise identical fresh histories. `z` may be binary32, binary64, or a real value. For a finite observed binary32 word `y`, construct its exact round-to-nearest/ties-even real cell `C(y)`. Ordinary bounds are midpoints to adjacent binary32 values; endpoint inclusion follows the output significand parity. Signed-zero cells are one-sided, with the zero sign tracked separately. The declared observed-output domain is finite `|q|,|e|<=1`, safely away from overflow.

The necessary real-coordinate condition is

```
I = 4*C(q) intersection 8*C(e), with consistent signed-zero provenance
I is nonempty.
```

For the Float-family hypothesis, also retain every binary32 word `w` in `I` that exactly produces both observed words under `RN32(w/4)` and `RN32(w/8)`. This is an exact inverse set, not a fitted coefficient neighborhood. When both observed outputs are normal, ordinary power-of-two lifting makes the set a common singleton: `4*q` and `8*e` have identical Float words. The real cell still contains non-Float binary64 values. Neither condition proves that the actual pre-Gain node or audio feedback state is Float, and neither proves linearity or isolation.

Every sample participates. Zero/subnormal observations retain their exact gradual-underflow cells plus a separately labeled FTZ-output alternative; DAZ/input flushing is conservatively unresolved there. No unique Float-node claim is made for those samples. An unresolved arithmetic domain must remain unresolved, not be dropped from raw scores or silently assigned a correction.

Apply this condition separately to zero/positive/negative/full/half outputs. Never subtract a measured zero trace to create the coordinate. Preserve the old sign and half statistics at their original2e-17 limit as diagnostics and preserve V11's failed receipt unchanged. A FloatDFI followed by a small common pre-Gain floor can satisfy the exact scalar graph while rounding that floor away in excited outputs; subtracting its visible zero trace twice then creates a nonzero sign residual. That is a rounding counterexample to a universal matched-zero identity, not a model of the reference's forcing law.

## Declared software tests and retained selection data

`instrument_math.py` implements exact rational binary32 round-to-nearest, multiplication, FMA, real cells and scalar inverse sets. It does not load a plugin or a compiled native renderer. Before results, freeze the code, bounded tests, canonical source/helper, accepted H2 provenance, old failed receipt and selected retained C1 words.

Synthetic tests use two fixed stable FloatDFI vectors (one dyadic toy and the already-published conditional C1 vector), zero/signed binary impulses and a deterministic multilevel word sequence. Independent floor levels0,2^-80,2^-60,2^-54 and a seven-sample sign cadence are declared before calculation. These are mathematical counterexamples, not fitted reference traces. Tests must show exact scalar compatibility for the valid common-coordinate graph, distinguish a declared terminal-floor counterexample, preserve quantization-cell binary64 alternatives, and report signed-zero/subnormal/FTZ ambiguity. A nonlinear shared coordinate must also pass scalar compatibility, explicitly demonstrating that the predicate alone cannot certify an IIR kernel.

The retained C1 feasibility selection is the v6 cold and v11 silent-first reference data, both quarter/eighth and allfive left probes. Only the complete16384-sample probe windows are used for the new scalar observations; original complete raw recordings, hashes, primary scores and failures remain untouched. Store every observed word-pair cell/inverse set and all failures/unresolved samples. These are known selection data, not fresh validation, recovered target words or a replacement V11 gate.

## Proposed future Color25 instrument

After root review, the main instrument would have20conditions:96k/block128/Fatness0/Color.25, two exact public Gain bins, five zero/±2^-17/±2^-18 left probes, and cold versus768000positive-zero first histories. The guard frequency is the pinned public expression `fmaf(6680.f,public_pow(.25f,3.219f),40.f)`; its exact word is calculated by the declared software emulation after the math freeze, without reference feedback. Keep .03125FS/.25s prime, raw9.8e-6FS afterward, phase.37, left probe at2.5s,16384probe frames plus37extra, and the same-Gain no-op at1.75s. No Color event or C1 prime. Do not prepare physical input WAVs during this feasibility stage.

Before any reference output, freeze exact input bytes/plans/artifacts and new causal predicates. Publish unchanged H2 native predictions, then verify actual H2 bytes and metadata, before reference rendering. Preserve complete raw product scores, including all prefixes and startup. The cold/silent suffix comparison is a separate intervention.

Fresh causal proof must include: raw guard/probes below the known HP input threshold after the prime; demonstrated HP sleep; continued pre-Gain Color/Gain activity; downstream quiet timeout; both scalar traces using global64-frame chunks; complete right invariance under left probes; exact finite-precision scalar compatibility; full headroom, zero floors and all failures. Do not inherit a fresh pass from V11 or from the old .04 failure. Main20records alone do not directly observe HP state. If inherited stage-order/timeout evidence plus the main observations cannot establish this, separately declare a minimal zero-left C0/same-frequency negative-control preflight (four scalar/history conditions) before outputs; it is not automatically included or authorized by this proposal.

Passing scalar/causal feasibility would still not establish a stationary biquad, `b1=a1`, FloatDFI audio, exact coefficients, or an intended target. Any later bounded family must be separately frozen and validated on new independently seeded complement data with complete raw zero/signed/level evidence. No LUT, per-setting/history endpoint, measured-zero addition or output correction is allowed. The32off-grid benchmark cohort and reserved C.067 dense outputs remain unused.
