# Color: existing evidence and limits

Color has a measured peaking-EQ component. Existing isolated tests also support
a separate Color-dependent limiter-softness control, so the evidence does not
support describing its full behavior as EQ only. Exact internal equations,
coefficient updates and state representation remain unidentified.

This is an existing-report/source and public-document review. No plugin, new
model arithmetic, fit, build, audio render, Git mutation or device operation ran.
Historical reports retain their original criteria and failures.

## Evidence table

| Question | Existing support | Claim limit and source |
| --- | --- | --- |
| Does Color perform EQ? | Warmed small-signal impulse/noise and complex-transfer measurements are well approximated by a peaking biquad. The initial free five-point fit moves its center from about 117 Hz at 25% to 6,720 Hz at 100%. | Effective transfer relative to a separately rounded C0 recording; not direct access to a private node. [Original identification](../../model-v2-2026-12-14/linear/SUMMARY.md), [free five-point fits](../../model-v2-2026-12-14/linear/color_peak_fit.json). |
| Is gain exactly 8C dB? | The five free-gain fits give approximately 1.99887/3.99981/6.00008/7.99991 dB at C25/50/75/100. | Supports an approximate nominal law. The later 17-point dense fitter **fixes** gain to 8C, so it is not independent 17-point verification. [Dense fitter source](../../../tools/research_linear.py), [model parameters](../../model-v2-2026-12-14/linear/filter_parameters.json). |
| Is center exactly 40+6680 fastpow(C,3.219)? | The licensed public-math expression improves 15 of 18 isolated steady comparisons over the preceding empirical power law. | The three 96 kHz/C50 cases regress. The expression is a supported model candidate, not a manufacturer-specified formula or complete coefficient realization. [Phase-sensitive identification](../../sample-accuracy-2026-12-14/linear/README.md). |
| Constant bandwidth or constant Q? | Original free-Q fits fall markedly at high Color. Later unrestricted five-coefficient high-Color fits project to approximately 1.893011–1.893014 octaves across 48/96 kHz. | Supports an approximate RBJ constant-octave shape. Neither literal 1.893 nor a private bandwidth parameter is identified; the projection assumes RBJ structure. Details below. [High-Color study](../../refinement-v8-2026-12-15/high-color-silent-first/REPORT.md), [existing projections](../../refinement-v8-2026-12-15/posthoc-high-color-public-nodes/REPORT.md). |
| Is Color EQ only? | Same-Color F0 baselines and a quiet linked channel reconstruct a loud channel's pre-limiter value. The resulting clipping curve changes with Color: normalized knee about .9 at C0, approaching 1 at C100, with a separate smoother. New static/dynamic/odd-frame validations at 44.1/96 kHz reach errors at most 3.71e-7 FS in this isolated reconstruction. | Strong evidence for an additional nonlinear-softness effect. The reconstruction assumes common linked gain and a linear quiet channel; near-zero division samples are guarded. It is not whole-plugin equality or proof of private code. [Limiter identification/validation](../../sample-accuracy-2026-12-15/dynamics-v3/README.md). |
| Does the EQ feed compression? | A pre-Color detector alternative worsens the linked-channel reconstruction to .277 FS on tones and .040 FS on noise; using the actual same-Color F0 path performs better. | Supports Color in the detector/audio path before compression under the tested feed-forward topology. Static linear transfers alone cannot uniquely order commuting filters. [Detector alternatives](../../sample-accuracy-2026-12-15/dynamics-v3/README.md). |
| Why is a better static EQ fit insufficient? | Cold/silent-first and approach-direction interventions retain Color-dependent transfer differences. C25 dominates many large joint-control errors. | Finite-precision/runtime history must be represented by a general mechanism. No per-setting endpoint table is justified. [Low-Color transfer](../../refinement-v8-2026-12-15/static-color-id/README.md), [joint-control triage](../../refinement-v11-2026-12-15/three-knob-triage/REPORT.md). |

## Bandwidth status

The early fitter starts Q at .707 but then optimizes it freely. Its initial
five-point result has Q .70850 at C50, .69044 at C75 and .59103 at C100. The
later dense C100 fits give Q .59106/.60907/.68371 at 44.1/48/96 kHz, respectively;
those earlier impulse fits have varying residuals and conditioning, so their
digits are not exact target constants.

The RBJ relation already used by the owned model is
`Q = 1 / (2*sinh((ln(2)/2)*BW*w/sin(w)))`. A fixed octave bandwidth therefore
implies rate/frequency-dependent Q. Only the low-frequency limit is constant;
BW 1.893 and Q .7071 must not be treated as exact synonyms even there.

The stronger high-Color study fits five generic coefficients without fixing
bandwidth or b1=a1. Its six silent-first reference projections are:

| Rate | C50 effective BW | C75 effective BW | C100 effective BW |
| ---: | ---: | ---: | ---: |
| 48 kHz | 1.893014404 | 1.893012042 | 1.893012284 |
| 96 kHz | 1.893011461 | 1.893013348 | 1.893012418 |

These are already-recorded conditional projections, not new calculations here.
The generic numerator departures remain important: C50/96 kHz has fitted
n0−1 about −2.49e-5. A good RBJ projection is not proof of an exact RBJ target.
The public-hyperbolic and C1 target studies explicitly call 1.893 a coarse
approximation; their rejected BW1.9/rounding/update graphs remain rejected.
No dedicated frozen constant-Q versus constant-BW full-graph acceptance trial
was found in this bounded review. [Public-function limits](../../refinement-v8-2026-12-15/public-hyperbolic-check/README.md),
[C1 conditional constraints](../../refinement-v6-2026-12-15/color-target-constraints/FINDINGS.md).

## What the fresh experiment should resolve

Use quiet, headroom-checked complex transfer and full/half/sign controls to
describe the EQ family before interpreting hot-signal harmonics. High Color at
several rates distinguishes warped bandwidth from fixed Q more clearly than
low-frequency points. Keep low Color and cold/delayed histories: those contain
the larger unresolved errors. Compare phase as well as magnitude, and retain
all complete raw waveforms as primary evidence.

Use matched same-Color linear controls and guarded linked-channel reconstruction
to separate extra clipping-softness behavior from the EQ's change in level into
the nonlinear stages. A change in THD alone would not prove a separate Color
waveshaper. No new parameter, source variant or bandwidth retune is selected by
this review; the fresh measurements need their own frozen analysis and heldouts.

## Public documentation

The current [manufacturer page](https://dadalife.com/sausage-fattener/) describes
a chain spanning compression and distortion. It does not document Color's EQ,
bandwidth, knee formula or internal ordering. The local VST3 Resources tree has
no discovered PDF/HTML manual; only file names were inventoried, and compiled
resources/executables were not opened. Manufacturer URL, HTTP metadata, body
hash and limited excerpts are retained in `public-docs/`.
