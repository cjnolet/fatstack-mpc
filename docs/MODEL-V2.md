# FATSTACK 0.2 response model

The response model is independently developed from black-box audio measurements. Version 0.2.1 adapts the public BSD-3-Clause fastapprox routines by Paul Mineiro for float gain and power arithmetic; [source attribution and full license](../plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt) accompany both package formats. No proprietary plugin code or firmware was copied. High-pass and peaking-EQ equations use the standard RBJ Audio EQ Cookbook forms; the measured parameters, fitting scripts, and probes are recorded with the results. The MPC SDK is MIT-licensed. The desktop wrapper uses JUCE under its published licensing terms.

## Signal path

1. Two high-pass biquads and approximately +1 dB linear gain. Physical parameters are calibrated at 44.1, 48, and 96 kHz and interpolated between those rates.
2. Constant-bandwidth Color peak: gain `8 * color` dB, bandwidth approximately 1.893 octaves, center frequency `40 + 6680 * fastpow(color, 3.219f)` Hz, with Color normalized to 0..1.
3. Input Gain, included in both audio and the linked detector.
4. Stereo-linked peak envelope and approximately 10:1 compression. The linear threshold target is `10^(-34 * rawFatness / 20)`, then smoothed. The detector runs on the unboosted filtered signal. Attack/release increments are approximately 0.00839442 / 0.000688977 at every sample rate: the measured compressor clock does not scale with host rate. Gain reduction uses adapted float fastapprox power.
5. Makeup relative to the measured +1 dB linear path is `fast_db(makeupDbState) / fast_db(1)`, where the dB target is `1 + 39 * rawFatness`. Threshold and makeup have independent states. The algebraically equivalent settled input-drive/makeup split from 0.2.0 fails during control changes, so 0.2.1 models them explicitly.
6. Soft limiter, followed by the independent Output control. With ceiling `C = 0.9885520935058594`, normalized knee `k` is a separate float FMA/snap state targeting `0.9f + 0.1f*Color`. Knee start is `T=C*k` and span `S=C-T`. Below T the signal is unchanged; above it the output magnitude is `T + S*tanh((abs(x)-T)/S)`. At `k=1`, the result is hard clipped at C. Version 0.2.3 corrects the old fixed-width limiter.

The total uncompressed drive is approximately 39 dB across Fatness's range. Gain remains an input control with the existing -24..+24 dB range. Independent measurements support the reference's normalized Gain mapping of approximately -36..+36 dB; the overlapping range is used for comparisons.

## Control and initialization behavior

Fatness makeup uses a float dB-state smoother, `next = fma(decay, state - target, target)`, snapping to the target when a step no longer changes the state. The recovered decay bits at 44.1/48/96 kHz are `0x3f7f6b80` / `0x3f7f77c0` / `0x3f7fbc00`; unmeasured rates use the nominal 10 ms decay. The linear threshold and separate Color frequency/gain states use that float FMA/snap recurrence with the same recovered decay. Version 0.2.2 also uses the recovered float FMA/snap state and public fastapprox dB conversion for Input Gain, independently from Fatness makeup and threshold. Gain is applied after the filters and before both audio and the linked detector. Independent Gain-step measurements reject placing it before the filters, outside the envelope follower, or combining its targets with Fatness. The Color recurrence is consistent with the public smoothing pattern but does not resolve the remaining coefficient errors. Color frequency is smoothed after converting the requested Color to a target frequency. Coefficients update/interpolate in short groups. Output is independently smoothed to tolerate the MPC host's parameter-zero load nudge.

The measured reference has an unusual high-pass initialization transient at its default 44.1 kHz rate. FATSTACK models that response with direct-form-I sections and a 32-sample coefficient ramp in the first active chunk (up to 64 frames). At other measured rates, the reference initializes directly to its normal high-pass coefficients. Activity detection and host block boundaries affect cold starts; a specific 32-frame onset test demonstrates that the reference itself is not universally block invariant during initialization.

Cold and warmed measurements are kept separate. Warm tests process a complete input cycle before recording without resetting. Trimming the first 0.5 seconds is an additional diagnostic; full renders remain the primary comparison.

## Real-time implementation

Shared, read-only lookup tables implement Input Gain dB conversion and the limiter with interpolation. Adapted fastapprox routines implement Fatness gain/power math with explicit float operation order and `fma`; global fast-math is disabled to preserve finite-value guards. They are created when constructing the plugin. The audio callback allocates no memory, performs no I/O or logging, and uses no locks. Filter design transcendental functions run at control-update boundaries rather than once per audio sample. Desktop factory preset values are cached at construction.

All host parameters and input samples are checked for nonfinite values. Invalid parameters fall back to declared defaults; invalid audio samples become zero. The measured lookup errors are below 4e-8 at the limiter, and sanitizer tests compile and exercise the actual source, including invalid state/control inputs.

## What the tests establish

The [latest upgrade report](../measurements/sample-accuracy-2026-12-15/upgrade-analysis/REPORT.md) compares actual rebuilt VST3 output with the original baseline using the same reference WAVs. The [spectrum report](../measurements/model-v2-2026-12-14/spectrum/README.md) covers the audible band and extends to 0.49 times the sample rate. Reports include raw errors, silence-separated aggregates, per-case data, and remaining outliers.

Small average level or spectral errors do not establish exact waveform equality. The model is still an approximation: initialization/control scheduling, very low-level idle behavior, finite-precision filters, and residual dynamics differences remain. No non-silence case in the broad suite currently meets the 1e-6 raw maximum-sample-error criterion. No blind-listening or universal perceptual-equivalence claim is made. Cold-start observations describe the offline host's reset sequence; other DAWs and MPC hardware require their own tests.
