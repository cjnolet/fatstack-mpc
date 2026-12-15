# Compiled FATSTACK model upgrade validation

This compares the actual compiled FATSTACK 0.2.0 baseline and rebuilt 0.2.1 candidate against exactly the same Sausage Fattener 1.4.1 reference recordings. It does not substitute Python predictions for the rebuilt plugin.

Raw, complete renders are the primary result. A separate diagnostic excludes the first 0.5 seconds to describe settled behavior; it does not suppress startup differences from the primary result.

## Before and after

Named silence probes are excluded from the means and medians below and counted separately.

| Cohort | Cases | Raw mean absolute level error, dB (before → after) | Raw median relative waveform error, dB (before → after) | After first 0.5 s: mean level error, dB (before → after) |
|---|---:|---:|---:|---:|
| all_non_silence | 441 | 0.00972 → 0.00763 | -45.43 → -51.86 | 0.00524 → 0.00660 |
| grid_44100_128_non_silence | 225 | 0.01090 → 0.00860 | -43.60 → -52.16 | 0.00603 → 0.00714 |
| synthetic_music_non_silence | 98 | 0.00863 → 0.00751 | -41.04 → -49.14 | 0.00595 → 0.00755 |

## Agreement criterion

The rebuilt candidate meets the raw maximum absolute sample-error tolerance of 1e-06 in **0 of 441 non-silence cases**; 0 are sample-identical. A numerical tolerance is not an audibility threshold or a proof of exact sonic identity.
There are 49 named-silence comparisons, reported separately in the JSON. The largest raw non-silence sample error is 0.063251674.
The largest sample discrepancy occurs at 44100 Hz, F100_C25_G0, `loud_multitone_imd.wav`: 0.0632517 over the complete render, versus 0.00653362 after the first 0.5 seconds. This remaining transient difference is not erased by the small aggregate level error.

## Rate breakdown

| Sample rate | Cases | Raw mean absolute level error, dB (before → after) | After first 0.5 s, dB (before → after) |
|---:|---:|---:|---:|
| 44100 | 279 | 0.01092 → 0.00857 | 0.00569 → 0.00690 |
| 48000 | 81 | 0.00684 → 0.00585 | 0.00436 → 0.00590 |
| 96000 | 81 | 0.00848 → 0.00614 | 0.00455 → 0.00625 |

## Remaining outliers

Small aggregate errors do not remove these remaining discrepancies. Identical rate/setting/probe cases at different block sizes are shown once below.

| Rate | Setting | Probe | Raw signed level error (dB) | Raw relative waveform error (dB) | Maximum sample error |
|---:|---|---|---:|---:|---:|
| 44100 | F0_C100_G0 | unequal_stereo_transients.wav | -0.06407 | -38.79 | 0.023589 |
| 44100 | F0_C25_G0 | quiet_multitone.wav | 0.05690 | -41.88 | 0.00405774 |
| 44100 | F0_C0_G0 | quiet_multitone.wav | 0.04963 | -42.57 | 0.00349784 |
| 44100 | F25_C25_G0 | quiet_multitone.wav | 0.04927 | -41.93 | 0.00850171 |
| 44100 | F0_C50_G0 | quiet_multitone.wav | 0.04671 | -42.77 | 0.00365818 |
| 44100 | F25_C0_G0 | quiet_multitone.wav | 0.04662 | -42.15 | 0.00769764 |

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
