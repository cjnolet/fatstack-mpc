# Fresh scalar v0.2.8 validation

All samples scored raw, with startup, automation, quiet intervals and reentry retained.

Declared gates: 8/9 pass.
Conditions per role: 96 main (72 audio +24 silence) and6 reused odd audio.
Per-case regressions in any retained metric: 22.

| Gate | Pass |
|---|---|
| all_outputs_finite_and_metadata_exact | True |
| own_product_24_silence_controls_numerically_exact_zero | True |
| native208_24_silence_controls_numerically_exact_zero | True |
| three_F0_C0_G0_quiet_reference_recordings_bitwise_exact | False |
| all102_new_ARM_bitwise_exact_native208 | True |
| all102_new_x64_within_1e_minus6_new_ARM | True |
| every_rate_main_audio_mean_recording_rmse_strictly_improves | True |
| every_rate_main_audio_worst_raw_maximum_within_old_plus_1e_minus6 | True |
| every_rate_static_C0_tolerance_pass_count_not_decreased | True |

| Rate | Old mean recording RMS | New mean recording RMS | Old worst max | New worst max | C0 pass old/new |
|---|---:|---:|---:|---:|---:|
| 44100 | 0.000393931575505 | 0.000393930568814 | 1.47853976488 | 1.47853973508 | 9/9 |
| 48000 | 0.000523439744411 | 0.000523437935415 | 1.3180976212 | 1.3180976212 | 13/13 |
| 96000 | 0.000534764980852 | 0.00053476321758 | 1.16042783856 | 1.16042783856 | 13/13 |

Full metrics and every regression are retained in RESULTS.json and PER-CASE-REGRESSIONS.csv. Odd repeats have separate summary rows.

Finite fresh cohort measures engineering accuracy; passing gates does not establish whole-plugin sample identity. Odd repeats reuse main inputs and are excluded from primary main improvement gates.
