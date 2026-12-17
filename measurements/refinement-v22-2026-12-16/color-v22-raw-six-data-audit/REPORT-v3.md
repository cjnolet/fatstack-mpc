# Fifth-screen independent data audit: PASS

The 4fd0 raw-six identity-start product screen remains **REJECTED**. The independent audit finds no discrepancy in any compared full/channel/fixed-window RMS, peak, reference RMS, exact-word count, cache, gate or source/compile/runtime fingerprint. All six fresh H2 baselines are complete-word-exact to their accepted caches.

| Fatness / Color | Baseline full peak | Candidate full peak | Baseline full RMS | Candidate full RMS | Failed gates |
|---|---:|---:|---:|---:|---|
| 0% / 25% | 0.05583369732 | 0.1392734647 | 0.00764697889 | 0.01937777843 | no_strict_full_peak_regression, no_strict_full_RMS_regression, C25_full_peak_at_least_one_percent_improved, C25_full_RMS_at_least_one_percent_improved |
| 50% / 25% | 0.08891165257 | 0.2222137451 | 0.01052671717 | 0.02662940176 | no_strict_full_peak_regression, no_strict_full_RMS_regression, C25_full_peak_at_least_one_percent_improved, C25_full_RMS_at_least_one_percent_improved |
| 100% / 25% | 0.1167428643 | 0.2982476726 | 0.01424050644 | 0.03582670882 | no_strict_full_peak_regression, no_strict_full_RMS_regression, C25_full_peak_at_least_one_percent_improved, C25_full_RMS_at_least_one_percent_improved |
| 0% / 100% | 0.0001011490822 | 9.506940842e-05 | 1.710353186e-05 | 1.735984294e-05 | no_strict_full_RMS_regression |
| 50% / 100% | 6.759166718e-05 | 5.841255188e-05 | 4.187064233e-06 | 4.115449045e-06 | None |
| 100% / 100% | 0.0001028180122 | 0.0001037120819 | 5.615335754e-06 | 5.452030681e-06 | no_strict_full_peak_regression |

All complete buffers, channels, first100ms `[0,9600)`, post100ms `[9600,624000)` and tails remain scored; these windows were pinned before PCM access. The audit uses independent direct NumPy reductions, imports no producer metric/model/plugin code, and checks input/output/source/compiled-library fingerprints before and after.

This is known selection data, not blind validation or acceptance. Passing audit integrity does not waive product gate failures. No new models, variants, reference captures, renders, builds, reserved data, source/Git/product/device changes occurred. All earlier audit versions/results remain untouched.
