# Phase-sensitive linear identification

These tests use locally rendered input/output audio only. No proprietary source
or binary inspection was used. Metrics are raw, unaligned, unnormalized sample
errors. The reference is the installed Sausage Fattener VST3. The requested
sample agreement threshold is maximum absolute sample error at most `1e-6`.

## Findings

The full steady F0/C0 linear path is **not sample accurate**. A double-precision
two-high-pass LTI fit validates at approximately -74 dB relative RMS on an
independent moderate chirp, with maximum error `1.63e-4`. A corrected search over
quantized SOS coefficients and float-state forms reaches -73.50 dB, maximum
`1.60e-4`; it does not improve enough to recommend a production change.

The .02 and .2 peak periodic multitone probes differ by up to `4.06e-4` in
estimated complex transfer. Fresh impulse tails also have amplitude-dependent
effective pole estimates. These observations are consistent with float state
and operation-order effects. They cannot be explained by a single more precise
double LTI response. Giving both HP numerators additional DC and antisymmetric
terms does not resolve the residual. Nominal 20/30 Hz, Q=2/3, float interpolation
experiments also fail to identify an exact realization.

The public BSD fastapprox frequency law is a substantially better candidate for
Color than the previous empirical power law:

```cpp
float center = 40.f + 6680.f * fastpow(float(color), 3.219f);
```

The final multiply and add above are float32 operations, and `fastpow` refers to
the public implementation at revision
`259f553d6f8463e4cb4ad5d0275bf2960ae98e41`. The frequency report is based on the
strict helper build; the root production implementation separately verifies
its explicit arithmetic order.

The following table validates **isolated Color**, using independently rendered
reference F0/C0 output as its input and separate reference F0/Color output as
its target. It does not validate the complete input-to-output plugin path.
RMS errors are for the full moderate chirp, including boundaries.

| Rate | Color | Old center law RMS | Public fastpow center RMS |
| --- | --- | --- | --- |
| 44.1 kHz | 50 | 1.394e-5 | 2.698e-6 |
| 44.1 kHz | 100 | 2.086e-5 | 1.431e-6 |
| 48 kHz | 50 | 1.099e-5 | 4.578e-6 |
| 48 kHz | 100 | 2.060e-5 | 1.364e-6 |
| 96 kHz | 50 | 1.937e-5 | 3.143e-5 |
| 96 kHz | 100 | 1.996e-5 | 1.695e-6 |

The 96 kHz C50 regression remains unresolved. Time-domain rational identification
from quiet noise gives effective center about 756.937 Hz there, compared with
the nominal law's 757.371 Hz. Pole coefficient rounding/interpolation can cause
this scale of effective-frequency shift at small normalized frequencies.

Noise-trained free Color biquads validate on independent C100 chirps with
interior maximum error approximately `1.4e-7`, `1.6e-7`, and `2.7e-7` at the
three rates. Full-recording maxima remain larger at the first samples. C50
interior maxima are `1.4e-6`, `1.6e-6`, and `5.25e-6`, respectively. These fitted
coefficients establish the achievable isolated Color fit, but are not a
general control-to-coefficient formula.

A bounded search of 576 plausible parameter/coefficient float implementations
was evaluated against six rate/control groups. It varied parameter precision,
coefficient calculation precision, four amplitude formulas, three coefficient
update methods, four parameter smoothing coefficients, and three bandwidths.
No consistent exact match was found. Similarly, C100 audio does not decisively
select DFI versus transposed DFII: independently rounded reference C0 input
adds uncertainty at this error scale, and double-state prediction gives the
lowest average error. Dividing C0 by the identified fixed
`fast_db(1) = 1.1219635009765625` before float32 rounding did not resolve this.

Using public fastsinh or fastersinh with nominal bandwidth 1.9 also fails to
explain the measured effective bandwidth near 1.893008. No unvalidated
coefficient realization is recommended.

The subsequently identified parameter smoother was tested separately:
`next = fmaf(decay, state - target, target)`, snapping to target if `next == state`.
Exact decay anchors were .99773406982421875, .997920989990234375, and
.99896240234375 at the three rates. All six Color frequency/gain states reached
their exact float targets within 131072 samples. With the existing double
coefficient math, steady validation is therefore unchanged. Six constrained
float coefficient generation/update variants also fail to resolve the 96 kHz
C50 discrepancy: the best gives chirp RMS `3.1428e-5` and linear float
coefficient interpolation worsens it to `6.6363e-5`. See
`color-fma-snap-validation.json`. Parameter-state residue with this snap rule
does not explain the steady Color mismatch.

## Reproduction

Run from the repository root using the SDK Python environment (NumPy, SciPy,
Numba). The reference renderer and the dynamics public fastapprox helper
libraries must already be built.

```sh
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear.py --render --fit
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear.py --color-controls
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear.py --sample-rate 44100 --color-law
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear.py --sample-rate 48000 --color-law
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear.py --sample-rate 96000 --color-law
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear.py --color-rational --color-float-controls
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear.py --color-fma-snap
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear.py --quantize
```

`--render` and `--color-controls` require fresh reference output destinations;
they do not overwrite existing reference recordings. The Color float-control
helper builds against the pinned public fastapprox checkout at
`../fastapprox/fastapprox/src`; its exact build command is in
`control_float_helpers/build.json`. Its enumerated settings are documented by
the branching in `control_float_helpers/helper.c` and the persistent Python
driver. Historical exploratory methods retained under `experiment_sources/`
also run from the repository root.

The primary multitone covers 8 Hz through 20 kHz, with a 4-second exact period,
independent stereo phases, and two amplitude levels. Reference renders repeat
two full warm-up cycles before recording. The held-out spectrum recordings
include quiet full-band noise and quiet/moderate logarithmic chirps at 44.1,
48, and 96 kHz. Separate trimmed metrics are diagnostic; full-recording sample
metrics remain the acceptance criterion.

Research-script corrections made during this pass: amplitude linearity now
compares the two separately measured amplitudes; the prior expression
accidentally compared the averaged response with itself. The candidate labeled
`DF1_double_accum` now uses explicit `np.float64` products and accumulation;
Numba's `float(np.float32(...))` had preserved float32. Its validation entries
have been recomputed. Neither correction changes production DSP.

The full 2,880-candidate HP quantization list is kept locally; its hash and the best candidates are versioned in `quantized-validation-44100-summary.json`.
