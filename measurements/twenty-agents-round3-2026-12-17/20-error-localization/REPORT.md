# Full-record error localization: diagnostic only

Unchanged c655 H0 and H1 were freshly compiled and rendered over all 159 known records with `shared/runner_store.py`. All 159 H0 goldens reproduce exactly; all 159 H1 outputs equal H0 word for word. Full raw peak passes remain 53/159, RMS/peak improvements 0, regressions 0, lost passes 0, all finite. The meaningful-improvement engineering screen fails (0 qualifying records); no DSP improvement, promotion, audibility or private-coefficient claim is made.

For these complete recordings, pooled error energy is 75.07% phase contribution and 24.93% magnitude contribution. On benchmark27 it is 94.58% phase;74.82% of benchmark error energy lies 40–300Hz. Across all 159,81.03% lies below100Hz. These descriptive fractions depend on this corpus, input spectrum, record length and controls, and do not identify a stage or correction. A phase contribution is a complex-output discrepancy, not evidence of transport delay.

Prior scope reviewed: round1/round2 experiment tables, reference policy, v5/color endpoint effective biquad fits, v8/dense-lf measured transfer identification, and v22/color-raw-six-spectrum-diagnostic driven-line/two-period analysis. This study fits nothing: it accounts for every full-record FFT bin of existing current-model/reference outputs, including startup, automation, silence and tails. No reserved data, fresh09/10, reference recapture, gain adjustment, window, alignment, lag search or trimming is used.

## Frozen protocol and arithmetic

`run.py` and `PROTOCOL.json` were hashed in `OUTER-FROZEN-BEFORE.json` before native compilation/output. The runner independently freezes itself, source, bridge, public SDK headers, records, reference/input/golden bytes in `trial/FROZEN-BEFORE.json`. Actual strict clang++ commands, library hashes and logs are under `trial/BUILD.json` and `trial/build/{H0,H1}/compile.log`. `trial/H1.patch` is empty and both sources have SHA256 `c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6`.

Full float64 stereo rFFT uses no window and no padding. For each channel/bin: magnitude energy=(|Y|−|R|)² and signed phase energy=2(|Y||R|−Re(Y·conj(R))). DC and even-length Nyquist weights are1, other one-sided bins2; division by N²×channels makes sums mean-square FS. All bins enter exactly one left-closed/right-open band, with the final Nyquist edge closed. Floating rfftfreq endpoints are clamped to mathematical Nyquist. Cohort figures pool by full stereo sample count; they are not equal-record averages.

Finite arithmetic produces tiny negative phase terms; signed totals, negative counts/energy and clipped descriptive totals are all retained in `ANALYSIS.json`. No negative amount is silently discarded from closure reporting. Total negative phase bin/channel count is482253; sample-weighted signed negative energy is-7.744003e-19 FS². Largest absolute signed decomposition closure error is4.782316e-17 FS²; clipped closure is4.544511e-17 FS². Largest abs FFT(Y)−FFT(R) Parseval discrepancy versus raw MSE is3.252607e-19 FS²; direct FFT(y−ref) discrepancy is3.252607e-19 FS².

Original diagnostic attempt stopped at index 3 on an excessively tight relative-to-tiny-residual Parseval assertion. Its frozen script/log remain. The separately frozen continuation preserved that failed check and added direct residual FFT accounting; 40/159 records fail that original relative check. It then stopped at index 147 because a computed Nyquist frequency exceeded its mathematical endpoint by rounding. Separately frozen `analyze_v2.py` clamps that endpoint to implement the already-declared closed last band; all 159 now complete. `ANALYSIS-CONTINUATION-FROZEN-BEFORE.json`, `ANALYSIS-V2-FROZEN-BEFORE.json`, original scripts and all logs preserve both diagnostic failures. Neither failure changes native outputs or primary scores.

## Pooled results

Bands are 0–40,40–100,100–300,300–1000,1000–3000,3000–10000,10000–Nyquist Hz; percentages below use direct residual energy.

