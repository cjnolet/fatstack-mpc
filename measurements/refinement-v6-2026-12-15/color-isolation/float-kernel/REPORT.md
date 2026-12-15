# Bounded float kernel: new waveform validation

The conditional C1 model candidate381 matches all98,304 excited raw samples. Every competing model, zero control and forcing diagnostic remains below; no C004/C0 exactness is claimed.

| Endpoint/model | Prediction | Excited raw max | Mean raw RMS | Complete excited windows equal | Equal excited samples | Zero raw max |
|---|---|---:|---:|---:|---:|---:|
| C1 / candidate_381 | zero_state_no_forcing | 0 | 0 | 6/6 | 98304/98304 | 3.14052954e-18 |
| C1 / candidate_381 | fixed_training_zero_additive_diagnostic | 3.46944695e-18 | 1.71591769e-20 | 2/6 | 98296/98304 | 0 |
| C1 / candidate_382 | zero_state_no_forcing | 1.02318154e-12 | 8.39882061e-14 | 0/6 | 35656/98304 | 3.14052954e-18 |
| C1 / candidate_382 | fixed_training_zero_additive_diagnostic | 1.02318154e-12 | 8.3988206e-14 | 0/6 | 35656/98304 | 0 |
| C1 / identity | zero_state_no_forcing | 1.22993333e-06 | 1.33534285e-07 | 0/6 | 0/98304 | 3.14052954e-18 |
| C1 / identity | fixed_training_zero_additive_diagnostic | 1.22993333e-06 | 1.33534285e-07 | 0/6 | 0/98304 | 0 |
| C004 / candidate_472 | zero_state_no_forcing | 6.48753939e-10 | 1.28576828e-10 | 0/6 | 48/98304 | 3.23627764e-17 |
| C004 / candidate_472 | fixed_training_zero_additive_diagnostic | 6.48753939e-10 | 1.28576828e-10 | 0/6 | 48/98304 | 0 |
| C004 / identity | zero_state_no_forcing | 1.87785588e-07 | 4.02075673e-08 | 0/6 | 0/98304 | 3.23627764e-17 |
| C004 / identity | fixed_training_zero_additive_diagnostic | 1.87785588e-07 | 4.02075673e-08 | 0/6 | 0/98304 | 0 |
| C0 / candidate_62 | zero_state_no_forcing | 5.05394837e-10 | 1.23506479e-10 | 0/6 | 114/98304 | 3.23679248e-17 |
| C0 / candidate_62 | fixed_training_zero_additive_diagnostic | 5.05394837e-10 | 1.23506479e-10 | 0/6 | 114/98304 | 0 |
| C0 / identity | zero_state_no_forcing | 1.12136718e-07 | 2.49093053e-08 | 0/6 | 0/98304 | 3.23679248e-17 |
| C0 / identity | fixed_training_zero_additive_diagnostic | 1.12136718e-07 | 2.49093053e-08 | 0/6 | 0/98304 | 0 |

Three new sustained waveforms and both exact scalar settings provide six complete16384-sample excited endpoint windows per hypothesis. The matchedzero controls are separate complete windows, never removed from raw evidence. All112 raw model/scalar/waveform/mode rows remain in fresh-results.json and fresh-metrics.csv.

Adding a fixed training-zero output trace makes eight otherwise exact C1 samples differ, up to3.46945e-18 FS. The zero-history behavior therefore must not be treated as an arbitrary linear output correction. Literalzero-state C1 succeeds on the new excited waveforms but does not reproduce its tiny measuredzero trace. No injected noise/forcing or output gain was fitted.

C004 andC0 candidates improve substantially overidentity but fail complete raw equality; C0 also selected an edge value of its declared a1 interval. Their neighborhoods were not widened after these outcomes. Fresh data can motivate another declared discriminator, not a retroactive exactness claim.
