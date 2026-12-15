# Warmed full-band noise high-pass refinement

Input/output FFTs use an entire4-second quiet-noise period after one active warm-up cycle. Two stereo channels form a cross-power transfer estimate; fitting uses20–500Hz pluspass-band anchors. Chirps are separate validation signals, not coefficient-fitting data.

| Rate | Baseline quiet-chirp maxband error | Fitted quiet-chirp maxband error | Baseline moderate-chirp maxband error | Fitted moderate-chirp maxband error |
|---|---:|---:|---:|---:|
| 44100 | 0.003833 | 0.010212 | 0.004202 | 0.010581 |
| 48000 | 0.148810 | 0.008547 | 0.148781 | 0.009035 |
| 96000 | 0.114559 | 0.022529 | 0.114860 | 0.023958 |

Keep the existing44.1kHzparameters because its independentlyvalidated chirps are already closer. At48/96kHzthe fitted filters reduce the deep-bass mismatch substantially. These are double-precision LTI predictions atF0/C0; actual compiled-plugin validation at all settings is still required.

Parameters, digital coefficients, per-band signed errors, waveform residuals, and both baseline/fitted predictions are in `noise_filter_fit.json`. Reproduce with `python tools/research_linear_noise.py`.