| Cohort | Raw pooled RMS FS | Phase % | 0–40 % | 40–100 % | 100–300 % | 300–1k % | 1–3k % | 3–10k % | 10k–Nyq % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all 159 | 3.721273e-03 | 75.07 | 19.33 | 61.71 | 12.41 | 5.26 | 0.82 | 0.27 | 0.19 |
| main114 | 3.897429e-03 | 69.82 | 24.48 | 68.17 | 5.76 | 1.15 | 0.11 | 0.15 | 0.18 |
| benchmark27 | 3.331327e-03 | 94.58 | 0.18 | 37.65 | 37.17 | 20.58 | 3.45 | 0.73 | 0.24 |
| shortwake18 | 1.878733e-06 | 48.52 | 2.67 | 5.90 | 5.42 | 7.75 | 14.17 | 28.22 | 35.88 |

## Benchmark27 complete raw table

Fatness/Color below are public percentages; each row is a complete stereo recording. Band percentages describe residual energy, not output spectrum. Full exact metrics and signed/clipped closure are indexed in `ANALYSIS.json`; runner primary results remain in `trial/RESULTS.json`.

| Rate | F | C | Raw RMS FS | Raw peak FS | Phase % | 0–40 % | 40–100 % | 100–300 % | 300–1k % | 1–3k % | 3–10k % | 10k–Nyq % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 44100 | 0 | 0 | 1.08315e-08 | 5.96046e-08 | 50.70 | 0.20 | 0.27 | 0.97 | 3.14 | 8.86 | 31.80 | 54.75 |
| 44100 | 0 | 25 | 4.77442e-05 | 1.28654e-03 | 46.93 | 6.14 | 36.62 | 56.92 | 0.30 | 0.01 | 0.01 | 0.00 |
| 44100 | 0 | 100 | 1.64829e-06 | 1.55270e-05 | 25.92 | 0.03 | 2.49 | 2.80 | 0.59 | 1.33 | 80.52 | 12.24 |
| 44100 | 50 | 0 | 1.27018e-06 | 3.51667e-05 | 47.42 | 3.86 | 3.15 | 3.21 | 5.19 | 8.26 | 27.71 | 48.63 |
| 44100 | 50 | 25 | 7.70377e-05 | 3.13047e-03 | 75.86 | 17.94 | 44.74 | 29.39 | 5.59 | 1.17 | 0.51 | 0.67 |
| 44100 | 50 | 100 | 2.59170e-06 | 6.41942e-05 | 50.13 | 0.87 | 0.82 | 1.29 | 2.79 | 5.68 | 45.09 | 43.45 |
| 44100 | 100 | 0 | 9.08699e-07 | 5.83529e-05 | 49.74 | 9.50 | 18.00 | 11.59 | 4.99 | 5.61 | 18.41 | 31.90 |
| 44100 | 100 | 25 | 1.45232e-04 | 1.30759e-02 | 59.94 | 8.80 | 28.67 | 46.60 | 12.66 | 1.72 | 0.53 | 1.00 |
| 44100 | 100 | 100 | 3.46773e-06 | 1.06268e-04 | 49.74 | 0.73 | 1.63 | 1.67 | 2.72 | 6.72 | 39.49 | 47.06 |
| 48000 | 0 | 0 | 1.08548e-08 | 5.96046e-08 | 51.39 | 0.17 | 0.26 | 0.88 | 2.91 | 8.47 | 29.02 | 58.28 |
| 48000 | 0 | 25 | 8.77049e-05 | 4.50492e-04 | 25.60 | 0.17 | 63.68 | 36.13 | 0.02 | 0.00 | 0.00 | 0.00 |
| 48000 | 0 | 100 | 1.51145e-06 | 1.20997e-05 | 31.14 | 0.01 | 0.25 | 0.30 | 0.17 | 1.29 | 84.50 | 13.49 |
| 48000 | 50 | 0 | 1.22075e-06 | 2.01464e-05 | 46.79 | 0.21 | 0.49 | 1.95 | 5.12 | 8.37 | 27.88 | 55.98 |
| 48000 | 50 | 25 | 7.52262e-05 | 8.38280e-04 | 91.82 | 0.82 | 13.28 | 58.28 | 22.12 | 2.93 | 1.16 | 1.41 |
| 48000 | 50 | 100 | 2.70188e-06 | 5.07236e-05 | 49.98 | 0.08 | 0.21 | 0.77 | 2.37 | 6.75 | 44.50 | 45.31 |
| 48000 | 100 | 0 | 6.90229e-07 | 1.99676e-05 | 49.26 | 0.18 | 0.28 | 0.92 | 3.85 | 8.76 | 28.77 | 57.23 |
| 48000 | 100 | 25 | 1.00212e-04 | 1.35273e-03 | 88.54 | 2.10 | 11.98 | 38.81 | 37.72 | 4.43 | 2.69 | 2.28 |
| 48000 | 100 | 100 | 3.50241e-06 | 7.30455e-05 | 49.43 | 0.10 | 0.20 | 0.67 | 2.29 | 7.32 | 40.09 | 49.32 |
| 96000 | 0 | 0 | 1.07976e-08 | 5.96046e-08 | 51.47 | 0.08 | 0.13 | 0.39 | 1.44 | 4.14 | 14.65 | 79.16 |
| 96000 | 0 | 25 | 5.21920e-03 | 2.67017e-02 | 81.82 | 0.03 | 65.41 | 34.56 | 0.00 | 0.00 | 0.00 | 0.00 |
| 96000 | 0 | 100 | 1.57416e-06 | 1.29044e-05 | 24.09 | 0.01 | 15.96 | 16.87 | 0.33 | 1.96 | 56.08 | 8.79 |
| 96000 | 50 | 0 | 1.23160e-06 | 2.03848e-05 | 46.77 | 0.10 | 0.36 | 1.57 | 3.66 | 4.26 | 13.92 | 76.12 |
| 96000 | 50 | 25 | 7.93755e-03 | 5.98741e-02 | 97.70 | 0.06 | 42.76 | 40.96 | 13.29 | 2.43 | 0.31 | 0.18 |
| 96000 | 50 | 100 | 2.91683e-06 | 5.09024e-05 | 48.05 | 0.06 | 0.15 | 0.63 | 1.78 | 5.38 | 38.98 | 53.01 |
| 96000 | 100 | 0 | 6.49295e-07 | 1.95503e-05 | 49.39 | 0.09 | 0.15 | 0.49 | 2.12 | 4.45 | 14.55 | 78.15 |
| 96000 | 100 | 25 | 1.02680e-02 | 7.71332e-02 | 96.01 | 0.29 | 27.43 | 35.57 | 30.25 | 4.95 | 1.17 | 0.34 |
| 96000 | 100 | 100 | 3.76108e-06 | 6.64890e-05 | 47.86 | 0.06 | 0.16 | 0.58 | 1.69 | 5.19 | 33.13 | 59.20 |

