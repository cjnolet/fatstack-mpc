# FATSTACK 0.2 response model

The DSP is independently authored from black-box audio measurements. No proprietary plugin code or firmware was copied. High-pass and peaking-EQ equations use the standard RBJ Audio EQ Cookbook forms; the measured parameters, fitting scripts, and probes are recorded with the results. The MPC SDK is MIT-licensed. The desktop wrapper uses JUCE under its published licensing terms.

## Signal path

1. Two high-pass biquads and approximately +1 dB linear gain. Physical parameters are calibrated at 44.1, 48, and 96 kHz and interpolated between those rates.
2. Constant-bandwidth Color peak: gain `8 * color` dB, bandwidth approximately 1.893 octaves, center frequency `40.0781314 + 6679.16488 * color^3.21940381` Hz, with Color normalized to 0..1.
3. Input drive `34 * fatness + Gain` dB.
4. Stereo-linked peak envelope, 10:1 compression above the fitted threshold 1.00194680674. The measured reference uses a fixed 44.1 kHz timing basis for attack/release at every sample rate; FATSTACK preserves that behavior. Nominal attack/release parameters are 2.68410166739 / 32.9315389956 ms at that basis.
5. Makeup `5 * fatness` dB.
6. Soft limiter, followed by the independent Output control. With ceiling `C = 0.9885520935058594`, knee start `T = 0.9*C`, and span `S = 0.1*C`, the limiter passes `x` unchanged below T; above it, output magnitude is `T + S*tanh((abs(x)-T)/S)`.

The total uncompressed drive is approximately 39 dB across Fatness's range. Gain remains an input control with the existing -24..+24 dB range. Independent measurements support the reference's normalized Gain mapping of approximately -36..+36 dB; the overlapping range is used for comparisons.

## Control and initialization behavior

Fatness, Color frequency, and Color gain use separate approximately 10 ms smoothers tied to the actual sample rate. Color frequency is smoothed after converting the requested Color to a target frequency. Coefficients update/interpolate in short groups. Output is independently smoothed to tolerate the MPC host's parameter-zero load nudge.

The measured reference has an unusual high-pass initialization transient at its default 44.1 kHz rate. FATSTACK models that response with direct-form-I sections and a 32-sample coefficient ramp in the first active chunk (up to 64 frames). At other measured rates, the reference initializes directly to its normal high-pass coefficients. Activity detection and host block boundaries affect cold starts; a specific 32-frame onset test demonstrates that the reference itself is not universally block invariant during initialization.

Cold and warmed measurements are kept separate. Warm tests process a complete input cycle before recording without resetting. Trimming the first 0.5 seconds is an additional diagnostic; full renders remain the primary comparison.

## Real-time implementation

Shared, read-only lookup tables implement dB conversion, compression power, and the limiter with interpolation. They are created when constructing the plugin. The audio callback allocates no memory, performs no I/O or logging, and uses no locks. Filter design transcendental functions run at control-update boundaries rather than once per audio sample. Desktop factory preset values are cached at construction.

All host parameters and input samples are checked for nonfinite values. Invalid parameters fall back to declared defaults; invalid audio samples become zero. The measured lookup errors are below 4e-8 at the limiter, and sanitizer tests compile and exercise the actual source, including invalid state/control inputs.

## What the tests establish

The [upgrade report](../measurements/model-v2-2026-12-14/upgrade-analysis/REPORT.md) compares actual rebuilt VST3 output with the original baseline using the same reference WAVs. The [spectrum report](../measurements/model-v2-2026-12-14/spectrum/README.md) covers the audible band and extends to 0.49 times the sample rate. Reports include raw errors, silence-separated aggregates, per-case data, and remaining outliers.

Small average level or spectral errors do not establish exact waveform equality. The model is still an approximation: initialization/control scheduling, very low-level idle behavior, finite-precision filters, and residual dynamics differences remain. No non-silence case in the broad suite currently meets the 1e-6 raw maximum-sample-error criterion. No blind-listening or universal perceptual-equivalence claim is made. Cold-start observations describe the offline host's reset sequence; other DAWs and MPC hardware require their own tests.
