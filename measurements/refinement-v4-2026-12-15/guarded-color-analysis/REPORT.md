# Compiled FATSTACK model upgrade validation

This compares the actual compiled FATSTACK 0.2.3 baseline and rebuilt 0.2.3 candidate against exactly the same Sausage Fattener 1.4.1 reference recordings. It does not substitute Python predictions for the rebuilt plugin.

Raw, complete renders are the primary result. A separate diagnostic excludes the first 0.5 seconds to describe settled behavior; it does not suppress startup differences from the primary result.

## Before and after

Named silence probes are excluded from the means and medians below and counted separately.

| Cohort | Cases | Raw mean absolute level error, dB (before → after) | Raw median relative waveform error, dB (before → after) | After first 0.5 s: mean level error, dB (before → after) |
|---|---:|---:|---:|---:|
| all_non_silence | 441 | 0.00215 → 0.00239 | -64.63 → -63.99 | 0.00036 → 0.00074 |
| grid_44100_128_non_silence | 225 | 0.00313 → 0.00351 | -62.60 → -61.93 | 0.00028 → 0.00095 |
| synthetic_music_non_silence | 98 | 0.00023 → 0.00123 | -66.09 → -65.78 | 0.00023 → 0.00133 |

## Agreement criterion

The rebuilt candidate meets the raw maximum absolute sample-error tolerance of 1e-06 in **0 of 441 non-silence cases**; 0 are sample-identical. A numerical tolerance is not an audibility threshold or a proof of exact sonic identity.
There are 49 named-silence comparisons, reported separately in the JSON. The largest raw non-silence sample error is 0.064728022.
The largest sample discrepancy occurs at 44100 Hz, F100_C25_G0, `loud_multitone_imd.wav`: 0.064728 over the complete render, versus 0.00644302 after the first 0.5 seconds. This remaining transient difference is not erased by the small aggregate level error.

## Rate breakdown

| Sample rate | Cases | Raw mean absolute level error, dB (before → after) | After first 0.5 s, dB (before → after) |
|---:|---:|---:|---:|
| 44100 | 279 | 0.00313 → 0.00344 | 0.00027 → 0.00081 |
| 48000 | 81 | 0.00036 → 0.00033 | 0.00039 → 0.00036 |
| 96000 | 81 | 0.00058 → 0.00082 | 0.00064 → 0.00088 |

## Remaining outliers

Small aggregate errors do not remove these remaining discrepancies. Identical rate/setting/probe cases at different block sizes are shown once below.

| Rate | Setting | Probe | Raw signed level error (dB) | Raw relative waveform error (dB) | Maximum sample error |
|---:|---|---|---:|---:|---:|
| 44100 | F0_C0_G0 | quiet_multitone.wav | 0.04963 | -42.57 | 0.00349784 |
| 44100 | F0_C50_G0 | quiet_multitone.wav | 0.04711 | -42.78 | 0.00373036 |
| 44100 | F25_C0_G0 | quiet_multitone.wav | 0.04662 | -42.15 | 0.00769764 |
| 44100 | F0_C75_G0 | quiet_multitone.wav | 0.04563 | -42.94 | 0.00350821 |
| 44100 | F0_C100_G0 | quiet_multitone.wav | 0.04262 | -43.23 | 0.00350103 |
| 44100 | F25_C50_G0 | quiet_multitone.wav | 0.04173 | -42.63 | 0.00780219 |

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
