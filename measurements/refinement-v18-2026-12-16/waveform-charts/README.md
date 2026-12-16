# Complete accepted-core waveform comparisons

These four examples compare accepted FATSTACK raw/Desktop0.2.9 against Sausage Fattener1.4.1.0, using original cached recordings whose identity to the accepted native core is verified. They do not show the rejected V18 candidate. Input is a synthetic benchmark, not real music. All frames, silent prefixes and tails remain included in primary stereo metrics; no shift, alignment, gain fit, normalization, compensation or waveform correction is applied.

- [Static96k: Fatness50%, Color25%, Gain0dB](figures/static-lowcolor-96k.svg): a known weak condition without automation or endpoint Gain.
- [Rapid44.1k multi-control automation](figures/rapid-automation-44k.svg): post-hoc worst complete peak/RMS among930 cases, including a long silent prefix and abrupt endpoint changes.
- [High-drive96k: Fatness100%, Color25%, Gain+36dB](figures/highgain-stress-96k.svg): deliberately extreme Gain.
- [Centered48k: Fatness50%, Color50%, Gain0dB](figures/centered-controls-48k.svg): chosen by ordinary control coordinates, not by error rank.

Teal is reference, dashed purple FATSTACK. Top plots use the same FS scale for both outputs; the red-brown difference is FATSTACK−reference. Middle axes use explicit own-scale magnification, not modified samples. In the centered case the residual axis is magnified about11206×; that plot must not be read as a large full-scale error. All source frames contribute to1024 min/max bins per record; all extrema survive, rather than dropping every nth sample. Bottom plots retain exact sample positions in the declared50ms worst-RMS and256-sample peak zooms.

A peak residual timestamp is not a latency estimate. These examples do not establish real-music audibility, nor does a close display prove sample identity. [The complete receipt](CHARTS-COMPLETE.json) keeps full metrics, file/payload hashes, levels, windows, witnesses, scales and every image/PDF hash. [The independent review](../waveform-display-review/REVIEW.md) verifies every four-case PCM metric and exported envelope bound.

Local PNGs and `FATSTACK-waveform-comparisons.pdf` offer previews and a4-page export. They remain local and hash-bound; SVGs and generation sources are retained. Raw source recordings remain at their original absolute paths in the receipt. The accepted core and installed MPC are unchanged.
