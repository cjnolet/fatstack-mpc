# Current-corrector whole-model trial: rejected

The one fixed current209 current-correcting candidate failed all nine prospective core gates across 930 complete recordings (1,310,264,056 raw stereo words). It increases the unweighted mean complete-record RMS error, loses four previous peak-accuracy passes and worsens all four declared low-Color targets. It is rejected without a source or gate rescue.

All recordings retain their original stereo positions, levels, prefixes, transitions and tails. There is no alignment, latency compensation, shift, padding, trimming, fitted gain or waveform correction. All 930 native candidate outputs, raw/per-channel/window scores and failed gates remain retained.

## Gate results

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

There are 313 per-record guard failures, 400 strict peak-error regressions and 461 strict complete-RMS regressions. Twenty of 38 full cohorts and 19 of 26 individual-field groups fail the fixed prospective 1e-9 FS mean allowance. Strict regressions remain failures/diagnostics even when smaller than an allowance; no old result was reclassified.

## Complete-record accuracy

| Suite | Records | Old peak passes | Candidate passes | Lost | New | Old mean RMS FS | Candidate mean RMS FS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| benchmark822 | 822 | 78 | 77 | 2 | 1 | 0.000338114800311 | 0.000623699966835 |
| color24 | 24 | 4 | 4 | 0 | 0 | 1.05245730659e-05 | 2.11839632086e-05 |
| color_eq84 | 84 | 49 | 48 | 2 | 1 | 2.90532790349e-06 | 2.6740671184e-06 |

Overall mean complete RMS: 0.000299383874358 → 0.000552058504831 FS. The EQ84 suite mean improves, but that aggregate does not override the four low-Color targets, the lost passes or the other failed guards.

Lost passes:

- `main-r48000-immediate/grid_F0_C2_G0/probe.wav`: peak 4.2375177145e-07 → 2.32458114624e-06 FS.
- `main-r96000-immediate/grid_F0_C3_G0/probe.wav`: peak 8.40984284878e-07 → 1.53634755407e-06 FS.
- `color-eq/r48000-silent-first-low/C0125/full.wav`: peak 6.93602487445e-07 → 1.27730891109e-06 FS.
- `color-eq/r96000-immediate-low/C0750/full.wav`: peak 7.17001967132e-07 → 1.3031240087e-06 FS.

## Four mandatory low-Color targets

| 96 kHz immediate target | Old complete RMS FS | Candidate complete RMS FS |
| --- | ---: | ---: |
| C0125 / full.wav | 1.25507201676e-06 | 1.59461568099e-06 |
| C0125 / half.wav | 6.27536008382e-07 | 7.97307840493e-07 |
| C0250 / full.wav | 6.81634304896e-06 | 1.43441956884e-05 |
| C0250 / half.wav | 3.40817152448e-06 | 7.17209784422e-06 |

All four complete RMS values worsen. Across the original 1,536 bin/period/channel response rows, maximum absolute magnitude error grows 0.257982399255 → 0.540581405586 dB; maximum absolute circular phase error grows 1.51612025222 → 3.17994700787 degrees.

The signed direction matters: at Color25%, 96 kHz immediate/full, second settled period, left channel, 20.5 Hz, the old Color/C0 response is already **+0.257982399255 dB above the reference**. The candidate moves farther above it, to **+0.540581405586 dB**. At 95.5 Hz, signed phase error moves from −1.51612025222 to −3.17994700787 degrees.

The earlier motivation used an extrapolated coefficient DC ratio as evidence of possible startup-history behavior without establishing the signed finite-frequency correction needed. It did not justify a correct-direction claim: the actual candidate tilt is in the wrong direction. No opposite tilt, fitted endpoint or normalization change is selected from this failure.

## Disposition

The prior scalar replay passed exact legacy equivalence and its eleven-history coefficient safety checks. Those facts did not establish sonic improvement, and this full native audio trial now rejects the proposed whole-model composition. The original V12 exact C1 failures and all earlier V6/V8/V15/V16 failed studies remain unchanged.

The 72 fresh holdouts remain sealed and unrendered. The candidate is only an owned native research library; no actual candidate VST3 or MPC plugin build, installation, restart or promotion follows. Existing production/device state remains unchanged. The next source-only work measures Color transition motion directly rather than fitting another held endpoint.
