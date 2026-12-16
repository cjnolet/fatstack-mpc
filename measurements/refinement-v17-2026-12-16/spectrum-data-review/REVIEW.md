# Spectrum chart review

The retained-data and chart-export audits pass. No numerical, polarity or label
blocker was found. All 27,648 exported product comparisons and all 72 setting
summaries were independently checked against the frozen V14 tables and complete
raw scores, without importing or running chart code.

Signed magnitude error is FATSTACK minus reference. Circular phase errors also
match exactly to the exported source-phase calculation; independent complex
division agrees within 4.602e-14 degrees of numerical roundoff. Global maxima
are 0.25798239925455135 dB and 1.5161202522170711 degrees. Every setting's complete
stereo peak/RMS error and exactness flag match the retained raw-score JSON.

All measured bins, both periods, both levels, both histories and all six Colors
are retained. Plots show channel0; exports retain both channels. All 400 original
stationarity failures remain represented, producing 104 marked any-product
frequency/setting cells for displayed channel0. A stationarity cross indicates
measured late-period variation, not an undefined response. No response bin is
undefined. The full-chain Y/X and secondary Color/C0 views are labeled distinctly.

The original chart bundle is preserved. Root identified its footer overlap and
created a separate readable bundle. Independent source normalization confirms
only output routing and two grid-layout values changed. Both CSV exports are
byte-identical; source pins, settings, axes, failure flags and maxima are
identical. All 28 readable figure hashes and the 14-page PDF hash were verified.
Root reports visually confirming the final footer is clear; this reviewer
verified source/numerics/artifact integrity rather than pixel layout.

These are post-hoc charts of the existing V14 Color probes, not fresh validation,
a DSP improvement, a full parameter-space comparison or proof of sonic identity.
No original table, waveform, model, chart source/output, production file, device
or active V18 work was changed by this review. See the two audit JSON receipts
and `SOURCE-PINS.json` for exact hashes and scope.
