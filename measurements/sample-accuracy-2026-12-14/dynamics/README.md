# Sample-accuracy dynamics research

All reference measurements use independently generated audio rendered through
the user's licensed plugin. No proprietary source or binary inspection is used.
Reference data here is 96 kHz / 128-sample blocks. Full-band release validation
belongs to the parent validation suite; these files isolate makeup and linked
compressor behavior using a loud Left detector and quiet Right measurement path.

## Confirmed makeup arithmetic

`dense-gain.json` contains 129 independent Fatness measurements. The normalized
reference gain is reproduced to measurement precision by:

```
gain(f) = fast_db(1 + 39*f) / fast_db(1)
fast_db(d) = fastpow2(d * 0.16609640474436812f)
```

The fastapprox BSD-3-Clause implementation is public, commit `259f553d` in the
parent checkout. License: `fastapprox_helpers/COPYING`. A native `-ffast-math`
build matches all 129 measurements (maximum relative error 1.063e-9). Strict
left-to-right evaluation matches only 94 points.

`fastapprox_helpers/portable.c` makes the native reordering explicit with `fmaf`,
without enabling global fast math. It matches native fast-math results bit for bit
for 500,001 exp2 values, 100,001 log2 values, and 100,001 pow(x,-.9) values.
`portable-fastapprox-comparison.json` records this check and the 129-point result.

The operation that matters in exp2 is:

```
curved = fmaf(z, -1.49012907f, clipp + 121.2740575f)
result = curved + 27.7280233f / (4.84252568f - z)
```

The +1 dB conversion is measured as part of makeup. Its physical position in the
compressor detector path is not yet resolved.

## Compressor evidence and limitations

`joint-static-fit-F50.json` and `joint-static-fit-F100.json` fit an exponential
linked envelope with ordinary power gain reduction to loud-Left/quiet-Right data.
Replacing ordinary power with portable fastapprox power, then refitting, improves
independent held-out step data:

| Fatness | Ordinary power RMS | Fastapprox power RMS |
|---|---:|---:|
| 50% | 1.046e-7 | 1.472e-8 |
| 100% | 8.607e-7 | 1.787e-7 |

The fitted exponents move from .899979 / .900025 to .899998 / .900000, evidence
for `fastpow(envelope * scale, -.9f)`. Reciprocal-input and reciprocal-output
formulations perform worse. See `fastapprox-dynamic-fits.json`.

With exponent fixed at .9, float-state experiments are in
`fastapprox-state-fits.json`. The best state order is not consistent across both
Fatness values, so those order and coefficient constants are provisional. A
representative F50 double-state fit is:

```
attack alpha  = .008394368788909855
release alpha = .000688978013957957
scale in measured F0 detector coordinates = 7.0796837692542836
makeup ratio = 9.441064058392348
```

For F100, a representative fit is scale 50.12010346138831 and makeup ratio
89.1285886787061. The scale includes the F0 output gain; do not apply it directly
to an unboosted internal detector without converting coordinates.

The candidate `threshold = fast_db(-1 - 34*f)` predicts a related scale but is not
exact. Float control convergence explains some of the ppm difference but not all;
see `threshold-convergence.json`. This threshold placement remains a hypothesis.

Naive static gain estimation from median absolute Nyquist output is invalid:
the reference high-pass output contains persistent low-frequency offsets after
level changes. All reliable dynamic fits use the full measured F0 detector waveform.

## Confirmed warm makeup smoothing

A constant-F0 baseline render of the automation suite's quiet noise cancels the
entire linear audio path. At 1e-4 FS, the detector remains below compression.
The prefix before the first parameter event is bit-identical between recordings.

The reference smooths the **absolute makeup dB target**, not normalized Fatness
or linear gain, using a float decay FMA and a snap when the state cannot change:

```c
float state = 1.f;
float target = 1.f + 39.f * rawFatness;
float next = fmaf(decay, state - target, target);
if (next == state) next = target;
state = next;
float absoluteMakeup = portable_db(state);
```

Dividing absolute makeup by `portable_db(1)` gives the measured F0-relative ratio.
Using direct `portable_db(state)` avoids an unnecessary normalized round trip.

| Sample rate | Exact float decay | Float bits |
|---|---:|---|
| 44100 | .99773406982421875 | 0x3f7f6b80 |
| 48000 | .997920989990234375 | 0x3f7f77c0 |
| 96000 | .99896240234375 | 0x3f7fbc00 |

`makeup-decay-validation.json` validates each on three step directions. The
largest sample errors are respectively 1.76e-9, 1.22e-9, and 1.28e-9, consistent
with multiplication roundoff in dividing separately rounded F0 recordings.
Held-out 1→0 and 0→.5 RMS errors are around 1e-11. The next neighboring 64-ULP
decay candidates produce errors above 1e-6, so the chosen bit patterns are decisive.

At 48 kHz, fresh independently seeded quiet-noise data and a new reference render
were used. At 44.1/96 kHz, step curves were existing automation reference data;
only the constant-F0 baseline was newly rendered.

Source and reproduction: `fastapprox_helpers/makeup.c` (`makeup_db_curve`) and
`recover_makeup_decay.py`. `fit_makeup_automation.py` compares smoothing domains;
`fit_makeup_scaled.py` compares state scales, float operations, and stagnation snap.

The decay bit patterns are 64-ULP quantized, consistent with a fastapprox-like
exponential. The straightforward public `fastexp(-1/(.01*rate))` does **not**
produce these values. A bounded test of 156 ordinary/FMA expression orderings
also did not recover all three from an exact 10 ms input (`exp-order-candidates.json`).
A slightly different nominal time can yield all three quantized values, but there
is insufficient evidence to identify the actual coefficient formula. Use the
validated measured anchors without claiming an exact general-rate expression.
