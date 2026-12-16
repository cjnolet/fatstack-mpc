# FATSTACK three-knob sonic benchmark

Actual Mac VST3 comparison: FATSTACK 0.2.9 versus SausageFattener 1.4.1.0. This is a new baseline, not a before/after DSP improvement claim.

978 primary paired recordings; 1050 including block-size and repeat controls; 2100 total actual renders.

125 grid points (five levels per knob), 32 independent off-grid Latin-hypercube points, six automation paths, three sample rates, two startup histories. All commands and criteria were frozen before output.

| Test family | Recordings | Peak error ≤ 1e-6 FS | Peak + relative RMS gate | Bitwise exact | Worst peak FS |
|---|---:|---:|---:|---:|---:|
| grid | 750 | 78 | 73 | 0 | 0.116742864 |
| holdout | 192 | 6 | 6 | 0 | 0.254901767 |
| automation | 36 | 0 | 0 | 0 | 0.967933502 |

Overall primary peak-limit passes: **84/978 (8.59%)**. This is test coverage passing a numeric tolerance, not percent sonic similarity.

Worst primary peak difference: **0.967933502 FS**. Median nonzero relative RMS residual: **-96.73 dB**.

## Repeatability controls

- fatstack: 36/36 independent repeat recordings bitwise identical; worst repeat difference 0 FS.
- reference: 36/36 independent repeat recordings bitwise identical; worst repeat difference 0 FS.

## Scoring and scope

Every complete stereo recording retains startup, silence prefix, automation and tails. No time alignment, output gain fit, normalization or latency compensation. The optional tighter combined numeric gate requires peak ≤ 1e-6 FS and RMS residual at least 100 dB below reference. Neither tolerance is an established audibility threshold. Literal sample identity requires zero error.

Band residuals cover 20–80, 80–200, 200–1,000, 1,000–5,000, 5,000–12,000 and 12,000–20,000 Hz. These are error-energy ratios, not filter response estimates. The probe combines quiet sweeps, stereo witnesses, level-stepped noise, left/right keys, hot broadband transients and release.

Finite sampled controls and synthetic signals cannot establish equivalence for every possible configuration, input or history. This does not replace real-music ABX listening. Raw desktop is tested; enhanced MPC default 4× oversampling is outside this benchmark.

Largest initial parameter readback difference from requested normalized float: 4.85722573e-16. All within the host's 1e-5 acceptance limit; per-parameter differences retained.

Use report.html for interactive Gain slices, results.csv for a flat scorecard, RESULTS.json for all raw/phase/band scores, PROTOCOL.json for predeclared criteria, and FROZEN-BEFORE.json/OUTPUT-HASHES.json for provenance. All raw WAV outputs and manifests remain local.

## Largest retained failures

These are waveform errors, not inferred audibility scores or claims about the proprietary implementation.

| Condition | Peak error FS | RMS error FS | RMS residual relative to reference |
|---|---:|---:|---:|
| 44.1 kHz, delayed start, simultaneous jump sequence | 0.967933502 | 0.0181293006 | −26.02 dB |
| 96 kHz, immediate start, extremes-and-return automation | 0.380330980 | 0.00373613507 | −42.42 dB |
| 96 kHz, immediate start, off-grid holdout 00 | 0.254901767 | 0.0149985244 | −31.12 dB |
| 96 kHz, immediate start, Fatness 100%, Color 25%, Gain +36 dB | 0.116742864 | 0.0142405064 | −34.46 dB |

The largest difference occurs 151 live frames (3.424 ms) after the delayed probe starts. At that frame the right channel is 0.987610996 in FATSTACK and 0.0196774937 in the reference. Both plugins reproduce this selected jump-sequence recording exactly in their independent repeat runs. The error is retained in full, including the original zero prefix.

The off-grid holdout 00 requests normalized float32 (Fatness, Color, Gain) = (0.9924134612, 0.0188808497, 0.5231166482). Inspect its entire recording and phase scores; it is not just a silence-floor difference.

## Independent verification

`audit_scores.py` does not import the runner or load either plugin. It reread and SHA-256-checked all 2,100 retained WAVs, independently recomputed all 1,050 paired whole-recording metrics using a different energy reduction, and rechecked all 72 plugin-specific repeat comparisons against original float words. All checks pass; `SCORE-AUDIT.json` retains the result and the ten largest failures. The frozen dependencies and both plugin bundles were verified unchanged after rendering and scoring.

The interactive report's embedded JavaScript was executed offline and all 750 grid cells were exercised across Gain/rate/history selections, including cell-detail output. No network request is needed.

No production DSP source, Git state, installed plugin or MPC device was changed. This first broad current-build run is a baseline for subsequent comparisons; its pass percentage must not be compared directly with older suites that used different inputs, settings or cohorts.
