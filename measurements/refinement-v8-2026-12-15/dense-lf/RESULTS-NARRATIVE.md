# Dense-LF outcome and limits

The 84 approved actual identification recordings are complete. No reserved C=.067 output was rendered. All 42 unchanged H0 native outputs exactly reproduce the new actual FATSTACK 0.2.7 baselines. None of these results establishes sample equality with Sausage Fattener, and no source or setting law was selected or changed.

| Rate | Complete raw comparisons within 1e-6 FS | Mean full raw RMS | Worst full raw maximum |
| --- | ---: | ---: | ---: |
| 44.1 kHz | 0/14 | .0000720044 | .01256084 FS |
| 48 kHz | 4/14 | .0000268205 | .000385164 FS |
| 96 kHz | 4/14 | .0000720587 | .001359982 FS |

These primary scores retain startup, clipping, the guard, all nominal zeros, and the full impulse tail at their original sample positions and levels. `RESULTS.json` retains every comparison. `NATIVE-RESULTS.json` retains every unchanged H0/H1/OLD-RAMP comparison; previously rejected mechanisms remain ineligible for promotion.

## Failed and passing guards

The strict isolation guards failed and remain failed:

- The 44.1 kHz cold high-pass startup reaches the .9885520935 FS limiter ceiling in both products. Complete-record headroom and exact power-of-two scaling fail there. This startup was not removed from any primary score.
- Reference left output before the late impulse has a tiny nonzero floor, up to 9.70481816e-15 FS. Its state/denormal/forcing source is unknown. The reference cannot be called a literal zero-state filter based on this probe.
- Right guard periods already differ by approximately 1e-5 FS before the left impulse. The predeclared strict absolute stationarity gate therefore fails. The data do not establish a perfectly stationary guard or isolate a shared gain change.
- Full-record exact power-of-two equality also fails on tiny impulse tails at other rates. The complete residuals are retained; no linearity claim is substituted for them.

Every post-.25-second dense per-channel activity check and every impulse right/stereo activity check passes. Every dense held window at 2–4, 10–12, and 14–22 seconds has exact full-versus2*half equality in both products at all rates and Colors. These narrower observations support descriptive held-window transfer analysis, while leaving all original full-record failures intact. `DESCRIPTIVE-SUPPLEMENT.json` serializes these predeclared per-window controls and observed time/channel drift; it does not revise a gate.

The first native command failed during Python helper import, before any native directory/output. `NATIVE-ATTEMPT1.json` preserves that failure. The exact frozen script passed unchanged after supplying the repository tools directory through PYTHONPATH.

## Measured held transfer

The following are five-parameter effective Color/C0 biquad fits to the primary left/full14–22-second window. They are descriptive, conditional relative transfers. DC remains extrapolated. No original coefficient words, internal targets, or proprietary calculation graph are inferred uniquely.

| Color | Rate | Denominator natural frequency | Q | Extrapolated DC |
| --- | --- | ---: | ---: | ---: |
| .04 | 44.1 kHz | 40.0021 Hz | .72048 | +.52627 dB |
| .04 | 48 kHz | 40.0296 Hz | .72097 | +.54855 dB |
| .04 | 96 kHz | 33.7240 Hz | .60742 | +.20831 dB |
| .11 | 44.1 kHz | 45.6223 Hz | .74909 | -.40344 dB |
| .11 | 48 kHz | 45.2396 Hz | .74305 | +.46170 dB |
| .11 | 96 kHz | 39.8643 Hz | .65441 | -2.65385 dB |
| .23 | 44.1 kHz | 99.3236 Hz | .79280 | -.08390 dB |
| .23 | 48 kHz | 99.0250 Hz | .79042 | -.0000093 dB |
| .23 | 96 kHz | 100.4380 Hz | .80175 | -.44417 dB |

All primary free fits succeed without active bounds. The observed full-input time/channel differences are retained: the largest amplitude/phase changes across this study are approximately .01888 dB/.04495 degrees, at C=.04/96 kHz. Held full/half equality does not establish a fixed exact LTI coefficient vector; float signal-state rounding can produce an effective transfer.

H1's float target calculation with double state does not explain the large pole/DC shifts. The old float ramp is much closer at several settings: its unfitted 28-tone maximum amplitude discrepancy is .00225 dB for C=.11/44.1 kHz and .00286 dB for C=.11/96 kHz. It fails the C=.04 numerator/DC at 96 kHz, and its C=.23 discrepancies are .16863/.09871/.07475 dB at the three rates. It cannot be promoted as a general target law, accumulated endpoint rule, or per-setting table.

Guarded-impulse fits differ substantially from dense fits in the reference, especially at the lowest frequencies; some C=.04 fits approach or hit bounds. With the exact-state/stationarity guards failed, those formal fits add no reliable unique-word constraint. The owned double-state H0's corresponding dense/impulse transfers agree much more closely. This is evidence that the measurement/model-state interaction matters, not proof of a particular reference state implementation.

## What the coefficients constrain

`TRANSFER-ID.json` retains all five coefficients, nearest float words and offsets, local covariance/correlation, and six correlated full-input channel/time covariance. `COMBINATION-UNCERTAINTY.json` and `LATTICE-DIAGNOSTIC.json` express the cancellation sums in coefficient-lattice units. For these low-Color coefficient magnitudes the lattice unit is 2^-24, the smallest participating coefficient float ULP. It is not the much smaller float ULP of the canceled sum itself.

At 96 kHz/C=.11:

| Combination / 2^-24 | Effective fitted value | Nearest integer distance | Local sigma | Six-fit empirical sigma |
| --- | ---: | ---: | ---: | ---: |
| (1+a1+a2) / 2^-24 | 113.9828709 | -.0171291 from 114 | .0224923 | .0130830 |
| (b0+b1+b2) / 2^-24 | 83.9743941 | -.0256059 from 84 | .0170676 | .0194770 |

The same nearby integers recur across the six correlated fits and match the literal old-ramp held sums 114/84. This is conditional consistency of two sums, not recovery of five words. Individual a1/a2 uncertainty remains approximately 7.95/15.89 ULP locally and 10.85/21.70 ULP over the six fits. The b1−a1 combination remains uncertain by approximately 268/193 lattice ULP locally/empirically.

C=.23 cancellation sums are also constrained to approximately .023–.048 lattice ULP sigma across rates, while C=.04 sum uncertainty is roughly .2–1.4 units. At C=.04/96 kHz the fitted sums are approximately 81.5879 and 83.5682 units with empirical sigma1.2665/1.3198, so no unique sum integer is established. A fixed float coefficient vector would have integer sums; an effective float-state LTI fit need not. Fractional fitted sums, tiny formal covariance, and correlated variability must not be converted into forced coefficient words or confidence guarantees.

No new bandwidth, calculation graph, arithmetic corner, coefficient endpoint policy, or source candidate was selected. `PROPOSED-CONSTRAINT-TEST.md` records a possible feasibility test as a proposal only. The 12 reserved actual outputs remain unrendered.
