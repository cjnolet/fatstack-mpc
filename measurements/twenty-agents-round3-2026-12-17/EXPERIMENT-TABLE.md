# Third twenty-agent results

Counts include tiny numerical differences and do not measure audibility. Selection screening is separate from fresh validation. All original failures remain retained.

| Agent / tested mechanism | Records | RMS better / worse | Peak worse | Peak passes H0 → H1 | Disposition |
|---|---:|---:|---:|---:|---|
| [01 Color sleep clock](01-color-sleep-clock/REPORT.md) | 159 | 5 / 10 | 0 | 53 → 53 | Reject both screens |
| [02 Knob-before-Hz smoothing](02-color-knob-smoothing/REPORT.md) | 159 | 7 / 70 | 56 | 53 → 53 | Reject both screens |
| [03 Headroom knee coordinate](03-knee-headroom/REPORT.md) | 159 | 23 / 32 | 0 | 53 → 53 | Reject both screens |
| [04 Fused canonical DF2 Color](04-color-df2/REPORT.md) | 159 | 37 / 104 | 51 | 53 → 53 | Reject both screens |
| [05 Shared-direction channel envelopes](05-perchannel-envelope/REPORT.md) | 159 | 0 / 81 | 76 | 53 → 53 | Reject both screens |
| [06 Attenuation-domain smoothing](06-attenuation-smoothing/REPORT.md) | 159 | 1 / 119 | 118 | 53 → 32 | Reject both screens |
| [07 6dB compressor knee](07-compressor-softknee/REPORT.md) | 159 | 1 / 93 | 91 | 53 → 49 | Reject both screens |
| [08 Hermite limiter knee](08-hermite-limiter/REPORT.md) | 159 | 0 / 114 | 106 | 53 → 31 | Reject both screens |
| [09 Log-rate HP interpolation](09-lograte-hp/REPORT.md) | 175 | 4 / 0 | 0 | 61 → 61 | Selection passed; fresh35 failed |
| [10 Fastapprox off-rate control decay](10-offrate-decay/REPORT.md) | 175 | 3 / 1 | 0 | 61 → 61 | Engineering selection passed; fresh20 failed |
| [11 Coupled rotation Color](11-coupled-rotation/REPORT.md) | 159 | 6 / 71 | 51 | 53 → 53 | Reject both screens |
| [12 Pole/zero coefficient ramp](12-polezero-ramp/REPORT.md) | 159 | 23 / 54 | 19 | 53 → 53 | Reject both screens |
| [13 Two-tap detector averaging](13-detector-delay/REPORT.md) | 159 | 1 / 80 | 70 | 53 → 53 | Reject both screens |
| [14 Two-stage release](14-two-stage-release/REPORT.md) | 159 | 0 / 81 | 81 | 53 → 53 | Reject both screens |
| [15 Threshold dB smoothing](15-threshold-db/REPORT.md) | 159 | 7 / 64 | 63 | 53 → 53 | Reject both screens |
| [16 Makeup amplitude smoothing](16-makeup-amplitude/REPORT.md) | 159 | 0 / 82 | 73 | 53 → 50 | Reject both screens |
| [17 Float feedback coefficients](17-feedback-coeff-float/REPORT.md) | 159 | 39 / 102 | 104 | 53 → 18 | Reject both screens |
| [18 Float feedforward coefficients](18-feedforward-coeff-float/REPORT.md) | 159 | 41 / 100 | 107 | 53 → 18 | Reject both screens |
| [19 Prewarped band-edge Color](19-bandedge-color/REPORT.md) | 159 | 29 / 111 | 53 | 53 → 53 | Reject both screens |
| [20 Spectral error diagnostic](20-error-localization/REPORT.md) | 159 | 0 / 0 | 0 | 53 → 53 | Diagnostic; unchanged native source |
