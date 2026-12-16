# C25 generic Float DFI/FMA family: pre-output declaration

Status: proposal and mathematical bounds only. No reference/native output has been read for this study, no coefficient has been estimated, and no kernel has been loaded or executed. This declaration does not authorize extraction. The separate 24-condition physical instrument must first pass every frozen causal/metadata/parity gate, receive an independent audit, and receive an explicit root extraction GO. Its feasibility is necessary, not proof of Float state, LTI, stationarity, isolation, literal input, or zero state. The old V11 extraction gate remains false.

## One conditional family

The sole family has five independent finite binary32 coefficients `(b0,b1,b2,a1,a2)`, gradual underflow and round-to-nearest/ties-to-even. There is no `b1=a1` constraint, target formula, coefficient center, fitted bandwidth, ULP neighborhood, LUT, endpoint correction, recorded-zero addition, or inferred forcing term. The graph is:

```
t0 = RN32(b0*x)
t1 = FMA32(b1,x1,t0)
t2 = FMA32(b2,x2,t1)
t3 = FMA32(-a1,y1,t2)
y  = FMA32(-a2,y2,t3)
```

Require strict real Jury stability: `-1<a2<1`, `1+a1+a2>0`, `1-a1+a2>0`; hence `|a1|<2`. All coefficient values are exact binary32 values; both signed-zero words remain distinct candidates until the exact graph eliminates them. NaN/infinite coefficients and any nonfinite intermediate/output reject a candidate.

Permit one stationary vector per history (cold and silent-first), each common to both Gain scalars and all four signed/full-half probes. Do not impose equality between histories; report it if it occurs. Stationarity within either history is a hypothesis to test, not a gate already established. There is no per-sign, level, Gain, frame, sample, or probe vector.

The hypothesized kernel input is the literal left input word. Unknown private forcing is not bounded by the measured output floor. The floor is never RNE slack. Conditioned-state identification uses the observed two preprobe output words as hypotheses for `y[-2],y[-1]`, with literal prior input words `x[-2]=x[-1]=+0`. This can test a recurrence with unknown initial state; it cannot establish zero state, identify forcing placement, or prove that the observed coordinate is the actual kernel state. A separate zero-state, literal-input prediction must retain its failures. No conclusion of full-plugin matching follows from a conditioned-state survivor.

## Fixed observations, no target algebra

Use only the frozen `color25-direct` C25 outputs after root GO. Pair quarter/eighth outputs at the same raw index using the frozen exact scalar observer, retaining the real-cell alternative. Never subtract or add the recorded zero trace, form paired odd/even fitting targets, normalize an impulse, align, trim, or fit a gain.

For each history and each of positive/negative full/half, require a unique normal common Float lift at relative indices `-2..511`; all eight scalar recordings must support the same four lifted streams. If any required pair is incompatible, nonnormal or ambiguous, stop identification for that history; do not choose a lift by fit. Retain every alternative/zero sign in the report. The zero probe remains a raw falsification and scoring condition, not an input-forcing estimate. All 16384 probe frames and the 37 extra tail frames remain available unchanged for the later raw checks.

## Necessary denominator bounds, derived rather than centered

For fixed indices `n=3..511` in every signed/full-half lifted stream, the literal impulse inputs and their two delays are zero. Numerically the graph must satisfy

`v = RN32(-a1*y[n-1])`, `y[n] = RN32(v-a2*y[n-2])`.

The required observed values are normal, so the zero signs in the zero numerator terms cannot change these nonzero numeric results. Their signs are still tested later with the full graph.

Write `u=y[n-1]`, `w=y[n-2]`, and let `[L,U]` be the **closed outer hull** of the exact RNE cell of observed `y[n]` (the original open/closed endpoints are retained for later exact checks). With `|a1|<2`, the first product is finite, has magnitude at most `2*|u|`, and its absolute rounding error is at most

`E(u) = 2^-23*|u| + 2^-150`.

This follows from the global gradual-underflow bound `|RN32(p)-p| <= 2^-24*|p| + 2^-150`; no measured floor enters the bound. Since `v=-a1*u+e`, `|e|<=E`, and `v-a2*w` lies in the observed RNE cell, every member of this family lies in the necessary closed strip

`-U-E(u) <= a1*u+a2*w <= -L+E(u)`.

Start from the closed stable triangle with vertices `(-2,1),(2,1),(0,-1)` and clip it by **every** strip using exact rational arithmetic. No LS center or target coefficient estimate is needed. Do not omit small values, awkward samples, bad points or outliers. The closed triangle/closed strips form a conservative outer set; exact strict stability and exact chained rounding are applied during enumeration.

If this polygon is empty, stop with family failure. Otherwise take its exact coordinate extrema and enumerate every finite binary32 `a1,a2` inside the enclosing coordinate intervals, including endpoint words and both zero signs if present. The enclosing rectangle is necessary, not a fitted neighborhood. Record polygon vertices, exact bounds, Float rank endpoints, edge candidates and all strict-stability exclusions. If the rectangle has more than 2^20 pairs, stop as nonidentifiable within the predeclared resource cap; never shrink around a fit or widen the cap. For each remaining pair, test all fixed `n=3..511` observations under the exact recurrence. Reject on the first mismatch while retaining the mismatch and complete disposition count. These are necessary denominator tests only.

## Finite numerator preimages

