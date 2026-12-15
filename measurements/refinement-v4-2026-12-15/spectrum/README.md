# Warm full-spectrum validation

Actual frozen v023 and v024 plugins, same reference recordings, one full warmup cycle. All full-recording sample positions/levels retained, no alignment or gain normalization. Existing spectrum probes are regression data, not unseen model validation. Welch band power/MSE summaries supplement raw sample max/RMS and do not establish identity.

| Rate | Raw max v023 → v024 | Mean case RMS v023 → v024 | RMS improved/worse/equal | Pass ≤1e-6 v023 → v024 |
|---|---:|---:|---:|---:|
| 44100 | 0.001682162 → 0.001662254 | 4.234548e-05 → 4.183924e-05 | 19/8/0 | 6 → 6 |
| 48000 | 0.001723766 → 0.001723766 | 5.536863e-05 → 5.52967e-05 | 6/0/21 | 6 → 6 |
| 96000 | 0.009025991 → 0.009047687 | 0.0001675388 → 0.0001675379 | 3/3/21 | 3 → 3 |

| Rate/region | Mean absolute band level error dB v023 → v024 | Median relative residual MSE dB v023 → v024 | Residual power improved/worse/equal |
|---|---:|---:|---:|
| 44100 / audible | 0.000138035 → 0.0001438644 | -76.0591 → -76.0844 | 19/8/0 |
| 44100 / ultrasonic | 0.000263519 → 0.0002161994 | -90.2935 → -90.2932 | 19/8/0 |
| 44100 / near-nyquist | 0.000261328 → 0.0002158133 | -90.3015 → -90.3014 | 18/9/0 |
| 48000 / audible | 8.995069e-05 → 8.11488e-05 | -73.8722 → -73.8722 | 6/0/21 |
| 48000 / ultrasonic | 7.128902e-05 → 4.838863e-05 | -103.4164 → -103.4164 | 6/0/21 |
| 48000 / near-nyquist | 8.649035e-05 → 4.99212e-05 | -103.3575 → -103.3575 | 6/0/21 |
| 96000 / audible | 0.0003462403 → 0.0003548321 | -64.2544 → -64.2544 | 3/3/21 |
| 96000 / ultrasonic | 2.523868e-05 → 1.424289e-05 | -113.3752 → -113.3752 | 6/0/21 |
| 96000 / near-nyquist | 2.766028e-05 → 1.329908e-05 | -114.7475 → -114.7475 | 6/0/21 |

All 81 cases and every regression remain in comparison.json. Detailed octave-like bands are in bands-comparison.csv; each role/rate folder also retains its original bands.csv and 96 logarithmic-cell spectra.csv.

The white-noise input reaches Nyquist; chirps cover20Hz through.49Fs. PSD summaries use32768-sample overlapping Hann windows with zero extension only for boundary coverage. Low-reference bands below−120dBFS are flagged and excluded from level summaries; their raw measurements remain in the per-role reports. The raw complete-waveform sample metrics have no such exclusion.

Warmup suppresses cold-start behavior; this is a settled diagnostic and supplements the full cold-start release/unseen suites. Band power matching does not establish waveform equality. Equal means exact equality of the reported metric, not sample-identical output. No source/model fitting or production edits were performed.

Reproduce renders/analyses with tools/spectrum_validation.py using labels v023/v024 and the frozen dist/0.2.3 and dist/0.2.4 bundles; reproduce this summary with spectrum/summarize.py from the SDK Python environment.
