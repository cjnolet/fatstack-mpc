# Reused 108-case regression:0.2.3 versus0.2.4

REUSED selection/regression suite, not a fresh holdout; raw complete recordings; no alignment, trim, level fit or model changes.

| Rate | Kind | Cases | Max before | Max after | Mean RMS before | Mean RMS after | RMS improved/regressed | Max improved/regressed |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| all | all | 126 | 0.256139576 | 0.256154478 | 0.000507529979 | 0.000503429072 | 58/22 | 47/23 |
| all | audio | 108 | 0.256139576 | 0.256154478 | 0.000592118309 | 0.000587333918 | 58/22 | 47/23 |
| all | silence | 18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| 44100 | all | 42 | 0.0497066975 | 0.0496199727 | 0.000395853632 | 0.000383681876 | 24/12 | 24/12 |
| 44100 | audio | 36 | 0.0497066975 | 0.0496199727 | 0.000461829237 | 0.000447628856 | 24/12 | 24/12 |
| 44100 | silence | 6 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| 48000 | all | 42 | 0.0526546538 | 0.0526686609 | 0.000246505185 | 0.000246354876 | 19/3 | 12/5 |
| 48000 | audio | 36 | 0.0526546538 | 0.0526686609 | 0.000287589382 | 0.000287414022 | 19/3 | 12/5 |
| 48000 | silence | 6 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| 96000 | all | 42 | 0.256139576 | 0.256154478 | 0.00088023112 | 0.000880250464 | 15/7 | 11/6 |
| 96000 | audio | 36 | 0.256139576 | 0.256154478 | 0.00102693631 | 0.00102695887 | 15/7 | 11/6 |
| 96000 | silence | 6 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |

All individual failures and regressions are retained in comparison.json. Full raw per-case metrics and hashes are in baseline-analysis and candidate-analysis. Source/input/plan/plugin hashes remained unchanged. This reused suite does not replace the new unseen-v024 validation.
