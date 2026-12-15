# Rejected candidate retained for research reproduction

**Do not integrate this header into production.** The domain check rejects it:
4 of24 endpoint history/rate cases are unstable or marginal. Counterexamples
include384kHz .86->.04 (denominator DC -1.4305e-6, pole radius1.00082526),768kHz
static/up (radius1.00112966), and1536kHz down (radius1.0). See
`candidate-domain-stability.json`. A stable exact realization remains unresolved.
The canonical DSP and CMake configuration were left untouched.

The instructions below preserve the exact research experiment and its useful
44.1/96kHz measurements. `ColorCoefficientCandidate.h`, with the existing
licensed `FastApproxMath.h`, implements only target coefficient calculation
and its ramp. The experiment keeps HP order/coefficient handling, DFI sample
processing, Gain, compressor, limiter, and the global frame counter unchanged.

The exact searched configuration is `calc=1, amplitude=2, reciprocal=1,
bandwidth=1.893, interpolation=1, activation=2, schedule=0` in the saved helper.
The helper was built with `-ffp-contract=off -fno-fast-math`. The header disables
Clang contraction locally for target arithmetic/frequency generation; do not
enable global fast math.

Per sample:

1. Smooth frequency and Color gain with the existing float FMA/snap recurrence.
   Target frequency is `ColorCoefficientCandidate::frequency(float(color))`;
   target gain is `8.f*float(color)`.
2. Detect first audio activation exactly as the existing processor does. Pass
   true to `beginSample` only on that sample. Its coefficient snap replaces the
   existing Color `colorStart=colorEnd=...` activation assignment; HP activation
   remains as before.
3. Call `beginSample(rate, frequencyState, gainDbState, float(color),
   frameCount, firstAudioActivation)`. On global frame multiples of32, it
   calculates float target coefficients and a constant float step from current
   to target divided by32. It also snaps on the first frame or a raw Color
   0->nonzero transition and clears the step.
4. Promote the5 current float coefficients to the existing double DFI Color
   biquad coefficients, in b0,b1,b2,a1,a2 order. Process both channels using that
   same coefficient set.
5. Call `endSample()` once after both channels. It performs5 float additions.
   There is no endpoint snap. Continue this coefficient clock while audio is
   inactive, as the previous Color target clock did.

Call `reset()` from the processor's reset path. The header's first-frame snap
matches the research helper's n=0 snap; the additional first-audio-activation
flag preserves the processor's existing behavior when leading silence delays
activation. Every measured research input activated in the first chunk, so
leading-silence behavior is not independently established by this study.

Two specific Color0/activation rules are part of this candidate and must be
reported as such: exactly zero **smoothed gain** returns identity coefficients;
and raw Color0->nonzero resets the current coefficients to the freshly
calculated target after that sample's control smoothing. These internal rules
were hypotheses in the activation grid, not established original behavior.
Changing a nontrivial unity-transfer Color0 filter to identity can alter state
history even though the ideal transfer is the same. Preserve the earlier build
and require compiled stress, static, dynamic, and startup comparisons before
retaining this change.

`calculate` retains the production .45*rate frequency clamp. This is inactive
in the44.1/96kHz research cases; its other-rate behavior needs normal compiled
validation. Research results improve the selected dynamic cases but regress
some96kHz steady endpoint cases, and do not establish sample accuracy.

The header matches the chosen research helper bitwise across24 cases and
10,088,016 sample comparisons at44.1/96kHz, including aligned/odd events and
three initial Color values. See `header-verification.json`; reproduce with
`tools/research_sample_linear_v3.py --verify-header` using the SDK Python
environment. This check compiled with strict arithmetic and does not replace
the production build's sanitizer, all-rate, and whole-plugin comparisons.
