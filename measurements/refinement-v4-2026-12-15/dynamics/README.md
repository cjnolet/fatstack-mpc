# Warmed dynamics normalization, v4

## Corrections accepted in 0.2.4

The locked 0.2.4 model applies the exact public normalization **after** the float
threshold smoother, in the existing reference-F0 signal coordinates:

```cpp
P = 1.011566162109375 * .9885520935058594;
normalizedEnvelope = envelope / (thresholdState * (P * P));
release = 1 - double(float(exp(-1 / (.0329 * 44100))));
```

The release coefficient is `.0006889700889587402` at every processing rate. The
accepted attack remains `.00839442`; the provisional fitted attack below was
not promoted into the product. P² corrects the measured-coordinate ratio; it
neither establishes two physical limiter stages nor adds a second audio gain.
The current output-domain limiter and reference-derived linear gain retain their
existing normalization. Moving that normalization in a future signal-path model
requires re-deriving the detector conversion to avoid counting P twice.

The full release is validated separately in `../unseen-v024/` (new material) and
`../reused-holdout-v024/` (regression material). Both reports retain all failures
and regressions. Isolated dynamics improvements do not establish complete-plugin
sample equality.


`tools/research_dynamics_v4.py` generates high/low amplitude ladders and alternating
stereo keys at 44.1, 48, and 96 kHz, then renders F0/F25/F50/F75/F100 through the
licensed reference. There is one complete warmup cycle. No reference binary or
source inspection, output alignment, or output gain fitting is used. No frozen
unseen-v023 observations are used for fitting or choosing these hypotheses.

A quiet measurement channel stays below the final limiter, while the F0 recording
provides the actual filtered detector waveform. This avoids fitting a filter model.
The one timing fit uses only the 96 kHz high-amplitude ladder; 32 other
rate/Fatness/amplitude/key combinations are held out.

## Exact public normalization is supported

The root agent independently identified the measured inactive normalization as

```
P = fast_db(+.1f) * fast_db(-.1f) = .9999858472729102
P^2 = .99997169474612
```

In **measured F0 audio coordinates**, compare

```
ratio = envelope(measuredF0) / (std_db(-34*Fatness) * P^power)
```

With production timing unchanged, held-out mean quiet-channel RMS is:

| Threshold factor | Mean RMS | Median relative RMS |
|---|---:|---:|
| 1 | 9.573e-8 | -105.11 dB |
| P | 5.828e-8 | -108.91 dB |
| P² | 4.055e-8 | -116.23 dB |
| P³ | 7.212e-8 | -110.61 dB |

Thus exact P² improves the comparison without fitting another threshold constant.
It also performs better than the old freely fitted .999971514866 factor by mean
held-out RMS when both use the v3 timing, although their difference is tiny.

**Coordinate warning:** F0 already contains a pass-through normalization P. A
production model that moves the limiter's preboost/postgain to their physical
positions must convert detector coordinates rather than blindly multiply its
threshold by P². One P may arise from the F0 measurement coordinates and another
from physical threshold normalization. These measurements establish the combined
ratio correction, not two physical limiter stages.

## Envelope timing

Fixing threshold to exact P², the timing fit gives

```
attack alpha = .008394285828219075
release alpha = .0006889701074158596
```

Held-out mean RMS becomes 3.101e-8, median relative RMS -119.58 dB, and maximum
sample error 2.216e-6. These are isolated quiet-channel results, not a complete
plugin sample-equality claim. Float-state variants were studied separately in v3
and did not improve on the double envelope.

The release matches a meaningful fixed-clock expression:

```
1 - float(exp(-1 / (.0329 * 44100)))
  = .0006889700889587402
```

F100 timing fits at 44.1/48/96 kHz and a 16x input-amplitude range remain near
attack .00839428–.00839431 and release .0006889695–.0006889701. Other Fatness values
shift the apparent best attack: about .0083952 at F25 and .0083924 at F75. That
makes it premature to declare an exact universal attack coefficient; it can absorb
remaining threshold/power arithmetic error.

A nominal 2.69 ms attack with float-rounded decay is competitive (held-out mean
RMS 3.086e-8), but its median error is worse than the fitted timing and its exact
coefficient differs. The data does not justify forcing that nominal value.
The straightforward public fastapprox exponential produces 64-ULP quantized
decays in this range, whereas the near-fit decays are not on that grid. An exact
public fastapprox coefficient expression has not been established.

## Baseline validity and retained diagnostics

The initial 4x telegraph key drove the F0 baseline into saturation. A clipped F0
recording cannot provide its original detector signal, so those results are
retained as invalid-control diagnostics in
`validation-initial-clipped-control.json`; they are not used in valid conclusions.
A separately rendered half-level key replaces that probe. Its known C0 limiter
is inverted only where baseline peaks are at least .005 FS below ceiling. The
largest such peak is approximately .969 FS, so inversion is well conditioned.
`validation-safe-control-before-inversion.json` preserves the intermediate check.
The high/low ladder baselines never reach the limiter and are never inverted.

The final `validation.json` records all 14 hypotheses, the 32 held-out comparisons
per hypothesis, per-rate/Fatness timing diagnostics, input hashes, and the own
helper/public-header hashes. It reports failures and residuals without hiding
outliers. No shared DSP or activity-study source was edited.
