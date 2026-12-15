# Sample-rate clocks of control smoothing

Measured at48/96kHz with tiny float32 stereo impulses, first at sample32/64/128 and an opposite impulse0.5seconds later. Amplitude0.0001 avoids compression and clipping. Each input file lasts exactly one second. The same signal is present in both channels.

## Fatness

Divide first-sample F50/C0 output by F0/C0 output to remove the linear filter path, convert the ratio to dB, and divide by19.5dB to infer the fraction of the eventual normalized Fatness setting.

At48kHz the inferred time constant is480.36–480.48samples, approximately10.009ms. At96kHz it is962.98–963.07samples, approximately10.031ms. This decisively matches actual-rate10ms smoothing rather than a fixed441-sample clock.

See `gain-rate-fit.json`.

## Color

Divide first-sample F0/C100 output by F0/C0 output to isolate the Color filter's b0 coefficient. At96kHz onsets64/128, the measured values are1.00128949/1.00449526. Separate frequency/gain smoothers using the actual sample rate predict1.00129894/1.00452617; a fixed44.1kHz clock predicts1.00534146/1.01747416 and is inconsistent.

See `color-rate-fit.json`.

Thus Fatness and Color control smoothers use the requested sample rate. This does not determine the compressor detector's clock, which was measured independently and can behave differently. Small differences from exactly10ms are retained rather than asserted to be numerical equality.
