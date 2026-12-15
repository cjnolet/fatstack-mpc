# Full-spectrum validation of FATSTACK 0.2.0

These canonical final results compare the actual FATSTACK 0.2.0 VST3 (`v020-*`) with the locally installed Sausage Fattener 1.4.1.0 VST3. DSP source SHA-256: `39e5d86ff83e7f1d30099da48903bd5cfcbb8f92fafe5c4e760f6da732929b53`.

Coverage: 44.1/48/96 kHz, nine Fatness/Color settings (0/50/100 percent for each), and three four-second stereo probes per rate. Quiet white noise covers the digital band; quiet and moderate logarithmic chirps sweep from 20 Hz to 49% of sample rate. There are 81 paired reference/candidate renders.

## Frequency-resolved results

The integrated audible-region level is total power over 20 Hz–20 kHz, not a worst-frequency error. The equal-band mean gives each of 16 audible bands equal weight. The maximum column identifies the largest individual band error across settings and probes. The ultrasonic region spans 20 kHz–0.49 × sample rate; near-Nyquist spans 0.45–0.49 × sample rate.

| Sample rate | Highest analyzed frequency | Integrated audible mean error, dB | Equal-band mean error, dB | Largest audible-band error, dB | Ultrasonic mean error, dB | Near-Nyquist mean error, dB |
|---|---:|---:|---:|---:|---:|---:|
| 44100 | 21609 Hz | 0.001329 | 0.001838 | 0.023826 | 0.005679 | 0.005491 |
| 48000 | 23520 Hz | 0.001367 | 0.001761 | 0.013590 | 0.003324 | 0.004511 |
| 96000 | 47040 Hz | 0.001633 | 0.002835 | 0.041650 | 0.001609 | 0.001883 |

All 1,296 individual audible-band cases and all 81 audible, 81 ultrasonic, and 81 near-Nyquist region cases had reference energy above the −120 dBFS analysis floor. No low-reference cases were excluded from the final summaries, and no candidate-energy-in-low-reference warning was raised.

Largest individual band differences:

- 44100 Hz: 0.023826 dB at band-20-31.5, F50_C100_G0, `moderate_logchirp.wav`.
- 48000 Hz: 0.013590 dB at band-20-31.5, F50_C100_G0, `moderate_logchirp.wav`.
- 96000 Hz: 0.041650 dB at band-20-31.5, F50_C100_G0, `moderate_logchirp.wav`.

## Remaining waveform transients

Nonzero instantaneous differences remain near the start of the moderate chirp at low frequencies. The small time-averaged spectral-level errors do not establish identical waveforms.

| Rate | Setting | Time | Maximum absolute sample error | Reference/candidate sample |
|---|---|---:|---:|---:|
| 44100 | F50_C100_G0 | 0.162766 s | 0.023912 | -0.988467 / -0.964555 |
| 48000 | F50_C100_G0 | 0.239854 s | 0.023484 | -0.988432 / -0.964948 |
| 96000 | F100_C100_G0 | 0.093990 s | 0.026431 | 0.988152 / 0.961721 |

See `worst-waveform-v020.csv` for sample locations. The final 96 kHz onset mismatch is substantially smaller than earlier iterations, but these measured differences prevent an exact-match claim.

## Method and scope

- Every render uses one complete active warm-up cycle, then records identical boundaries. Reference Gain remains at factory normalized 0.5; FATSTACK Gain and Output are 0 dB. The reference exposes no calibrated dB mapping. These results characterize warmed operation at those settings.
- Welch PSD uses 32,768-sample Hann windows, 50% overlap, and 16,384 zeros added at each boundary for analysis. This ensures the final partial window and high-frequency end of every chirp contribute. Audio files are unchanged.
- Band power and waveform-error power integrate both stereo channels. No loudness normalization, integer alignment, or delay compensation is applied. Sixteen audible bands span 20–20,000 Hz.
- Low-reference bands are flagged and excluded from level summaries below −120 dBFS, while their raw metrics remain preserved. Candidate energy in a low-reference band is separately flagged. Candidate silence never excludes an excited reference band. All final audible-band cases meet the reference floor.
- Analyzer self-comparisons at all three rates produce exactly zero linear waveform MSE and zero level error.
- This is a close measured spectral-magnitude response on three synthetic probes and nine control settings, with remaining waveform transients. It is not proof of exact numerical or universal perceptual identity. Cold starts, automation, the remaining Gain settings, and recorded-music blind listening require separate evidence.

## Files

- `analysis-v020-{rate}/REPORT.md`, `results.json`, `bands.csv`, and `spectra.csv`: canonical final 0.2.0 results.
- `individual-audible-bands-v020.json`, `by-probe-v020.csv`, and `by-setting-v020.csv`: narrow-band maxima and averages split by rate, probe, and setting.
- `worst-waveform-v020.csv`: largest instantaneous waveform differences.
- `checksums-reference-{rate}.json` and `checksums-v020-{rate}.json`: original render checksums.
- `plan-reference.json`, `plan-candidate.json`, and `input-{rate}/manifest.json`: settings and reproducible probe definitions.
- Earlier candidate, release, and analysis directories remain iteration history; only `v020-*` and `analysis-v020-*` describe the final source above.

Reproduce with `tools/spectrum_validation.py analyze --reference <reference-rate-dir> --candidate <v020-rate-dir> --output <fresh-output-dir> --sample-rate <rate>`.