For each denominator pair surviving the fixed recurrence, obtain complete Float preimages for `b0`, then `b1`, then `b2` from raw lifted samples 0, 1, 2 and the two conditioned preprobe output states, jointly over all four signed/full-half streams. Do not assume the preprobe states are zero. Insert the impulse amplitude at the appropriate one of `x,x1,x2` and the fixed denominator feedback into the graph above. For a fixed denominator and prior numerator candidates the remaining coefficient enters as `RN32(b*A)` or `FMA32(b,A,c)`. These maps and their nested fixed-feedback RNE maps are numerically monotone in `b` (reverse for negative A). Exact binary searches over the **entire finite binary32 coefficient word domain**, followed by intersection of all four constraints, therefore give a complete rank interval, rather than an arbitrary local width. Samples 0..2 are required normal, so numeric zero plateaus cannot equal the target; both signed-zero coefficient words are nevertheless retained and checked with the full graph. No intermediate can overflow for a finite b times these fixed power-of-two amplitudes plus the bounded observed feedback; any unexpected nonfinite condition stops the derivation.

The implementation must prove monotonic direction and inclusive/exclusive endpoint handling with source-independent rational/RNE synthetic guards before reading fresh outputs. This declaration freezes the mathematical inverse, not an unaudited implementation. If exact preimages cannot be implemented/proved as stated, stop; do not replace them with a coefficient fit.

Retain every inverse endpoint, tie and coefficient word. A single numerator inverse interval over 4096 words, more than 2^20 total five-coefficient tuples per history, or more than 2^27 scalar-map evaluations for bound construction is a resource-cap failure; do not truncate a set or sample it. Caps are operational limitations, not physical coefficient bounds. The exact complete family is the finite binary32 universe intersected by the stated necessary conditions; caps may make it unsearchable.

## Exact checks, scoring and model/tie lock

Test every enumerated tuple with the full five-operation graph from the two conditioned states against all four lifted streams at samples 0..511. No first-sample or denominator-only match earns acceptance. Then predict all five probes, including raw zero, through all 16384 probe frames plus all 37 extra tail frames. Use the same tuple and measured two-sample preprobe state for each conditional prediction; never inject any later recorded sample, residual, floor trace, or state reset. Apply the two known Float Gain multiplications to predictions and compare both raw scalar recordings directly; do not pick later ambiguous Float lifts by fit. A mismatch at any raw word, including a zero sign, remains a mismatch.

Also record literal-zero-state, literal-input predictions from the beginning of the complete recorded stereo inputs, using the history's constant kernel as the explicitly limited hypothesis. These complete raw scores test the limited hypothesis; a stationary kernel is not expected to explain an unmodelled startup, sleep, nonlinear stage or private forcing. Such a mismatch cannot be removed by excluding the prefix, adding the recorded zero, or claiming complete-plugin equivalence. Retain the sibling study's complete native/reference stereo primary scores unchanged.

For every candidate retain complete/per-channel max, RMS, relative RMS, exact word mismatch counts, ordered-Float distances including zero signs, count above 1e-6, and fixed prefix/prime/preprobe/probe/extra-tail windows. Keep raw zero, sign and level cases separate and joint. Preserve every candidate and exact tie; no best-RMS winner replaces a failed exact family. An empty exact conditional survivor set rejects the conditional family. A conditional survivor with any complete raw mismatch is not an adequate full raw/plugin model and authorizes no production change. Lock all candidates, all ties, failures and predictions in an immutable manifest before requesting any independent-validation inputs/outputs.

## Independent validation only after model/tie lock

If root authorizes validation after the above lock, a separate actor draws and records a new nonzero 32-bit seed after that lock. Use xorshift32 (left13, right17, left5, uint32 wrapping), one continuous low-level random stream, one binary stream, and one logarithmic chirp. Each has 16384 active frames followed by 16384 literal +0 left frames and the same 37 extra frames. Continuous samples are correctly rounded binary32 `2^-17 * signed_int32(next_u)/2^31`; binary samples are `+/-2^-17` from next_u's sign bit. Chirp is float64 analytic sine with seed-derived phase `2*pi*seed/2^32`, exponential frequency 20 to 18000 Hz over the active duration, amplitude 2^-17, then RN32; its exact input WAV and math-library/source hashes are locked before any output. It consumes no new coefficient fit.

Use both histories and both scalars with the frozen prime/right guard/event scheme, giving 12 main validation recordings per role. Continuous, binary and chirp are separate new instances. All causal/metadata/native-parity gates must still pass; do not lower amplitude, alter history or replace a seed after a failure. Score full raw stereo, every active/tail frame, all candidates and ties. Exact conditional prediction and complete raw adequacy remain distinct. Failure rejects the model without widening, retuning or selecting a different arithmetic family. Fresh output is not permitted until root explicitly approves these final frozen validation inputs.

## Stop ledger and scope

Any failed causal gate; ambiguous required early lift; empty strip/family; unjustified inverse; resource cap; nonfinite; mismatch; or failed validation is preserved. No retries with different windows, larger neighborhoods, different forcing slack, omitted points, changed history, scalar, graph or bounds belong to this declaration. A future materially different proposal requires a new independent pre-output declaration and does not erase these failures.

This is research-only. No production/core/Git/UI/device/deployment changes, no proprietary source/disassembly, no additional target algebra, no held-out .067 consumption. The active canonical source is read-only provenance; the staging root runtime/Git history is stale. No kernel build, DSP load, render, coefficient value search or reference output is authorized by this freeze.
