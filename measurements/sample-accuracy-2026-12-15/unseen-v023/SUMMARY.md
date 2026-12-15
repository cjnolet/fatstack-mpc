# Frozen unseen v0.2.3 validation

New seed2026121503; 48 reference pairs per candidate:36 audio and12 named-zero. All inputs and plans were frozen before rendering. No alignment, level fit, or model changes. Absolute sample tolerance1e-6.

| Candidate | Kind | Pass / pairs | Max sample error | Mean RMS error | Median relative RMS dB |
|---|---|---:|---:|---:|---:|
| v022 | audio | 0 / 36 | 0.0507795811 | 0.00218394967 | -47.058 |
| v022 | silence | 12 / 12 | 1.00000005e-18 | 1.00000005e-18 | 0.000 |
| v023 | audio | 0 / 36 | 0.0524890423 | 0.000764874488 | -59.521 |
| v023 | silence | 12 / 12 | 1.00000005e-18 | 1.00000005e-18 | 0.000 |

v0.2.3 improves RMS in29/36 audio cases and maximum error in23/36.

Every failing pair, its raw metrics, sample count above tolerance, worst sample position, and output hashes are recorded in `report.json`. Failures remain failures even when the newer version improves the error. Relative dB is null for exact-zero comparisons.

Signals cover20Hz through.49Fs with random-phase fullband, sparse multiband, and alternating stereo keys. Static Colors.19/.63/.92 and combined odd-frame Fatness/Color/Gain changes are new. Source manifests, plugin bundles, host, script, plans, inputs, and outputs have SHA256 records.
