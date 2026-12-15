# Warm full-spectrum v0.2.6 regression

Frozen actual VST3 warm regression, existing probes/reference/v025; no fitting, alignment, trimming or gain correction.

Across all 81 complete warmed recordings, mean case RMS falls from 8.8224702e-05 to 4.570480924e-06 FS. All 81 RMS errors improve; 45/81 pass the 1e-6 raw sample tolerance (previously 15/81). These existing warm probes are diagnostics, separate from fresh cold/automation validation.

| Rate | Raw maximum v025 → v026 | Mean case RMS v025 → v026 | RMS improved/regressed/equal | Pass ≤1e-6 v025 → v026 |
|---|---:|---:|---:|---:|
| 44100 | 0.001662194729 → 6.568431854e-05 | 4.183952932e-05 → 1.216123944e-06 | 27/0/0 | 6 → 16 |
| 48000 | 0.001723706722 → 0.0001279711723 | 5.529615538e-05 → 1.880016625e-06 | 27/0/0 | 6 → 15 |
| 96000 | 0.009047746658 → 0.0008439924568 | 0.0001675384213 → 1.06153022e-05 | 27/0/0 | 3 → 14 |

| Rate / region | Mean absolute level error dB v025 → v026 | Median relative residual MSE dB v025 → v026 | Residual power improved/regressed/equal |
|---|---:|---:|---:|
| 44100 / audible | 0.000143791722 → 2.13661019e-05 | -76.08431 → -102.7808 | 27/0/0 |
| 44100 / ultrasonic | 0.000215850004 → 5.60120675e-06 | -90.30483 → -123.1681 | 27/0/0 |
| 44100 / near-nyquist | 0.000215463087 → 5.40386411e-06 | -90.31315 → -123.2299 | 27/0/0 |
| 48000 / audible | 8.10097619e-05 → 1.53076668e-05 | -73.87233 → -103.5528 | 27/0/0 |
| 48000 / ultrasonic | 4.8668897e-05 → 2.45422304e-06 | -103.3637 → -127.871 | 27/0/0 |
| 48000 / near-nyquist | 5.01427753e-05 → 3.52227499e-06 | -103.3067 → -126.4611 | 27/0/0 |
| 96000 / audible | 0.000355050855 → 2.49232442e-05 | -64.25432 → -101.3425 | 27/0/0 |
| 96000 / ultrasonic | 1.44603679e-05 → 1.42334989e-06 | -113.3156 → -118.1829 | 27/0/0 |
| 96000 / near-nyquist | 1.34828544e-05 → 1.83882406e-06 | -114.6582 → -131.3196 | 27/0/0 |

All 81 complete recordings and all raw regressions/pass counts are retained in comparison.json. All detailed and aggregate band comparisons are in bands-comparison.csv; fine logarithmic cells are in spectra-comparison.csv. Every strict level, spectral residual and raw regression remains counted. Band summaries have no pass criterion. Low-reference bands below -120 dBFS are flagged and excluded only from level summaries; their metrics remain present.

White noise reaches Nyquist; quiet/moderate logarithmic chirps cover 20 Hz through .49 Fs. Nine Fatness/Color pairs at each of 44.1/48/96 kHz give 81 cases. Source/reference levels and every recorded sample position are preserved. The unchanged tool uses 32768-sample overlapping Welch Hann windows with boundary zero extension for full sample coverage. Welch power and level agreement do not establish waveform identity.

This is an existing-probe warm diagnostic with one complete input warmup cycle, distinct from complete cold-start and fresh idle/reentry validation. No new model selection, fitting, production edit, installation or device action occurred. Inputs are explicit symlinks to frozen data; original reference/v025 recordings and v5 reports were read only.

run-freeze-before.json pins the source, both actual plugin binaries, host, tool, input/reference/v025 recordings and original v5 analyses before rendering. run-freeze-after.json verifies those dependencies remain unchanged and hashes new evidence. Reproduce in a fresh destination with this run.py or the unchanged tools/spectrum_validation.py render/analyze subcommands.
