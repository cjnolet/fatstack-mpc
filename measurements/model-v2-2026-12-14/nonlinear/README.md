# Independent nonlinear black-box identification

Only rendered audio and public host parameters were measured. No proprietary implementation was read or copied.

## Static limiter

The final limiter fits 14,081 measured samples with RMS error 4.55e-8:

```
C = 0.9885520935058594  # approximately -0.1 dBFS
T = 0.9*C
S = 0.1*C
y = x                                  if abs(x) <= T
y = sign(x)*(T + S*tanh((abs(x)-T)/S))   otherwise
```

Fit used F25/C0 reference noise versus F0/C0 reference noise scaled by the independently measured linear Fatness gain; low-level F0 noise is not clipped. See `limiter-and-gain-fit.json`.

## Fatness and compression

Clean later impulse tails show uncompressed Fatness gain essentially `10**(39*f/20)` where f is 0..1. Measured ratios at f=0/.25/.5/.75/1 are 1, 3.072610810, 9.441064023, 29.007548078, and 89.128588301. Differences from exactly39f dB are below0.00042dB and are not explained by a single adjusted exponent.

Steady 997 Hz sines across 22 compressed settings fit an approximately10:1 compression law with **34dB*f pre-compressor drive and5dB*f post-compressor makeup**. Fitted values are ratio9.9636, predrive33.9963dB*f, and makeup5.0037dB*f. Apparent steady sine-peak threshold is1.12513; actual RMS detector threshold depends on its attack/release law and must not be assumed equal to that peak threshold. See `static-compression-law.json`.

The early release portion of the high-to-low level step has gain-log slope approximately25.79/s at all three tested Fatness values. If the detector state is squared energy and ratio is10, this corresponds to an energy time constant near17.45ms; whole-envelope fits including the continuing input can give different apparent values. The model-fitting agent has investigated complete RMS detector families separately.

## Startup and idle behavior

The first nonzero excitation causes a large deterministic reference startup transient. The first0.25 impulse can produce roughly0.86 RMS over the following1024 samples, whereas the later -0.25 impulse is a modest linear EQ response. Startup must be measured separately from steady-state filter response.

Fresh997Hz signals at amplitudes3.2e-6 through9.5e-6 pass through unchanged to numerical noise at every tested setting; amplitude1e-5 activates processing. Warm and cold amplitude staircases differ. After a large warmup signal, the F0 and center cases return to unity about1.07seconds after the large signal ends, while the highest Fatness case can retain approximately100x gain but lose its EQ phase response. This suggests stage-dependent idle behavior, not a confirmed single global bypass timer. See `activity-threshold.json`, `threshold-refinement.json`, and `idle-timer.json`.

Do not treat the inspection-limited F100 last-sample field in `idle-timer.json` as a measured shutdown time. Normal-audio matching and exact low-level idle matching remain separate issues.

## Cold-start filter identification

Tiny first impulses at multiple offsets identify a 32-sample coefficient ramp in both high-pass sections. Within the first active processing chunk, first-sample gain approximately follows the square of ramp position because two sections are cascaded. An impulse in the latter half of a 64-frame chunk sees fully settled filters; an earlier impulse can excite the large transient.

A physical model reproduces six onset phases with normalized response RMSE1.13e-4: two direct-form-I high-pass sections begin near Nyquist (`sample_rate/2 -100.392365Hz`, Q0.672758) and linearly interpolate all five normalized coefficients to the low-cut target over32samples. The fitting script is `tools/research_startup_fit.py`; coefficients and per-case errors are in `startup/ramp-fit.json`. This is a coefficient-ramp model, not a stored output-waveform lookup.

The first active chunk depends on the host block boundaries. For an impulse at absolute sample32, a32-frame host block produces the startup transient, whereas64/128/512-frame blocks do not. The reference processes chunks of at most64samples and appears to activate from the chunk's beginning when its input exceeds the threshold. See `startup/block-invariance.json`. Consequently a globally anchored64-frame ramp alone cannot reproduce every host-block case.

Fatness control smoothing advances during leading silence: the measured control fraction at absolute samples32/63/127 is approximately0.07214/0.13515/0.25202, consistent with a10ms one-pole smoother initialized at zero and updated before processing. `startup/gain-ramp-fit.json` records these measurements.

Color also begins near neutral and moves toward the requested value. First-sample Color-filter ratios at early absolute onsets are near1 and approach the steady1.033299 value at center Color. Follow-up measurements identify separate approximately10ms smoothing of target frequency and gain, with32-frame coefficient interpolation and immediate coefficient initialization on first activation. See `startup/color-schedule/README.md`, `startup/color-initial-ratios.json`, and the associated fitted/measured coefficients. Small residual scheduling/parameter differences remain; exact matching is not established by these measurements.
