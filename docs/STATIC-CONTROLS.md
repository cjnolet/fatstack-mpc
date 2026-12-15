# Static knob targets

FATSTACK's settled control targets depend on the current knob values. Previous knob positions must not leave a lasting tonal modifier. No coefficient lookup or target selection is indexed by the path taken to a knob setting.

Fatness sets the compression threshold and makeup targets; Color sets EQ frequency/gain and the limiter-knee target; Gain sets input gain; Output sets the final trim. Short parameter smoothing limits clicks. EQ coefficients are recomputed from the current smoothed targets and interpolate toward absolute coefficient targets. Once the controls settle, those targets are fixed. Repeated coefficient accumulation that leaves a different target after each knob path is outside this contract.

Filters and compressors retain ordinary audio state. Their output can keep evolving with a periodic input because of signal dynamics and finite-precision processing. Matched-time tests use identical complete input streams, final settings, host event boundaries and evaluation phases to isolate the effect of different knob paths.

## Direct behavioral checks

The [all-knob regression](../measurements/refinement-v7-2026-12-15/fatstack-static-contract/README.md) tests the actual 0.2.6 macOS VST3 at 44.1/48/96 kHz. Six final four-knob settings include low/high Color, zero/full Fatness, positive/negative Gain and Output trim, with compression and limiting exercised. Four paths reach each final setting: static, from all minima, from all maxima and a cycle. All paths use identical input words and host splits, with the final request at four seconds.

All 162 meaningful raw window comparisons at 2/10/20 seconds after the final request pass the declared 1e-6 FS criterion. The largest difference is 2.98023224e-8 FS; the largest after 20 seconds is 1.45519152e-11 FS. Of 5,078,700 compared channel samples, 34 differ in their literal float words. No alignment, gain fitting or normalization is used. Full recordings and per-case differences are retained locally and hashed.

The separate [Color study](../measurements/refinement-v7-2026-12-15/settled-controls/README.md) compares four Color settings and four paths at 96 kHz, using full/half amplitude controls. FATSTACK's largest 20-second history difference is 9.31322575e-10 FS and the largest selected-tone amplitude difference is 5.085e-10 dB. Input phase, exact parameter words, activity, headroom and amplitude scaling were checked. An independent audit reproduced all comparisons.

These measurements support practical independence from previous knob positions in the tested conditions. They cover finite signals, times, settings and sample rates; they do not establish universal stationarity, listening equivalence or sample identity to another plugin. Same-history windows at different absolute times can still differ, as the reports disclose. The reference plugin's measured numerical behavior does not change FATSTACK's static-target requirement.

## MPC comparisons

Use 1x oversampling, Auto Gain Off and 100% Mix when comparing the shared core with the desktop reference. Match parameter values in dB, including Output trim. Oversampling, automatic gain and dry/wet mixing alter the audio path. Internal wrapper/core parity accounts for the declared 32-frame wrapper delay; primary reference comparisons retain the original recording boundaries.
