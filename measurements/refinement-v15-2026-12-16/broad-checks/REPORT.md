# Current209 Float Color fallback: rejected

The one-line Float Color candidate failed 8 of 9 declared known-data gates. Its tiny phase-error improvement did not compensate for worse Color 12.5%, higher complete-record RMS error and a lost existing accuracy pass. No production source, version, plugin installation or device state changed.

All 930 complete recordings (1,310,264,056 raw stereo words) were compared at their original sample positions, without alignment, latency compensation, fitted shift, padding, trimming, normalization or fitted gain. All 930 full candidate outputs and all failures are retained.

## Declared gates

| Gate | Result |
| --- | --- |
| `all930_per_record_guards` | FAIL |
| `no_old_peak_pass_loss` | FAIL |
| `overall_and_every_suite_mean_RMS_nonincrease` | FAIL |
| `every_full_cohort_mean_RMS_nonincrease` | FAIL |
| `every_individual_field_mean_RMS_nonincrease` | FAIL |
| `each_of_four_target_complete_RMS_strictly_improves` | FAIL |
| `target_mean_complete_RMS_strictly_improves` | FAIL |
| `target_response_max_abs_magnitude_error_strictly_improves` | FAIL |
| `target_response_max_abs_circular_phase_error_strictly_improves` | PASS |

203 records failed a per-record guard; 18/38 full cohorts and 16/26 individual field groups increased mean complete RMS. There were 374 strict complete-RMS regressions and 379 strict peak-error regressions. A record can regress by less than its 1e-6 FS allowance and still be listed as a strict regression.

## Full recording accuracy

| Suite | Records | Old ≤1e-6 peak passes | Candidate passes | Lost | New | Mean RMS before FS | Mean RMS after FS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| benchmark822 | 822 | 78 | 79 | 0 | 1 | 0.000338114800311 | 0.000340438683774 |
| color24 | 24 | 4 | 4 | 0 | 0 | 1.05245730659e-05 | 1.05139721656e-05 |
| color_eq84 | 84 | 49 | 48 | 1 | 0 | 2.90532790349e-06 | 2.95401111384e-06 |

Overall mean complete RMS: 0.000299383874358 → 0.000301442011105 FS. The net 131/930 pass count conceals one lost pass and one new near-threshold pass. No complete recording was byte-exact to the reference before or after.

Lost pass: `color-eq/r48000-silent-first-low/C0125/full.wav`: peak error 6.93602487445e-7 → 1.31723936647e-6 FS; complete RMS 1.39769985087e-7 → 2.89263529996e-7 FS.

New near-threshold pass: `main-r96000-delayed/grid_F0_C3_G1/probe.wav`: peak error 1.00582838058e-6 → 9.98377799988e-7 FS.

## Four low-Color targets

96 kHz, immediate startup, complete raw recordings:

| Color / input | Before RMS FS | Candidate RMS FS | Strict improvement |
| --- | ---: | ---: | --- |
| C0125 / full.wav | 1.25507201676e-06 | 1.75496901847e-06 | FAIL |
| C0125 / half.wav | 6.27536008382e-07 | 8.77484509235e-07 | FAIL |
| C0250 / full.wav | 6.81634304896e-06 | 6.81121937424e-06 | PASS |
| C0250 / half.wav | 3.40817152448e-06 | 3.40560968712e-06 | PASS |

Target mean complete RMS: 3.02678064965e-06 → 3.21232064727e-06 FS.

The secondary Color/C0 comparison retained all 1,536 original bin/period/channel rows. Maximum absolute magnitude error worsened 0.257982399255 → 0.258544306552 dB. Maximum absolute circular phase error slightly improved 1.51612025222 → 1.51574942696 degrees.

## Scope and provenance

This rejects the fallback-only Float DFI change inside the current209 graph. It does not determine the reference plugin's private precision, coefficient/state realization or explain the startup discrepancy. The V12 stationary DFI family rejection, V13 floor rejection and V14 failed headroom/stationarity checks remain unchanged; no failed experiment has been reclassified.

The baseline reused the explicitly pinned prior 846+84 exact native/actual-H2 proofs and freshly recomputed all full baseline/reference metrics. The initial bridge provenance lookup KeyError is preserved, with an independently pinned resolver-only executor amendment; DSP, data, metrics and gates were unchanged.

All 1,860 inherited actual-file manifests disable latency compensation and report zero latency samples. Those values are not measured causal onset. Separate measured causal-onset/latency and fresh actual-plugin validation are not supplied by this native known-data trial; no lag is explained as intentional.

The source delta, toolchain, licenses, original source freeze, compiled candidate, baseline proof, all full outputs, scores, target responses and Root authorizations are hashed in `SUMMARY.json` and their source receipts. No model or gate retry occurred.
