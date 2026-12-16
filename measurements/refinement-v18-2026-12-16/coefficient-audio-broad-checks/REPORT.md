# Coefficient/audio composition: rejected

All 930 complete stereo records retain original levels, positions, startup, events, idle and tails. No alignment, fitted gain/delay, trim, normalization or waveform correction was used. All strict regressions and failed guards remain reported.

| Gate | Result |
| --- | --- |
| `all930_per_record_peak_RMS_increases_at_most_1e_minus6` | FAIL |
| `no_old_peak_pass_loss` | FAIL |
| `overall_mean_RMS_strictly_improves` | FAIL |
| `every_suite_mean_within_fixed_1e_minus9_FS_allowance` | FAIL |
| `every_full_cohort_mean_within_fixed_1e_minus9_FS_allowance` | FAIL |
| `every_individual_field_mean_within_fixed_1e_minus9_FS_allowance` | FAIL |
| `each_four_target_complete_RMS_strictly_improves` | FAIL |
| `target_max_abs_gain_error_strictly_improves` | FAIL |
| `target_max_abs_circular_phase_error_strictly_improves` | FAIL |

| Suite | Records | Before mean RMS FS | After mean RMS FS | Lost peak passes |
| --- | ---: | ---: | ---: | ---: |
| benchmark822 | 822 | 0.000338114800311 | 0.000623898219213 | 2 |
| color24 | 24 | 1.05245730659e-05 | 2.11923828442e-05 | 0 |
| color_eq84 | 84 | 2.90532790349e-06 | 2.67412047295e-06 | 2 |

| Mandatory low-Color target | Before complete RMS FS | After complete RMS FS |
| --- | ---: | ---: |
| `color-eq/r96000-immediate-low/C0125/full.wav` | 1.25507201676e-06 | 1.59556796729e-06 |
| `color-eq/r96000-immediate-low/C0125/half.wav` | 6.27536008382e-07 | 7.97783983647e-07 |
| `color-eq/r96000-immediate-low/C0250/full.wav` | 6.81634304896e-06 | 1.43439705675e-05 |
| `color-eq/r96000-immediate-low/C0250/half.wav` | 3.40817152448e-06 | 7.17198528374e-06 |

Signed magnitude and circular phase extrema retain their full original row coordinates in SUMMARY.json. All 1536 response rows remain in TARGET-RESPONSE.json; no failed bin is omitted.

- `before_gain_error_db`: 0.257982399255 at 20.5 Hz; `color-eq/r96000-immediate-low/C0250/full.wav`, period 1, channel 0.
- `after_gain_error_db`: 0.540135978598 at 20 Hz; `color-eq/r96000-immediate-low/C0250/full.wav`, period 0, channel 0.
- `before_phase_error_degrees`: -1.51612025222 at 95.5 Hz; `color-eq/r96000-immediate-low/C0250/full.wav`, period 1, channel 0.
- `after_phase_error_degrees`: -3.17854237742 at 95.5 Hz; `color-eq/r96000-immediate-low/C0250/full.wav`, period 1, channel 0.

These are known-data results only. Earlier V15/V16 failures remain unchanged. Separate local8, fresh actual artifact, heldout reference, causal-onset validation and Root review remain required before promotion. No sonic identity, installation or promotion is established. Fresh72/offgrid32/C.067 were not accessed by this harness.
