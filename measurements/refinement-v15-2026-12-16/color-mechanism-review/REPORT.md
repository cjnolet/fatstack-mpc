# V15 Color arithmetic: source and evidence review

This is a source-only review. No new DSP/model numerical execution, build, plugin execution or audio-file read was performed. The source receipts below cover the prior experiments used to delimit the next hypotheses; they are not a full-repository search proof. Production raw209/Desktop0.2.9, MPC0.2.21, Git and all V14-or-earlier evidence were left unchanged.

## Exact explicit-FMA TDF2 graph remains unexcluded

The proposed graph is `y=FMA(b0,x,s1); s1=FMA(-a1,y,FMA(b1,x,s2)); s2=FMA(-a2,y,RN(b2*x))`, with five independent finite binary32 coefficients, binary32 states and exact specified operation order.

The historical `tools/research_sample_linear.py::simulate` mode1 is a different arithmetic graph: `out=float32(b0*v+z1); z1=float32(float32(b1*v-a1*out)+z2); z2=float32(b2*v-a2*out)`. The source uses `@njit(cache=True,nogil=True)` and does not explicitly request FMA or fastmath. No machine code was inspected. Therefore its source does not establish execution of the new explicit-FMA grouping. The accompanying reconstructed-Color wrapper feeds separately rounded reference C0 output, sometimes divides/re-multiplies a fixed gain, repeats input for warmup and reports trimmed diagnostics. It cannot supply a causally exact private Color-input test.

V6 causal Color isolation explicitly searches only chained Float DFI/FMA, with b1=a1, pinned b0 and bounded a1/a2/b2 ULP neighborhoods. The selected C1 candidate matches 98,304 fresh excited samples; C.04, C0 and the tiny zero-history trace remain non-exact. This supports its conditional DFI graph at C1 without exhausting generic TDF2.

V12 later identifies the complete stable five-independent-Float DFI family under its fixed unforced/literal-input premise. Its one remaining denominator pair first fails at relative sample134 by four Float words. It does not reject another state realization or feedback rounding order. No causal complete generic five-Float TDF2 rejection was found in these prior experiments.

## Current209 Float Color with the exact unity shortcut is a distinct hypothesis

Canonical current209 Biquad state is stored in Double members. `processMeasured(float)` casts coefficients and state to Float and applies one rounded multiply plus four explicit Float FMAs. `processUnityAware(double)` first tests the exact Double coefficient identity and exact input/output-state equality, returns the input without creating a tail on that subspace, and otherwise calls the existing Double `process` recurrence.

The caller invokes `processUnityAware` only for Color at the measured HP-pair rates; unmeasured-rate Color calls `process` directly. Replacing only the fallback inside `processUnityAware` with `processMeasured(static_cast<float>(x))` would preserve the existing identity check and the caller's unmeasured-rate fallback. It must not cast before the exact identity predicate, coalesce previously unequal Double histories by Float equality, or reset/discard an unequal-state tail.

The V6 whole-runtime Float-audio trial predates `processUnityAware`. It worsens the retained broad reference cohort. V8 H2 changes direct dispatch to Float Color while also inheriting H1's rejected Float-target math; none of its H0/H1/H2 sources contains `processUnityAware`. Its retained reference-regression failures remain valid, although its old own-static/history-equality gate is superseded by the user's request to reproduce measured reference history behavior. V8 stage-buffer casts retain Double Color feedback state. Accepted unity promotion later retains the original Double recurrence for unequal tails. None is the exact current209-plus-Float-fallback combination.

Retaining Double Color in production is a broad-working approximation decision, not a measured global proof of reference Color precision. The next runtime candidate must stand on complete raw reference-regression evidence.

## Symbolic prerequisites for the new TDF2 executor

For a pulse at n0 and literal positive-zero inputs thereafter, the stated TDF2 graph gives `y[n]=FMA(-a1,y[n-1],RN(-a2*y[n-2]))` for n>=3. Under strict Jury stability, |a2|<1; a conservative bound on the first product's roundoff is `E=2^-24*abs(y[n-2])+2^-150`. For output rounding cell [L,U], the necessary closed strip is `-U-E <= a1*y[n-1]+a2*y[n-2] <= -L+E`. This reverses the first product of the V12 DFI recurrence; its old `2^-23*abs(y[n-1])` bound must not be copied.

Given the conditioned prehistory x[-2]=x[-1]=+0 with observed y[-2],y[-1], prestate is `s1=FMA(-a1,y[-1],RN(-a2*y[-2])); s2=RN(-a2*y[-1])`. This conditioned state is distinct from the literal initial TDF2 (+0,+0): the reconstructed s2 can be negative zero. Both APIs and signed-zero/nonzero-state controls must remain explicit.

The independent numerator maps are n0 `FMA(b0,A,s1pre)`; n1 `FMA(-a1,y0,FMA(b1,A,s2pre))`; n2 `FMA(-a1,y1,FMA(-a2,y0,RN(b2*A)))`. Complete monotone finite-Float inverses must cover all three independent numerators and reverse order for negative A. A true two-state native graph must agree with the rational model; reversing feedback order in a four-delay DFI implementation is insufficient during excitation.

Producer source review and a root source-freeze/GO remain required before first numerical execution/build. This report does not authorize any execution or claim a surviving TDF2 model.
