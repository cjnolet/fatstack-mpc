# Color coefficient endpoint research

**Rejected for production: the candidate has unstable or marginal coefficient
endpoints in4 of24 tested raw/internal-rate history cases.** At384kHz, the
.86->.04 history gives denominator DC -1.4305e-6 and maximum pole radius
1.00082526. At768kHz, static/up histories give radius1.00112966; at1536kHz,
the down history is marginal with radius1.0. See
`candidate-domain-stability.json`. A stable, independently validated realization
is required before reconsidering production use. The canonical DSP and CMake
configuration were not changed for this candidate.

The float coefficient ramp remains useful research: it explains much of the
44.1kHz history effect and improves the selected dynamic cases, while some96kHz
cases regress. Those audio gains do not override the stability counterexamples.
Root's separately validated Color-dependent limiter knee does not confound
these measurements: reference peaks stay below.437 FS.

## New direct constraint

The same final Color.04 produces different steady output depending on control
history. Repeating the static Color.04 render is bitwise identical. All cases
use Fatness0/Gain0, the same old automation input, and the same event boundary.
The event is64-aligned at33088/72000 frames for44.1/96kHz. Comparisons below use
the last second, more than1.2 seconds after the final control change.

| Rate | History ending at.04 | Noise max / RMS difference from static.04 |
| --- | --- | --- |
| 44.1kHz | 0->.04 | 2.159e-5 /6.013e-6 |
| 44.1kHz | .86->.04 | 9.683e-4 /2.495e-4 |
| 96kHz | 0->.04 | 9.067e-5 /2.539e-5 |
| 96kHz | .86->.04 | 2.796e-4 /8.259e-5 |

Quiet noise and stereo tones also retain differences. Removing a constant
channel mean barely changes their RMS, so a simple persistent DC offset is
insufficient. This is a stronger constraint than another average spectral fit.
It supports history in coefficient/control endpoints or numerical filter
states. It does not by itself prove which state retains the history.

Six bounded noise-only effective-biquad fits, with b1=a1, found a numerator
versus denominator DC residue near +1.92e-6 for static/up histories and -1.92e-6
for the down history at44.1kHz. This is close to32 float ULP near1. Separate
stereo-tone RMS improves from about4.6–4.8e-5 with the nominal filter to about
1.2–1.45e-5 with those fitted coefficients. The96kHz fits are less precise.
These are diagnostics, not a general parameter law. The fit uses an analytic
filter Jacobian and at most120 evaluations per fit.

## Bounded arithmetic tests

The first grid declared320 variants:2 target-math precisions x4 amplitude
formulas x4 normalization methods x2 bandwidths x5 coefficient updates. Two
existing C100 coefficient groups, at44.1/96kHz, pruned the grid to16 candidates
for the new noise history comparison. The5 update methods were current double
linear interpolation, repeated float linear32 additions, float alpha1/32,
float FMA decay31/32, and the latter with stagnation snap. Amplitude and
reciprocal alternatives use only standard math or the licensed public
fastapprox implementation. Frequency/gain controls use the existing float
FMA/snap hypothesis and public center law.

Bandwidth1.9 fails the C100 anchors by a large margin: best squared
float-unit loss1.276e9, compared with3959 for bandwidth1.893. Public reciprocal
or amplitude alternatives in this grid do not rescue1.9. This rejects the
tested1.9 implementations; it does not reject every possible approximation
that could transform a nominal1.9 parameter.

A second bounded test retained32 variants within4x the best anchor loss and
tested3 activation rules, giving96 noise-scored combinations. The rules were:
always evaluate the coefficient filter; keep gain0 as identity; and gain0
identity plus resetting current coefficients when Color becomes nonzero.
The best noise-history candidate was:

```text
float target coefficient math, standard float trig/hyperbolic math
A = sqrt(public_fast_db(gainDb))
common float reciprocal for normalization
bandwidth = 1.893
delta = (targetCoefficient - currentCoefficient) / 32
currentCoefficient += delta, repeated each sample without endpoint snap
Color0 identity, with coefficient initialization when Color becomes nonzero
```

The candidate is selected using noise, including a separate diagnostic that
adds predicted history differences to actual static-reference audio. That
reference-static cancellation cannot serve as a production implementation.
Raw absolute errors against actual target audio are also reported and are the
relevant values below. Stereo tones were excluded from this particular
selection:

