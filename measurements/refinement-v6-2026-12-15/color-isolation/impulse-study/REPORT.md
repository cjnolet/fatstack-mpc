# Direct Color response: fresh waveform validation

All declared direct-response models; no selection/refit after fresh audio. Quiet absolute passes are not sample equality.

| Endpoint | Frozen model | Worst raw error | Mean raw RMS | Max residual / known scalar-input peak | ≤1e-12 | Complete audio bits equal |
|---|---|---:|---:|---:|---:|---:|
| C1 | measured_FIR8192 | 3.55271368e-13 | 2.18885177e-14 | 3.7252903e-07 | 6/6 | 0/6 |
| C1 | identity | 7.40386668e-07 | 3.92120611e-08 | 0.77635169 | 0/6 | 0/6 |
| C1 | direct_AR2_double | 3.69482223e-13 | 2.2241755e-14 | 3.87430191e-07 | 6/6 | 0/6 |
| C1 | nearestfloat_AR2_double | 4.26325641e-13 | 2.40264772e-14 | 4.47034836e-07 | 6/6 | 0/6 |
| C004 | measured_FIR8192 | 2.01437445e-09 | 1.8365618e-10 | 0.0021122247 | 0/6 | 0/6 |
| C004 | identity | 1.60448593e-07 | 1.29418094e-08 | 0.168242544 | 0/6 | 0/6 |
| C004 | direct_AR2_double | 2.0152271e-09 | 1.83717666e-10 | 0.00211311877 | 0/6 | 0/6 |
| C004 | nearestfloat_AR2_double | 1.19982246e-09 | 1.22915625e-10 | 0.00125810504 | 0/6 | 0/6 |
| C0 | measured_FIR8192 | 3.81678689e-09 | 2.98791109e-10 | 0.00400219113 | 0/6 | 0/6 |
| C0 | identity | 1.04473713e-07 | 8.37547164e-09 | 0.109548628 | 0/6 | 0/6 |
| C0 | direct_AR2_double | 3.81668741e-09 | 2.98777207e-10 | 0.00400208682 | 0/6 | 0/6 |
| C0 | nearestfloat_AR2_double | 7.78829445e-09 | 6.1486577e-10 | 0.00816661865 | 0/6 | 0/6 |

Each endpoint/model has three newly generated waveforms and both exact power-of-two scalar settings. Full16384-sample left windows are compared at original positions and levels. All72 model/scalar/waveform rows pass1e-6, including identity; that tolerance is too loose to establish accuracy at these input levels. None reproduces complete audio bits. No model/coefficients were changed after observing the fresh data.

All nonidentity models improve maximum and RMS against identity in all declared comparisons. Differences between models, every raw/normalized error, near-zero-inclusive floatULP maximum and exact-sample count remain in fresh-results.json and fresh-metrics.csv. Large ULP distances can include tiny zero-crossing/tail values; raw maxima and RMS are retained without sample exclusion.

The known scalar factors4/8 de-embed only the publicly selected quarter/eighth Gain values. No output scalar is fitted. A fixed measured training-zero trace represents the additive zero-input response; fresh-zero output is not used to adjust predictions. C0 is a separate highColor-to0 history-specific control, not a C0 source proxy.