## Interpretation and evidence limits

The strong low-frequency phase share supports prioritizing a separately frozen mechanism study of low-frequency/state behavior under matched histories; it cannot select a filter law or clock. Whole-record FFTs mix transient, stationary and nonlinear effects; energy concentration also reflects the input. Phase and magnitude terms are nonnegative real-arithmetic geometric components, not isolated physical mechanisms. Tiny-error rows are particularly sensitive to cancellation; signed closure and negative corrections make that limit explicit. No record-specific corrections were estimated.

All indexed full native arrays remain at `trial/audio/H0/000.npy.gz` through `158.npy.gz` and matching H1 paths, hard-linked losslessly to shared content-addressed storage. Input/reference/golden paths and cases are complete in `trial/RECORDS.json`; audio raw hashes are in `trial/RESULTS.json`. Full 159 per-record raw scores, seven-band energies, rounding accounting, bin counts, and parameters are in `ANALYSIS.json`. Retaining these descriptive outputs does not replace the raw gate. No wrapper/MPC/CPU/device, fresh-data or independent validation claim is made.

Key SHA256:

- protocol `394917297fa420f48acd49499621878bea843e7a77caaf46293b988f048200af`
- original outer script `a0647fd29fffd173fbcc13a4a79646fe3581790a33e556f17a005d418661a780`
- completed analysis script `4e21fb97a79a2c6de509ce0488ab11f50fbfae4fdb4ebae0b0102baf5b008fb7`
- primary results `3321beef2f615f1b2a6be9d6015b69980c510eb5698e68ee7aa62a96c401b557`
- analysis results `7cb9f098683a0e17812a2d216c30ef9b65e765323c25f4dbc9c0c64dc1cd89f3`
