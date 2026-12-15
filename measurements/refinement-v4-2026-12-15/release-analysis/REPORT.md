# Compiled FATSTACK model upgrade validation

This compares the actual compiled FATSTACK 0.2.3 baseline and rebuilt 0.2.4 candidate against exactly the same Sausage Fattener 1.4.1 reference recordings. It does not substitute Python predictions for the rebuilt plugin.

Raw, complete renders are the primary result. A separate diagnostic excludes the first 0.5 seconds to describe settled behavior; it does not suppress startup differences from the primary result.

## Before and after

Named silence probes are excluded from the means and medians below and counted separately.

| Cohort | Cases | Raw mean absolute level error, dB (before → after) | Raw median relative waveform error, dB (before → after) | After first 0.5 s: mean level error, dB (before → after) |
|---|---:|---:|---:|---:|
| all_non_silence | 441 | 0.00215 → 0.00167 | -64.63 → -65.29 | 0.00036 → 0.00034 |
| grid_44100_128_non_silence | 225 | 0.00313 → 0.00237 | -62.60 → -64.57 | 0.00028 → 0.00026 |
| synthetic_music_non_silence | 98 | 0.00023 → 0.00023 | -66.09 → -66.09 | 0.00023 → 0.00026 |

## Agreement criterion

The rebuilt candidate meets the raw maximum absolute sample-error tolerance of 1e-06 in **0 of 441 non-silence cases**; 0 are sample-identical. A numerical tolerance is not an audibility threshold or a proof of exact sonic identity.
There are 49 named-silence comparisons, reported separately in the JSON. The largest raw non-silence sample error is 0.049160421.
The largest sample discrepancy occurs at 44100 Hz, F100_C25_G0, `loud_multitone_imd.wav`: 0.0491604 over the complete render, versus 0.00164497 after the first 0.5 seconds. This remaining transient difference is not erased by the small aggregate level error.

## Rate breakdown

| Sample rate | Cases | Raw mean absolute level error, dB (before → after) | After first 0.5 s, dB (before → after) |
|---:|---:|---:|---:|
| 44100 | 279 | 0.00313 → 0.00237 | 0.00027 → 0.00025 |
| 48000 | 81 | 0.00036 → 0.00034 | 0.00039 → 0.00036 |
| 96000 | 81 | 0.00058 → 0.00058 | 0.00064 → 0.00064 |

## Remaining outliers

Small aggregate errors do not remove these remaining discrepancies. Identical rate/setting/probe cases at different block sizes are shown once below.

| Rate | Setting | Probe | Raw signed level error (dB) | Raw relative waveform error (dB) | Maximum sample error |
|---:|---|---|---:|---:|---:|
| 44100 | F0_C25_G0 | quiet_multitone.wav | 0.04457 | -44.11 | 0.00315592 |
| 44100 | F25_C25_G0 | quiet_multitone.wav | 0.03797 | -44.28 | 0.00658524 |
| 44100 | F0_C0_G0 | quiet_multitone.wav | 0.03709 | -45.09 | 0.00261483 |
| 44100 | F25_C0_G0 | quiet_multitone.wav | 0.03482 | -44.67 | 0.00575399 |
| 44100 | F0_C50_G0 | quiet_multitone.wav | 0.03479 | -45.28 | 0.00278237 |
| 44100 | F0_C75_G0 | quiet_multitone.wav | 0.03410 | -45.46 | 0.00261381 |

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
