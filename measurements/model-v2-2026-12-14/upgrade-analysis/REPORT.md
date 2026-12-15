# Compiled FATSTACK model upgrade validation

This compares the actual compiled FATSTACK 0.1.0 baseline and rebuilt 0.2.0 candidate against exactly the same Sausage Fattener 1.4.1 reference recordings. It does not substitute Python predictions for the rebuilt plugin.

Raw, complete renders are the primary result. A separate diagnostic excludes the first 0.5 seconds to describe settled behavior; it does not suppress startup differences from the primary result.

## Before and after

Named silence probes are excluded from the means and medians below and counted separately.

| Cohort | Cases | Raw mean absolute level error, dB (0.1 → 0.2) | Raw median relative waveform error, dB (0.1 → 0.2) | After first 0.5 s: mean level error, dB (0.1 → 0.2) |
|---|---:|---:|---:|---:|
| all_non_silence | 441 | 8.65985 → 0.00972 | -0.77 → -45.43 | 7.34745 → 0.00524 |
| grid_44100_128_non_silence | 225 | 10.09795 → 0.01090 | -0.67 → -43.60 | 8.06172 → 0.00603 |
| synthetic_music_non_silence | 98 | 6.73892 → 0.00863 | -1.25 → -41.04 | 6.75000 → 0.00595 |

## Agreement criterion

The rebuilt candidate meets the raw maximum absolute sample-error tolerance of 1e-06 in **0 of 441 non-silence cases**; 0 are sample-identical. A numerical tolerance is not an audibility threshold or a proof of exact sonic identity.
There are 49 named-silence comparisons, reported separately in the JSON. The largest raw non-silence sample error is 0.69999292.
The largest sample discrepancy occurs at 96000 Hz, F100_C100_G0, `independent_broadband_noise.wav`: 0.699993 over the complete render, versus 0.0234723 after the first 0.5 seconds. This remaining transient difference is not erased by the small aggregate level error.

## Rate breakdown

| Sample rate | Cases | Raw mean absolute level error, dB (0.1 → 0.2) | After first 0.5 s, dB (0.1 → 0.2) |
|---:|---:|---:|---:|
| 44100 | 279 | 9.85822 → 0.01092 | 7.80505 → 0.00569 |
| 48000 | 81 | 6.75930 → 0.00684 | 6.72307 → 0.00436 |
| 96000 | 81 | 6.43265 → 0.00848 | 6.39566 → 0.00455 |

## Remaining outliers

Small aggregate errors do not remove these remaining discrepancies. Identical rate/setting/probe cases at different block sizes are shown once below.

| Rate | Setting | Probe | Raw signed level error (dB) | Raw relative waveform error (dB) | Maximum sample error |
|---:|---|---|---:|---:|---:|
| 44100 | F0_C100_G0 | unequal_stereo_transients.wav | -0.06401 | -38.79 | 0.0235863 |
| 44100 | F0_C25_G0 | quiet_multitone.wav | 0.05691 | -41.88 | 0.0040583 |
| 44100 | F100_C0_G0 | quiet_multitone.wav | 0.05592 | -22.83 | 0.590954 |
| 44100 | F100_C25_G0 | quiet_multitone.wav | 0.05139 | -22.69 | 0.600627 |
| 44100 | F0_C0_G0 | quiet_multitone.wav | 0.04963 | -42.57 | 0.00349784 |
| 44100 | F25_C25_G0 | quiet_multitone.wav | 0.04829 | -42.06 | 0.00837249 |

## Scope and limits

- Raw windows include the complete cold-start reference behavior. The settled diagnostic begins at sample floor(0.5 × sample_rate), without alignment or any other trimming.
- There is no waveform alignment, loudness normalization, fitted output gain, or latency correction in either metric window.
- Input rates are 44.1, 48, and 96 kHz; host block sizes are 32, 128, and 512 frames. The 25-setting 44.1 kHz / 128-frame grid is supplemented by a three-setting rate/block matrix. Group means weight render cases equally, so the denser 44.1 kHz grid has more weight in the all-rate aggregate.
- The reference recordings are unchanged between baseline and rebuilt-candidate comparisons; paired file hashes are checked. Output frame counts, float format, channels, rates, and finite samples are also checked.
- These scenarios and settings were available during model identification and iteration. This is regression validation, not a claim that the full suite was held out from development. Independent novel-probe validation is reported separately by the main workflow.
- Reference Gain is fixed at normalized factory midpoint 0.5. Candidate input Gain and Output are 0 dB. The reference does not expose calibrated dB text, so the controls are specified rather than asserted to be gain calibrated.
- Synthetic drum/bass and harmonic-pluck examples are procedural test material. They are not recorded music or evidence from a blind listening study.
- Positive signed level error means the candidate is louder than the reference; negative means quieter. Relative waveform error is RMS(candidate − reference) relative to reference RMS, with a 1e-12 floor and a -240 dB display floor.
- Even a much smaller regression error does not establish an exact numerical or perceptual match. Remaining sample differences and startup/rate/control behavior must be considered separately.

Per-case values are in cases.csv and results.json. JSON also includes rate, probe, setting, silence, and synthetic-music groups, plus source/binary hashes.
