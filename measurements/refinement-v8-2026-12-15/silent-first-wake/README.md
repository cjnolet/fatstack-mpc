# Silent-first Color .11: observed response and limits

Eight seconds of processing digital silence before first audio changes the reference's retained Color .11 response at both tested rates. The same intervention leaves the complete live C0 output byte-identical to the immediate-audio control, in both products and at both input levels. The Color contrast persists in the 14–22-second held window and is much larger than observed time/channel variation. This distinguishes activation/control-history-conditioned Color behavior from one universal current-setting transfer under these conditions. It does not identify intended proprietary targets or a unique internal coefficient/state mechanism.

The approved study produced exactly 16 actual recordings: unchanged actual FATSTACK 0.2.7 and the public reference, at 48/96 kHz, C0/.11, full/half input. Both channels are exact positive digital zero for eight seconds before any audio. The next 22 seconds reuse the frozen dense waveform bytes exactly. Parameters are fixed from time0, with no events and zero host warmup. The eight-second prefix is divisible by both block128 and control period32 at both rates. No right guard or earlier audio occurs.

`FROZEN-BEFORE.json` pins 88 files before new outputs, including the actual artifacts, host, source/build provenance, all new input words, and existing immediate-audio operands. All 24 unchanged H0/H1/OLD-RAMP native predictions were hash-pinned in `PREDICTIONS-BEFORE-ACTUAL.json` before the actual recordings. All eight H0 predictions exactly reproduce the new actual baseline. No H2, new source, coefficient law, endpoint policy, LUT, production change, or reserved .067 output was generated.

## Complete raw accuracy

Every primary score compares complete raw30-second stereo recordings at original levels and sample positions, including the entire prefix, first wake, and tail. There is no fitted gain, normalization, alignment, latency shift, or startup deletion. All four C0 baseline/reference cases pass 1e-6 FS; their only error is the tiny reference prefix floor. All four .11 cases fail 1e-6 FS.

The table reports the mean full/half recording RMS and worst maximum for Color .11. Full/half are paired amplitude controls, not independent waveforms.

| Rate / mechanism | Full raw mean RMS | Full raw worst maximum | Held14–22s mean RMS | Held worst maximum |
| --- | ---: | ---: | ---: | ---: |
| 48 kHz / H0 baseline | 2.36770e-6 | 1.81086e-5 | 2.76199e-6 | 1.23782e-5 |
| 48 kHz / H1 | 2.31678e-6 | 1.94977e-5 | 2.68662e-6 | 1.05961e-5 |
| 48 kHz / OLD-RAMP | 2.32621e-6 | 1.87471e-5 | 2.69379e-6 | 1.12847e-5 |
| 96 kHz / H0 baseline | 7.74477e-7 | 6.27543e-6 | 9.04535e-7 | 6.25337e-6 |
| 96 kHz / H1 | 8.75505e-6 | 6.82690e-5 | 1.01939e-5 | 4.29542e-5 |
| 96 kHz / OLD-RAMP | 8.76684e-6 | 6.91242e-5 | 1.02042e-5 | 4.58208e-5 |

H0 is clearly closest at 96 kHz. At 48 kHz the full-record ranking is mixed: H1 has slightly lower mean RMS, while H0 has the lowest worst maximum. H1 is slightly closer in the held window. None is exact, and this narrow outcome does not override the broader rejections of H1/OLD-RAMP. `NATIVE-HELD-SCORES.json` retains every model/rate/Color/level/window row, including C0 controls, prefix, first128/4096, and all three held windows.

## Input timing intervention

The comparison below is a separately declared within-product input timing intervention. It compares the known live suffix after silence to the pinned immediate-audio response to the same words. It is not an aligned accuracy score.

| Reference Color / rate | Held full-input maximum difference | Held RMS difference |
| --- | ---: | ---: |
| C0 / 48 kHz | 0 | 0 |
| .11 / 48 kHz | .0003428299 FS | .0001129319 FS |
| C0 / 96 kHz | 0 | 0 |
| .11 / 96 kHz | .0013567818 FS | .0004605968 FS |

These windows are live14–22 seconds in both conditions. The complete22-second live C0 outputs are byte-identical across the intervention for all eight product/rate/level controls. Thus the persistent Color contrast exceeds the observed C0/time-state floor in this experiment. A model required to reproduce every measured startup-conditioned response cannot simultaneously impose one universal settled audio response at the same current settings. Choosing that behavior contract is separate from identifying the proprietary implementation.

## Conditional held transfer and cancellation sums

The primary free generic biquad uses only left/full live14–22-second Color/C0 transfer. It does not impose b1=a1. Other channels/times/amplitudes are retained separately. All fits succeed without active bounds; DC is extrapolated because the high-pass zeros prevent direct observation.

| Rate / first audio | Denominator frequency | Q | Extrapolated DC | D0 / 2^-24 | N0 / 2^-24 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 48 kHz / immediate | 45.2396 Hz | .74305 | +.46170 dB | 586.0126 | 618.0052 |
| 48 kHz / after8s silence | 45.4682 Hz | .74665 | +.01474 dB | 591.9492 | 592.9546 |
| 96 kHz / immediate | 39.8643 Hz | .65441 | -2.65385 dB | 113.9829 | 83.9744 |
| 96 kHz / after8s silence | 45.5713 Hz | .74832 | -.00031 dB | 148.9548 | 148.9495 |

D0=1+a1+a2 and N0=b0+b1+b2. At these coefficient magnitudes, 2^-24 is the smallest participating float coefficient ULP, so a literal fixed float coefficient vector would have integer sums on that lattice. An effective float-state LTI fit need not. The silent-first results are conditionally consistent with nearby pairs592/593 at 48 kHz and149/149 at 96 kHz; no original five-word vector is selected.

At 48 kHz, D0/N0 local sigma are .08685/.09093 lattice units and the six correlated fit sigma are .13289/.14708. Their observed ranges are591.713–592.107 and592.677–593.108. At 96 kHz, local sigma are .04756/.04971, correlated fit sigma .12774/.14061, and observed ranges148.907–149.221 and148.901–149.242. These are conditional descriptive variability measures, not independent-trial confidence bounds or proof of intended coefficient bits.

Within the silent-first reference condition, maximum measured time/channel transfer changes are .00322 dB/.01556 degrees at 48 kHz and .00839 dB/.05912 degrees at 96 kHz, much smaller than the immediate-versus-silent Color shift. The unchanged H1 model predicts silent-first sums approximately592/594 and148/147; H0 predicts approximately592.287/592.287 and148.366/148.366. H0's 96 kHz unfitted28-tone transfer maximum error is .00302 dB versus H1's .05593 dB. These are mechanism diagnostics, not selected coefficient targets.

## Controls and unresolved limits

All live/full, first128/4096, and held full-versus2*half comparisons are exact in both products at both Colors/rates. All live activity checks pass and peaks stay below .036 FS. Full-record exact power-of-two equality fails for the reference because its prefix emits approximately1.000000046e-18 FS independently of input amplitude. That failure remains in every complete score; no literal zero reference state or proprietary denormal behavior is claimed.

The data do not decide whether the retained Color response comes from coefficient calculation, first-wake snapping, updates during silence, coefficient accumulation, signal-state arithmetic, or an interaction. A closer canonical silent-first transfer does not authorize copying persistent startup/knob-path bias into a model. `FEASIBILITY-NOTES.md` records only proposal-level constraints. No new target law, bandwidth sweep, normalization grid, source candidate, additional recording, or reserved output is selected here.
