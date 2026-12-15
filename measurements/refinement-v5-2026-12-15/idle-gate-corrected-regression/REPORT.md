# Corrected frozen idle-gate derivative regression

Frozen private derivative; complete raw samples; no alignment/trimming/level fitting. Every regression counted even if bounded by one ULP.

Candidate source SHA256: `6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee`. Baseline audio matches the actual frozen0.2.4 VST bitwise on all616 recordings.

| Cohort | Rate | Kind | Cases | Pass before/after | Mean RMS before | Mean RMS after | Max before | Max after | RMS improved/regressed | Max improved/regressed |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| all | all | audio | 549 | 0/0 | 0.000287676714 | 0.000287498136 | 0.256154478 | 0.256154537 | 307/242 | 173/95 |
| all | all | silence | 67 | 67/67 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| all | 44100 | audio | 315 | 0/0 | 0.000246996106 | 0.000246855693 | 0.0496199727 | 0.0496200323 | 198/117 | 113/42 |
| all | 44100 | silence | 37 | 37/37 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| all | 48000 | audio | 117 | 0/0 | 0.000165233331 | 0.000164879913 | 0.0526686609 | 0.0526686907 | 56/61 | 30/29 |
| all | 48000 | silence | 15 | 15/15 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| all | 96000 | audio | 117 | 0/0 | 0.000519644812 | 0.000519538323 | 0.256154478 | 0.256154537 | 53/64 | 30/24 |
| all | 96000 | silence | 15 | 15/15 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| matrix | all | audio | 441 | 0/0 | 0.000214291277 | 0.000214291252 | 0.0491604209 | 0.0491604209 | 233/208 | 143/67 |
| matrix | all | silence | 49 | 49/49 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| matrix | 44100 | audio | 279 | 0/0 | 0.00022110801 | 0.000221107885 | 0.0491604209 | 0.0491604209 | 173/106 | 101/31 |
| matrix | 44100 | silence | 31 | 31/31 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| matrix | 48000 | audio | 81 | 0/0 | 0.000110930802 | 0.000110930812 | 0.00619280338 | 0.00619280338 | 30/51 | 21/21 |
| matrix | 48000 | silence | 9 | 9/9 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| matrix | 96000 | audio | 81 | 0/0 | 0.000294171895 | 0.000294172177 | 0.0337507725 | 0.0337507129 | 30/51 | 21/15 |
| matrix | 96000 | silence | 9 | 9/9 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| reused108 | all | audio | 108 | 0/0 | 0.000587333918 | 0.000586426247 | 0.256154478 | 0.256154537 | 74/34 | 30/28 |
| reused108 | all | silence | 18 | 18/18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| reused108 | 44100 | audio | 36 | 0/0 | 0.000447628856 | 0.0004464012 | 0.0496199727 | 0.0496200323 | 25/11 | 12/11 |
| reused108 | 44100 | silence | 6 | 6/6 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| reused108 | 48000 | audio | 36 | 0/0 | 0.000287414022 | 0.00028626539 | 0.0526686609 | 0.0526686907 | 26/10 | 9/8 |
| reused108 | 48000 | silence | 6 | 6/6 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |
| reused108 | 96000 | audio | 36 | 0/0 | 0.00102695887 | 0.00102661215 | 0.256154478 | 0.256154537 | 23/13 | 9/9 |
| reused108 | 96000 | silence | 6 | 6/6 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 1.00000005e-18 | 0/0 | 0/0 |

All strict RMS/max regressions, including one-ULP changes from the Output anchor, are listed in results.json. ULP labels compare the new derivative with the selected original keep prototype; no regression is suppressed. This reused regression cohort is not independent fresh validation. No source or model changes followed these results.
