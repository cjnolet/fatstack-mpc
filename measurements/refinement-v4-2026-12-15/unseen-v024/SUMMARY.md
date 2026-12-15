# Frozen unseen v0.2.4 validation

New seed 2026121512; 48 reference pairs per candidate: 36 audio and 12 named-zero. All inputs and plans were frozen before rendering. No alignment, level fit, or model changes. Absolute sample tolerance 1e-6.

| Candidate | Kind | Pass / pairs | Max sample error | Mean RMS error | Median relative RMS dB |
|---|---|---:|---:|---:|---:|
| v023 | audio | 0 / 36 | 0.0296720266 | 0.00053948927 | -61.303 |
| v023 | silence | 12 / 12 | 1.00000005e-18 | 1.00000005e-18 | 0.000 |
| v024 | audio | 0 / 36 | 0.0223532915 | 0.000514074822 | -61.842 |
| v024 | silence | 12 / 12 | 1.00000005e-18 | 1.00000005e-18 | 0.000 |

v0.2.4 improves RMS in 21/36 audio cases and maximum error in 21/36.

Every failing pair, its raw metrics, sample count above tolerance, worst sample position, and output hashes are recorded in `report.json`. Failures remain failures even when the newer version improves the error. Relative dB is null for exact-zero comparisons.

Signals cover 20 Hz through .49 Fs with new tilted random phases, sparse pulse bands, and offset stereo keys. Static Colors .17/.58/.87 and combined odd-frame Fatness/Color/Gain changes with Gain ±11 dB are new. Source manifests, plugin bundles, host, script, plans, inputs, and outputs have SHA256 records.

Per-rate audio results (all failures retained):

| Rate | Candidate | Pass / pairs | Max sample error | Mean RMS error | RMS improved | Max improved |
|---|---|---:|---:|---:|---:|---:|
| 44100 | v023 | 0 / 12 | 0.0296720266 | 0.000854781367 | 10 / 12 | 11 / 12 |
| 44100 | v024 | 0 / 12 | 0.0223532915 | 0.000778672574 | 10 / 12 | 11 / 12 |
| 48000 | v023 | 0 / 12 | 0.00390760275 | 0.00017421206 | 8 / 12 | 7 / 12 |
| 48000 | v024 | 0 / 12 | 0.00390760275 | 0.000174057243 | 8 / 12 | 7 / 12 |
| 96000 | v023 | 0 / 12 | 0.0213946104 | 0.000589474383 | 3 / 12 | 3 / 12 |
| 96000 | v024 | 0 / 12 | 0.0213946104 | 0.000589494651 | 3 / 12 | 3 / 12 |
