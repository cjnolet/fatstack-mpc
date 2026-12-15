# Actual VST3 verification of frozen v5 candidate

Actual frozen signed VST3 complete recordings. No alignment, startup removal, level fitting or output normalization. All actual audio bytes equal the locked native outputs.

Both0.2.4 and0.2.5 match all90 main and12 odd-block native recordings byte for byte (204 matches). The odd-block subset reuses main input files and is not another independent dataset.

| Cohort | Rate/block | Kind | Cases | Pass before/after | Mean RMS before | Mean RMS after | Worst before | Worst after | RMS improved/regressed | Max improved/regressed |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| main | all/- | audio | 72 | 18/18 | 3.61890727e-05 | 1.1315233e-05 | 0.00565087795 | 0.00565087795 | 72/0 | 38/14 |
| main | all/- | silence | 18 | 18/18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| main | 44100/- | audio | 24 | 6/6 | 3.3040868e-05 | 7.38863207e-06 | 0.00281912088 | 0.00281912088 | 24/0 | 13/2 |
| main | 44100/- | silence | 6 | 6/6 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| main | 48000/- | audio | 24 | 6/6 | 3.38137726e-05 | 8.11498011e-06 | 0.00299443305 | 0.00299443305 | 24/0 | 12/7 |
| main | 48000/- | silence | 6 | 6/6 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| main | 96000/- | audio | 24 | 6/6 | 4.17125775e-05 | 1.84420869e-05 | 0.00565087795 | 0.00565087795 | 24/0 | 13/5 |
| main | 96000/- | silence | 6 | 6/6 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| odd | all/- | audio | 6 | 0/0 | 3.36539082e-05 | 3.06779065e-05 | 0.0026217401 | 0.00262176991 | 6/0 | 0/3 |
| odd | all/- | silence | 6 | 6/6 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| odd | 48000/63 | audio | 3 | 0/0 | 3.41360249e-05 | 3.12573065e-05 | 0.0026217401 | 0.00262176991 | 3/0 | 0/2 |
| odd | 48000/63 | silence | 3 | 3/3 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| odd | 48000/65 | audio | 3 | 0/0 | 3.31717916e-05 | 3.00985066e-05 | 0.00217959285 | 0.00217959285 | 3/0 | 0/1 |
| odd | 48000/65 | silence | 3 | 3/3 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |

Every maximum-error regression:

| Cohort | Rate/block | Case | Probe | Max before | Max after | Increase FS |
|---|---|---|---|---:|---:|---:|
| main | 44100/128 | F0 | quiet_reentry.wav | 3.0979514122e-05 | 3.09944152832e-05 | 1.49011611938e-08 |
| main | 44100/128 | F24 | quiet_reentry.wav | 9.10460948944e-05 | 9.10758972168e-05 | 2.98023223877e-08 |
| main | 48000/128 | F0 | quiet_reentry.wav | 1.92523002625e-05 | 1.9259750843e-05 | 7.45058059692e-09 |
| main | 48000/128 | F0 | threshold_ladder.wav | 2.42140959017e-06 | 2.42141322815e-06 | 3.63797880709e-12 |
| main | 48000/128 | F2 | alternating_channel_reentry.wav | 2.77906656265e-05 | 2.77981162071e-05 | 7.45058059692e-09 |
| main | 48000/128 | F24 | alternating_channel_reentry.wav | 7.46250152588e-05 | 7.463991642e-05 | 1.49011611938e-08 |
| main | 48000/128 | F24 | quiet_reentry.wav | 5.82337379456e-05 | 5.82486391068e-05 | 1.49011611938e-08 |
| main | 48000/128 | F88_C91_Gpos5 | quiet_reentry.wav | 0.000608384609222 | 0.000608444213867 | 5.96046447754e-08 |
| main | 48000/128 | automated | alternating_channel_reentry.wav | 0.000188603997231 | 0.000188618898392 | 1.49011611938e-08 |
| main | 96000/128 | F0 | quiet_reentry.wav | 7.97137618065e-05 | 7.97361135483e-05 | 2.23517417908e-08 |
| main | 96000/128 | F2 | quiet_reentry.wav | 8.7209045887e-05 | 8.72313976288e-05 | 2.23517417908e-08 |
| main | 96000/128 | F2 | threshold_ladder.wav | 2.58608633885e-06 | 2.58608997683e-06 | 3.63797880709e-12 |
| main | 96000/128 | F24 | quiet_reentry.wav | 0.000234171748161 | 0.000234246253967 | 7.45058059692e-08 |
| main | 96000/128 | F88_C91_Gpos5 | quiet_reentry.wav | 0.000805755611509 | 0.000805787742138 | 3.21306288242e-08 |
| odd | 48000/63 | F0 | quiet_reentry.wav | 3.3910269849e-05 | 3.39125981554e-05 | 2.32830643654e-09 |
| odd | 48000/63 | automated | quiet_reentry.wav | 0.00262174010277 | 0.00262176990509 | 2.98023223877e-08 |
| odd | 48000/65 | F0 | quiet_reentry.wav | 2.53021717072e-05 | 2.53170728683e-05 | 1.49011611938e-08 |

No model/source changes or refitting followed these observations. Every failure and regression remains in results.json. This verification establishes that the native validation describes the actual VST3 artifact, not universal sample equality.
