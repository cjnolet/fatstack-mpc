# Independent linear response identification

The reference was treated only as a black-box processor. All numerical results derive from generated input audio and ordinary VST3 output renders.

The usable small-signal model is two high-pass biquads, an approximately +1dB baseline gain, and a constant-bandwidth peaking biquad controlled by Color. Fatness contributes an independent approximately39dB full-scale gain upstream of clipping/dynamics (other agents identify those stages).

`filter_parameters.json` and `filter_parameters.h` contain immediate implementation parameters. `dense_filter_fit.json` contains17Color points at44.1/48/96kHz and fitted digital coefficients. `color_peak_fit.json` records the initial5-point fit.

Color gain is8*normalizedColor dB, and its effectiveQ across sample rates follows the standard RBJ constant-bandwidth expression with bandwidth1.893octaves. A monotonic empirical center-frequency law fitsColor25–100% within0.91Hz. Its extrapolation below25% is preferable to the ill-conditioned direct lowColor fits, which were nonmonotonic.

An isolated1e-6 impulse or noise never activates the reference processing: output is unity for all25Fatness/Color settings. After a preceding active signal, the same microimpulse produces the ordinary filtered response. Subsequent identification used active warm-up and unclipped impulse levels.

Near-unit-pole float arithmetic makes the inferred low-frequency response amplitude/rate-sensitive. The normalized1e-3 and0.1impulse responses differ by up to5.5e-6at44.1kHz,1.24e-5at48kHz,and5.28e-5at96kHz. The compact filters are approximations and do not prove exact sample equivalence.

Reproduce fitted dense tables with `python tools/research_linear.py` from the staging repository. The `dense-*` and `low-*` folders preserve the inputs, normal VST3 outputs, and plans.
