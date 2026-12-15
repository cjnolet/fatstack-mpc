# Frozen idle-gate native regression

Frozen private native prototypes, no fitting or product edits. Full raw samples, no alignment/trim/level normalization; silence separate.

Baseline equivalence is recorded in baseline-equivalence.json. All failures/regressions are retained.

| Cohort | Rate | Model | Audio cases | Pass | Mean RMS | Max sample | RMS improved/regressed | Max improved/regressed |
|---|---|---|---:|---:|---:|---:|---:|---:|
| matrix | all | baseline | 441 | 0 | 0.000214291277 | 0.0491604209 | -/- | -/- |
| matrix | 44100 | baseline | 279 | 0 | 0.00022110801 | 0.0491604209 | -/- | -/- |
| matrix | 48000 | baseline | 81 | 0 | 0.000110930802 | 0.00619280338 | -/- | -/- |
| matrix | 96000 | baseline | 81 | 0 | 0.000294171895 | 0.0337507725 | -/- | -/- |
| reused108 | all | baseline | 108 | 0 | 0.000587333918 | 0.256154478 | -/- | -/- |
| reused108 | 44100 | baseline | 36 | 0 | 0.000447628856 | 0.0496199727 | -/- | -/- |
| reused108 | 48000 | baseline | 36 | 0 | 0.000287414022 | 0.0526686609 | -/- | -/- |
| reused108 | 96000 | baseline | 36 | 0 | 0.00102695887 | 0.256154478 | -/- | -/- |
| matrix | all | keep | 441 | 0 | 0.000214291277 | 0.0491604209 | 0/0 | 0/0 |
| matrix | 44100 | keep | 279 | 0 | 0.00022110801 | 0.0491604209 | 0/0 | 0/0 |
| matrix | 48000 | keep | 81 | 0 | 0.000110930802 | 0.00619280338 | 0/0 | 0/0 |
| matrix | 96000 | keep | 81 | 0 | 0.000294171895 | 0.0337507725 | 0/0 | 0/0 |
| reused108 | all | keep | 108 | 0 | 0.000586426381 | 0.256154478 | 18/0 | 0/0 |
| reused108 | 44100 | keep | 36 | 0 | 0.000446401248 | 0.0496199727 | 6/0 | 0/0 |
| reused108 | 48000 | keep | 36 | 0 | 0.000286265579 | 0.0526686609 | 6/0 | 0/0 |
| reused108 | 96000 | keep | 36 | 0 | 0.00102661232 | 0.256154478 | 6/0 | 0/0 |
| matrix | all | reset | 441 | 0 | 0.000214291277 | 0.0491604209 | 0/0 | 0/0 |
| matrix | 44100 | reset | 279 | 0 | 0.00022110801 | 0.0491604209 | 0/0 | 0/0 |
| matrix | 48000 | reset | 81 | 0 | 0.000110930802 | 0.00619280338 | 0/0 | 0/0 |
| matrix | 96000 | reset | 81 | 0 | 0.000294171895 | 0.0337507725 | 0/0 | 0/0 |
| reused108 | all | reset | 108 | 0 | 0.000586426709 | 0.256154478 | 18/0 | 0/0 |
| reused108 | 44100 | reset | 36 | 0 | 0.000446403313 | 0.0496199727 | 6/0 | 0/0 |
| reused108 | 48000 | reset | 36 | 0 | 0.000286264554 | 0.0526686609 | 6/0 | 0/0 |
| reused108 | 96000 | reset | 36 | 0 | 0.00102661226 | 0.256154478 | 6/0 | 0/0 |

Reentry selection uses only the already reused activity_idle_reentry.wav cohort; no fresh validation was rendered here.