| Rate/history | Existing nominal tone max / RMS | Candidate tone max / RMS |
| --- | --- | --- |
| 44.1kHz static.04 | 1.264e-4 /4.842e-5 | 4.377e-5 /1.349e-5 |
| 44.1kHz 0->.04 | 1.237e-4 /4.828e-5 | 4.196e-5 /1.292e-5 |
| 44.1kHz .86->.04 | 1.328e-4 /4.632e-5 | 6.040e-5 /1.550e-5 |
| 96kHz static.04 | 1.992e-4 /5.314e-5 | 2.232e-4 /5.764e-5 |
| 96kHz 0->.04 | 1.705e-4 /5.548e-5 | 1.933e-4 /5.971e-5 |
| 96kHz .86->.04 | 1.786e-4 /4.664e-5 | 1.686e-4 /4.327e-5 |

The96kHz regressions prevent recommending the change. Float ramps can leave
different endpoints after a1-ULP target change, so rounding order needs stronger
constraints before another broad parameter fit. No new HP fit was attempted.

An additional16-variant check compared4 schedules x2 math precisions x2
amplitude formulas. The schedules were repeated float linear32/update32;
linear32 then hold32/update64; and per-sample float one-pole alpha1/32 with
target updates every32 or64 samples. Both one-pole schedules had much larger
endpoint-noise squared loss (best2.29e-7 versus1.05e-8 for linear32/update32).
The64-sample linear/hold schedule gave a similar endpoint score but failed
separate dynamic events: aligned96kHz noise maximum.00572 FS versus.000329 FS
for continuous32-sample updates.

The same best float-linear32 candidate also improves the previously recorded
dynamic Color-only events, which were excluded from its noise-endpoint
selection. These are different event positions on reused input audio, not new
waveforms. Raw first250ms results at96kHz are:

| Event/probe | Existing nominal max / RMS | Float-linear32 candidate max / RMS |
| --- | --- | --- |
| Aligned noise | .001561 /.0003024 | .0003293 /.00008145 |
| Odd noise | .001358 /.0002669 | .0005234 /.0001174 |
| Aligned tones | .005533 /.001147 | .004853 /.0008276 |
| Odd tones | .008681 /.001378 | .002914 /.0006341 |

This is useful dynamic sample improvement but does not remove the separate
96kHz endpoint regressions. The coefficient candidate remains research only.

`ColorCoefficientCandidate.h` isolates the exact selected coefficient math and
ramp for a compiled whole-plugin experiment; `INTEGRATION.md` specifies its
operation/activation order and limitations. A strict-arithmetic comparison
against the selected helper passed24 cases and10,088,016 sample comparisons
with bitwise-identical audio, coefficients, and control endpoints. That proves
the extracted implementation matches the research code in these cases, not
that either matches the reference or every platform/host schedule.

## Scope and reproduction

The inputs are reused regression files, not a globally unseen holdout. Quiet
noise is an amplitude-scaled version of the training noise and is not an
independent waveform. Stereo tones are distinct and excluded from these
particular fits/search selection. The measured Color0 input is separately
rounded reference audio, not an exact internal node. No output gain
normalization or time alignment is applied. The final-second windows diagnose
steady endpoints; they do not establish full-recording sample accuracy.

```sh
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear_v3.py --render-history --analyze-history
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear_v3.py --fit-history
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear_v3.py --search-coefficients
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear_v3.py --activation-search
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear_v3.py --schedule16
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear_v3.py --verify-header
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_linear_v3.py --provenance
```

Rendering requires fresh output directories and creates5 cases x3 probes x2
rates =30 reference WAVs. Published metadata/hash records are retained; WAVs
remain local under the repository's existing audio-artifact ignore rule.
`history-results.json` contains the direct history comparison;
`history-coefficients.json` the6 diagnostic fits;
`coefficient-update-search.json` the320-case grid/16 noise candidates;
`coefficient-activation-search.json` the96-case extension; and
`schedule16-results.json` the additional16 schedules and separate dynamic checks.

`provenance.json` hashes research sources, public math dependencies, all inputs,
reference WAVs/manifests, plans, and reports. Hashes are captured after the runs;
the host/reference binary entries are explicitly post-run observations. The
exact initial and extended helper source texts are preserved as
`helper-coefficient-search.cpp`, `helper-activation.cpp`, and
`helper-schedule16.cpp`; the initial helper
was reconstructed and verified against its recorded SHA256. The current Python
driver's default activation rule preserves the initial grid's semantics.
