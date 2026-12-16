# V16 same-history pulse closure and translation: independent method review

This is a source/symbolic review before DSP/model calculation or rendering. One96kHz/block128/F0/C.25/quarter-Gain condition retains the V12 cold guarded timeline. Public stimuli and event bytes are pinned separately by the producer. No coefficient/state realization follows from this design.

The four inputs Z/E/L/B omit pulses, contain the early pulse, contain the late pulse, or contain both. Two independent full A/B repeats cover every input, with fresh instances and separate host processes. Primary scores remain all original stereo samples from frame0 through EOF, including prime, no-op event, floor, zero signs and both tails; H2/reference comparisons receive no subtraction, translation, gain fit, normalization or trim.

## Fixed observable diagnostics

Closure is `C[n]=B[n]-E[n]-L[n]+Z[n]`, throughout the full record. The translated perturbation diagnostic is `T[k]=(L[t2+k]-Z[t2+k])-(E[t1+k]-Z[t1+k])`, only at the known input times, over the declared16384+37 common suffix samples. No lag is estimated. Prefix/pre-response differences remain separately reported; they are not erased by the diagnostic extraction.

Convert every finite Float output word exactly into integer units2^-150. A normal with exponent field e and fraction m has signed ticks `((1<<23)|m)<<e`; a subnormal has signed ticks `m<<1`. Every neighbor-midpoint RNE-cell endpoint is also an integer tick. Signed-zero words remain distinct in raw metrics even though their numerical tick value is0. Exact interval addition/subtraction gives an output-quantization envelope for C/T without double-subtraction uncertainty.

The envelope bounds the final declared output-rounding operation only. It does not bound internal feedback rounding, accumulated state error, nonlinear response, forcing interaction or an unobserved coordinate. For zero/subnormal words, retain explicit ambiguity flags; a conservative declared underflow-union outer envelope may cover gradual and pre/post-RNE flush output maps. Normal-domain RNE cells remain unchanged. A zero cell must not silently be treated as proving private gradual underflow.

Classify each exact interval as containing0, excluding0 with positive nearest-zero separation, or excluding0 only at an open tie boundary with zero gap infimum. Positive-gap witnesses support a resolved difference beyond the declared final-output envelope; tie-only exclusions are reported separately. No fitted epsilon or total hidden-rounding tolerance is introduced. Retain exact endpoints/flags, full residual max/RMS/counts and the first/worst witnesses. Native209 diagnostics are calibration evidence, not a universal bound on reference arithmetic.

## Minimal technical controls

All four raw A/B repeats must be byte-exact; no averaging or best-repeat selection. Preserve repeat max/RMS/word counts even if this fails. RIGHT outputs must be word-exact against the matched-zero record within each repeat. Keep complete raw headroom below.2FS. Recheck inherited postprime input-below-idle, conditional4x-RIGHT activity with no quiet run reaching96000frames, and raw quarter-output quiet for at least96000frames before the first pulse and through subsequent probes. Chunk accounting follows actual128-frame host calls, the168000-frame no-op split and their64-frame subchunks.

These are public or explicitly conditional instrument gates. With only quarter-Gain records, inherited quarter/eighth precision compatibility is not freshly re-established. Input-prefix equality against V12 proves stimulus reproduction, not equality of new private states or outputs. The continued right guard has different phase at the two pulse ages; the experiment does not hold private background state equal.

## Accepted, rejected and inconclusive interpretations

When technical controls pass, closure and local translation are evaluated separately. All intervals containing0 means no resolved violation of that relation for this intervention. A repeat-consistent positive-gap witness rejects an ideal relation explained only by the declared final-output quantization. Word differences contained by the envelope remain compatible with output rounding; this is not proof that rounding alone caused them.

Closure-compatible/translation-failing means a resolved age-dependent perturbation response without a resolved interaction from the earlier intervention. Closure-failing means a resolved cross-age carryover/additivity interaction; internal rounding, nonlinearity, forcing and coordinate effects remain alternatives. If both relations fail, report both observations without selecting a private mechanism. If both remain compatible, another general kernel/precision hypothesis may be worth an independently validated test; no global fixed-kernel identity is established. Tie-only cases and failed technical controls make the stronger isolated-response interpretation inconclusive while leaving all descriptive and raw results intact.

The2-second spacing may place most single-pulse tails below observable precision before the second pulse. Closure then mainly tests long-memory carryover; passing it cannot rule out instantaneous nonlinear/rounding behavior. Reproducible translation differences can still characterize observable local response stability, but do not uniquely identify time-varying coefficients or arbitrary hidden forcing.

No storage helpers, production algorithm, Git state, deployment or device operations are part of this review.
