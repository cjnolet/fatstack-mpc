# V6 long-cycle HP coefficient identification

The declared rational-transfer route did not identify coefficient bits. Its
precondition for a bounded float search failed at both rates, so no float grid,
candidate model, fresh validation or production change followed from this study.

Three stereo training probes per rate used 1,048,576-frame cycles at 48/96 kHz,
one warmup cycle, two independent phase sets and an arbitrary same-phase
amplitude ratio. Excitation concentrates on periodic logarithmic anchors from
4 through 450 Hz with four anchors through 15 kHz. Complete reference/baseline
audio, commands, hashes and raw maximum/RMS errors are retained.

The inference fits real numerator/denominator coefficients in a bilinear
variable. It compares constrained order-4 HP, general order-4 and order-6
HP-plus-C0 models; no physical-frequency/Q fit or nominal formula grid is used.
The C0 input/output is never assumed numerically transparent.

## Bounded inference gate

Stable order-4 HP fits imply the following inter-probe nearest-float spreads:

| Rate | HP1 a1 / a2 spread | HP2 a1 / a2 spread |
|---|---:|---:|
| 48 kHz | 370 / 739 ULP | 346 / 691 ULP |
| 96 kHz | 466 / 929 ULP | 410 / 817 ULP |

The required common +/-1ULP neighborhood does not exist. The order-6 model
does not recover a consistent extra 40 Hz pair: additional fitted pairs appear
around 4–7 Hz, and four of six pooled fits are unstable. These coefficients are
diagnostic effective fits, not recovered implementation bits.

## Positive control and direct transfer discrepancy

The **same** order-4 inference on frozen FATSTACK0.2.5 audio produces zero
nearest-float a1/a2 spread across all three probes at both rates. Direct pooled
complex transfer differs across phase/level as follows:

| Rate | Reference transfer RMS difference | Frozen baseline difference |
|---|---:|---:|
| 48 kHz | 3.72e-5 through 4.11e-5 | 2.84e-10 through 2.88e-10 |
| 96 kHz | 1.496e-4 through 1.499e-4 | 2.75e-10 through 3.09e-10 |

Same-phase arbitrary-amplitude full-waveform scaling residuals reach
8.7724e-6 FS at 48 kHz and 2.9775e-5 FS at 96 kHz. Baseline residual maxima
are 3.68e-9 and 3.81e-9; input float-scaling discrepancies are below 2.60e-9.
The reference discrepancy therefore cannot be attributed to only the rational
solver or input rounding. Finite state/coefficient evaluation and possible C0
arithmetic remain material uncertainties. This rejects the declared scalar
transfer method as a coefficient-bit recovery method at this precision; it is
not a proof that joint finite-state identification is impossible.

`identification/` and `diagnostics/` are authoritative. The original high-power
polynomial initializer could land in unstable local minima; dividing every
basis term by common(1+q)^order fixes its conditioning without changing the
transfer model. A second correction explicitly casts audio to float64 before
FFT because this NumPy version preserves float32 as complex64. Both earlier
attempts and explanations are retained. Float64 analysis gives exactly the
same nearest-float spread/rejection, with a much lower baseline FFT floor.

Canonical source is frozen at
`6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee`;
the dist0.2.5 baseline remains immutable. No proprietary binary/source analysis,
product/core/skin/Git/device operation occurred. Public plugin audio API and
binary provenance hashes were used.

A separately authorized causal HP1 isolation experiment proceeds under
`hp1-isolation/`; it does not expand this rejected rational/grid study.

The causal followups subsequently identified HP1 and HP2 independently of C0.
`hp1-isolation/FINDINGS.md` records exact fresh HP1 signal-arithmetic validation
over131,072 raw stereo samples. `hp2-isolation/FINDINGS.md` records validated
downstream inactivity, unique HP2 coefficient bits, and exact fresh two-HP
validation over230,400 raw stereo samples. All frozen models remain immutable;
whole-plugin regression is owned separately by root.
