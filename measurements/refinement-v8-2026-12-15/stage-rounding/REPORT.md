# Inter-module float-buffer precision research

The single buffer-rounding hypothesis passes its predeclared numerical selection filter, but the effect is too small to justify promotion or a broad fresh validation run. It remains precision research. Full 1e-6 reference pass counts stay 105/831 audio recordings; the largest remaining reference errors are unchanged at useful precision. No product or frozen release artifact was modified.

H0 is frozen raw 0.2.7 source `ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`. Private H1 is `14b6d661f78854844995c743105439084b47dfc68455579e6054d1b54657b03d`. H1 adds one helper and four calls that round each module output buffer through float before its existing idle-end/next-module handoff. The shared filter loop covers HP1, HP2 and Color; the other calls cover Input Gain, compressor/makeup and limiter. At the tested rates HP outputs were already float. Color signal state, envelope state, targets, coefficients, clocks, smoothing and mathematical operation order remain unchanged. This differs from earlier rejected float Color-state/ramp tests.

All 1,056 newly rendered H0 recordings reproduce their existing ARM goldens exactly over 669,592,054 channel words. H1 is finite throughout. Data comprise 616 legacy, 243 v6 fresh and 84 v7 reference conditions, plus nine non-reference Output cases and 104 prior static-history guards. The 943 reference conditions include 831 audio conditions; silence and reused odd-block inputs remain identified. `FROZEN-BEFORE.json` and `BUILD-FROZEN-BEFORE.json` pin source, SDK/helper, compiler flags, libraries, existing inputs/plans/reference/goldens before new native output.

| Corpus | Rate | Mean complete RMS improvement | Raw 1e-6 passes H0 → H1 | Worst max H0 → H1, FS |
|---|---:|---:|---:|---:|
| legacy616 | 44,100 | 9.71392084e-05% | 24 → 24 | 0.04949176311 → 0.04949176311 |
| legacy616 | 48,000 | 0.00021877072% | 25 → 25 | 0.0533400178 → 0.0533400774 |
| legacy616 | 96,000 | 6.25549917e-05% | 24 → 24 | 0.2559294701 → 0.2559294701 |
| v6fresh243 | 44,100 | 1.5264447e-05% | 5 → 5 | 0.2033824921 → 0.2033824921 |
| v6fresh243 | 48,000 | 1.12977382e-05% | 10 → 10 | 0.1541516185 → 0.1541516185 |
| v6fresh243 | 96,000 | 7.75112055e-06% | 10 → 10 | 0.08154785633 → 0.08154779673 |
| v7ref84 | 44,100 | 4.89759093e-06% | 1 → 1 | 0.04855123907 → 0.04855123907 |
| v7ref84 | 48,000 | 6.97695087e-06% | 3 → 3 | 0.04755917192 → 0.04755917192 |
| v7ref84 | 96,000 | 2.5894883e-06% | 3 → 3 | 0.2073186636 → 0.2073186636 |

There are 456 strict RMS improvements and 375 regressions, all retained in `NATIVE-RESULTS.json`. The largest per-case maximum-error regression is 5.960464477539063e-8 FS. Reference-condition H1/H0 changes reach 1.7642974853515625e-5 FS; the largest change anywhere is 4.374980926513672e-5 FS in a loud non-reference static guard. Thus it would be incorrect to describe every changed output as one ULP. The practical static-target guards still pass: all 162 meaningful four-knob and 72 meaningful Color-history windows remain below 1e-6 FS, with worst 9.313225746154785e-10 FS. No current-setting target depends on prior knob paths.

The predeclared filter requires strictly improved mean RMS separately at every corpus/rate, no worst-max increase above 1e-6, no loss of static C0 passes and the existing history guard. H1 meets this weak numerical filter, but mean improvements are only 0.00000258949%–0.000218771%, with unchanged pass counts. `RESULTS.json` preserves its literal selection decision; the final disposition is RETAIN_PRECISION_RESEARCH_NO_PROMOTION. There is no source/constant retune, additional variant grid or claim of independent generalization.

