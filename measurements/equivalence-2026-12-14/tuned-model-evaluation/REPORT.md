# FATSTACK tuning evaluation

Evaluated 250 reference renders from 25 control settings (including fitting settings, using new probes) at 44.1 kHz.
Reference: locally installed Sausage Fattener, factory normalized Gain = 0.5. Candidate: input Gain = 0 dB and Output = 0 dB. The reference does not expose a gain unit or calibrated dB mapping; these settings are a stated comparison convention, not a demonstrated gain calibration.

## Additional probe results

Values below are means of per-probe errors; lower is better. Intermediate settings and boundary stress tests are reported separately.

| Group | Cases | RMS level error, dB, before → after | Envelope RMSE, dB, before → after | Spectral RMSE, dB, before → after | Weighted feature error reduction |
|---|---:|---:|---:|---:|---:|
| intermediate | 150 | 10.408 → 7.437 | 10.238 → 6.501 | 11.092 → 9.605 | 13.283% |
| boundary | 100 | 7.108 → 5.050 | 6.416 → 4.347 | 8.486 → 6.177 | 27.875% |

## Coefficients

| Coefficient | Baseline | Fitted | Bounds | Bound flag |
|---|---:|---:|---|---|
| attack_ms | 3 | 41.641 | 0.1–100 |  |
| release_ms | 65 | 47.371 | 5–500 |  |
| tone_hz | 1800 | 100.03 | 100–12000 | lower bound |
| threshold_depth | 0.85 | 0.99 | 0–0.99 | upper bound |
| compression | 3 | 3.1918 | 0–30 |  |
| drive | 12 | 60 | 0–60 | upper bound |
| color_strength | 1.6 | 0.78143 | 0–4 |  |

## Method and limits

- This evaluation includes control settings used during fitting, but uses separately generated probes. It is not a holdout of every control setting. Fatness 0/100 are boundary stress tests.
- RMS level error is the absolute whole-render RMS difference in dB. Envelope error uses 1024-sample windows and 512-sample hops. Spectral error uses the same nine frequency bands as the fitting objective.
- Log-feature amplitude floor: 1e-5 (−100 dB relative amplitude). No reference-energy gate is applied; quiet spectral bands also contribute. Window RMS and spectral errors are computed per probe, then averaged equally across probes.
- The weighted feature score reproduces the tuner's mixed log-RMS / half-weighted log-band objective. Its numeric scale is not dB and does not measure a percentage of sonic similarity. Reduction percentages describe only the measured error reduction.
- No gain normalization, latency compensation, or waveform time alignment was applied. Output boundaries exactly match the supplied input probes. Reference-reported latencies are recorded in evaluation.json.
- Fatness 0 is immutable in this model: output equals the input for every fitted coefficient. The reference processes audio at that setting, so this structural mismatch cannot be corrected by tuning these seven coefficients.
- Synthetic probes at one sample rate and one reference Gain setting do not establish equivalence on music, other sample rates, or other Gain settings. No listening-equivalence claim is made.
- Predictions are produced by the float64 Python model and saved as float32 WAVs. They have not automatically replaced or rebuilt the C++ plugin, and no MPC deployment was performed by this evaluation.

Detailed per-case results are in evaluation.json and cases.csv. Predicted WAVs are under baseline/ and tuned/.
