# Warm full-spectrum v0.2.5 regression

Frozen actual VST3 warm regression, existing probes/reference/v024; no fitting, alignment, trimming or gain correction.

Across 81 cases, mean raw RMS changes from 8.822462692e-5 to 8.822470200e-5
FS. RMS improves in 41 and regresses in 40; raw maximum improves in 21,
regresses in 14 and ties in 46. Both versions pass 15/81 cases at 1e-6.
The worst case remains 96 kHz F100/C50 moderate chirp, increasing from
.009047687054 to .009047746658 FS. This suite shows no material settled
improvement and does not establish sample accuracy.

The largest direct v025-minus-v024 output change is 5.960464478e-8 FS. The
largest float distance is five ULP on tiny 44.1 kHz quiet-chirp samples, so the
one-ULP bound observed on a different reused cohort does not apply here.
Per-recording output changes and ULP distances remain in comparison.json.

The actual v0.2.5 VST3 executable is SHA256
`732684206d48ebe813ffb4038ef2d2bca128460fbcb8c9f85c3cd86ac3ad8536`;
production source remains
`6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee`.

| Rate | Raw maximum v024 → v025 | Mean case RMS v024 → v025 | RMS improved/regressed/equal | Pass ≤1e-6 v024 → v025 |
|---|---:|---:|---:|---:|
| 44100 | 0.001662254333 → 0.001662194729 | 4.183924455e-05 → 4.183952932e-05 | 17/10/0 | 6 → 6 |
| 48000 | 0.001723766327 → 0.001723706722 | 5.529669585e-05 → 5.529615538e-05 | 18/9/0 | 6 → 6 |
| 96000 | 0.009047687054 → 0.009047746658 | 0.0001675379403 → 0.0001675384213 | 6/21/0 | 3 → 3 |

| Rate / region | Mean absolute level error dB v024 → v025 | Median relative residual MSE dB v024 → v025 | Residual power improved/regressed/equal |
|---|---:|---:|---:|
| 44100 / audible | 0.000143864399 → 0.000143791722 | -76.08441 → -76.08431 | 17/10/0 |
| 44100 / ultrasonic | 0.000216199418 → 0.000215850004 | -90.29319 → -90.30483 | 25/2/0 |
| 44100 / near-nyquist | 0.000215813281 → 0.000215463087 | -90.30137 → -90.31315 | 25/2/0 |
| 48000 / audible | 8.11488011e-05 → 8.10097619e-05 | -73.87223 → -73.87233 | 18/9/0 |
| 48000 / ultrasonic | 4.8388633e-05 → 4.8668897e-05 | -103.4164 → -103.3637 | 4/23/0 |
| 48000 / near-nyquist | 4.99212009e-05 → 5.01427753e-05 | -103.3575 → -103.3067 | 5/22/0 |
| 96000 / audible | 0.000354832095 → 0.000355050855 | -64.2544 → -64.25432 | 6/21/0 |
| 96000 / ultrasonic | 1.4242886e-05 → 1.44603679e-05 | -113.3752 → -113.3156 | 5/22/0 |
| 96000 / near-nyquist | 1.32990821e-05 → 1.34828544e-05 | -114.7475 → -114.6582 | 5/22/0 |

All 81 complete recordings and all raw regressions/pass counts are retained in comparison.json. All detailed and aggregate band comparisons are in bands-comparison.csv; fine logarithmic cells are in spectra-comparison.csv. Every strict level, spectral residual and raw regression remains counted. Band summaries have no pass criterion. Low-reference bands below -120 dBFS are flagged and excluded only from level summaries; their metrics remain present.

White noise reaches Nyquist; quiet/moderate logarithmic chirps cover 20 Hz through .49 Fs. Nine Fatness/Color pairs at each of 44.1/48/96 kHz give 81 cases. Source/reference levels and every recorded sample position are preserved. The unchanged tool uses 32768-sample overlapping Welch Hann windows with boundary zero extension for full sample coverage. Welch power and level agreement do not establish waveform identity.

This is an existing-probe warm diagnostic with one complete input warmup cycle, distinct from complete cold-start and fresh idle/reentry validation. No new model selection, fitting, production edit, installation or device action occurred. Inputs are explicit symlinks to frozen data; original reference/v024 recordings and v4 reports were read only.

run-freeze-before.json pins the source, both actual plugin binaries, host, tool, input/reference/v024 recordings and original v4 analyses before rendering. run-freeze-after.json verifies those dependencies remain unchanged and hashes new evidence. finalize.py checks the completed run and records final report/log hashes in provenance.json after the runner exits. Reproduce in a fresh destination with run.py followed by finalize.py, or the unchanged tools/spectrum_validation.py render/analyze subcommands.