Existing-audio residual localization covers all 943 reference conditions in `BASELINE-RESIDUALS.json`, with additional event/reentry diagnostics in `EVENT-DIAGNOSTICS.json`. Primary scores use complete raw stereo data. Chronological windows partition the full recording; later-event/reentry windows are overlapping diagnostics. Complete-record unwindowed FFT Parseval partitions retain startup/event energy and spectral leakage; they are descriptive frequency energy, not an isolated transfer-function identification.

| Existing setting family | v6 fresh | v7 fresh | Interpretation limit |
|---|---:|---:|---|
| F0/C0/G0 audio pass count | 20/24 | 7/9 | All failures are 44.1 kHz startup |
| F0/C0/G0 worst max | 6.74725e-5 FS | 6.37770e-5 FS | Every 48/96 kHz neutral case passes 1e-6 |
| F0 + low Color + negative Gain, mean RMS | .00114106 FS | .00153729 FS | Joint Color/Gain controls do not alone identify one stage |
| Same low-Color family, residual power below 200 Hz | 99.857% | 99.868% | FFT includes finite-record leakage |
| Same family, residual energy after 500 ms | 51.468% | 8.408% | v7 has 84.642% at 100–500 ms |

The large low-Color residual is therefore not explained by tiny inter-module rounding changes or only the first few startup samples. Independent Color target/state identification remains the larger matching problem. C0/F100 v6 errors are much smaller: mean RMS 1.60208e-6 FS, worst 7.77245e-5, with 3/24 audio cases passing 1e-6.

The neutral C0/G0 remainder has a more specific existing-data explanation. Its six failing cases peak at about 8.75–16.60 ms at 44.1 kHz, with no later event or reentry. Around 77–78% of neutral squared error lies at 5–20 ms and 95–97% of its FFT error power is below 200 Hz. At transient_train frame 732, public reference/candidate ratios are 0.9999242297 in the left channel and 0.9999241194 in the right, although both outputs are below the accepted limiter knee. At channel_asymmetry frame 501 the quiet right witness ratio 0.9999286132 closely matches the left 0.9999288124. This points toward a linked gain/reduction discrepancy rather than a purely loud-channel table-shaper error. It is a diagnostic ratio, not an applied gain fit or a corrected primary score.

Root authorized one bounded H0-only checkpoint trace on those two existing recordings. The instrumented complete public outputs match the frozen goldens byte for byte. Exact decimal/double-hex fields and the preceding/following three samples are in `H0-startup-trace/RESULTS.json`.

| Own H0 field at the existing maximum | channel_asymmetry, frame 501 | transient_train, frame 732 |
|---|---:|---:|
| Raw left input | −.17790946 | .03594850 |
| HP2 left output | 14.9298973 | −23.3934536 |
| Linked level | 16.7505628 | 26.2462296 |
| Previous envelope | 25.9194681 | 46.7276893 |
| Updated envelope | 25.9131510 | 46.7135782 |
| Detector ratio | 25.9138845 | 46.7149005 |
| Reduction | .0534350872 | .0314404964 |
| Limiter input L/R | .89506778 / .00005029904 | −.82519449 / .24527417 |
| Accepted knee start | .88969686 | .88969686 |

The current F0 model is heavily compressing the large HP startup transient. Both maxima are on its release branch (previous envelope exceeds current level). At the transient_train maximum both limiter channels pass through without shaping, so changing the limiter table cannot directly correct that sample. Input Gain and Output factors are exactly one and the threshold and Fatness gain are one at these witnesses; raw makeup is the float value 1.1219635009765625. The reference internal envelope, gain-coordinate normalization and multiplication precision remain opaque. The trace localizes a meaningful next constraint but does not identify a unique attack coefficient or justify a retune.

The first trace attempt failed only while assembling Python metadata because of a missing hashlib import, after its first whole-output containment check. The attempt source/build and failure note are preserved; the correction changes only that import. Instrumented C++ arithmetic is unchanged.

Independent read-only review confirmed source containment, all 1,056 case counts and the predeclared gates before H1 output. No independent full-audio metric audit is claimed for this private precision result. All frozen dependency hashes were checked again after evaluation. Generated .f32 data, libraries and caches remain local; the selective handoff contains source/text/hash evidence only. No new reference audio, input or control plan, proprietary inspection, production/Git/device write or artifact change occurred.
