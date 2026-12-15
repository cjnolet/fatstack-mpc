# Static Color identification and rejected float-target hypothesis

The single float-target hypothesis H1 is rejected. It improves the narrow existing C=.11 subset, but fails the predeclared broader gate on 1,056 existing cases. No production source, setting law, installed plugin, or MPC state was changed by this study. No new reference recording was made.

H0 is frozen core207 (`ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`). H1 (`ad01c15618d6b9e4c3142a6d3b74fe681646e0d106d6fb1c81b4a4a242f2adee`) replaces only its Color target calculation with the previously tested float calculation, while preserving double signal state, absolute double interpolation, first snap, and targets determined by current settings. OLD-RAMP is the unchanged rejected v6 whole-graph model, traced only as a cold-start diagnostic.

## Measured effective transfer

`existing_transfer.py` and `EXISTING-TRANSFER.json` are frozen analyses of existing v7 audio at 96 kHz. The 13 tones cover 20 Hz through 20 kHz. Fixed 2-, 10-, and 20-second holds, both channels, and full/half input are retained. The primary descriptive fit uses left/full/20-second-hold data only. There is no output gain fit, time alignment, latency shift, or removal of startup from raw prediction scores.

The stable generic biquad has five free parameters. The primary fit does not impose b1=a1; a separately labeled diagnostic imposes that constraint. The ratio to the C0 recording is a relative transfer, not proof of an isolated internal Color stage. DC gain is extrapolated because the high-pass zeros prevent direct DC observation.

| Reference Color | Effective denominator frequency | Q | Peak | Extrapolated DC |
| --- | ---: | ---: | ---: | ---: |
| .04 | 32.877 Hz | .60624 | +.34446 dB at 26.715 Hz | +.19768 dB |
| .11 | 39.883 Hz | .65803 | +1.13423 dB at 50.268 Hz | -2.63662 dB |

For C=.11, the old cold float ramp has an effective pole frequency of 39.867 Hz, Q=.65461, and DC=-2.65251 dB. Its 13-tone mathematical prediction is within .005918 dB and .045538 degrees of the measured relative transfer. At C=.04, the same old ramp predicts DC=-.21448 dB, with the wrong sign relative to the measured +.19768 dB. Cold float accumulation therefore explains a specific C=.11 shape but does not establish a general target law. Its accumulated endpoints are not eligible production targets or a lookup table.

`COEFFICIENT-UNCERTAINTY.json` reports all five coefficients, full local and empirical covariance/correlation, nearest float words, signed fractional ULP offsets, and observed time/channel ranges. No unique float words are identified. For example, C=.11 a1/a2 local standard deviations are approximately 27/54 ULP; the six correlated channel/time estimates vary by approximately 221/442 ULP standard deviation. These are descriptive uncertainty measures, not independent statistical trials or guarantees.

`HP-DEEMBEDDING.json` conditionally divides the measured C0 transfer by the fixed owned-model high-pass pair and public scalar. Its small remaining finite-word/state deviations are a useful de-embedding floor. They do not explain the approximately 1 dB discrepancy in the low-Color shape. This calculation observes public audio and the owned model; it does not claim direct observation of a proprietary internal scalar or coefficient.

## Frozen arithmetic comparison

The narrow experiment retains all 50 H0/H1 native outputs. All 50 H0 outputs exactly reproduce their existing actual ARM goldens. All 72 meaningful nonstatic Color windows remain within 1e-6 FS of the model's own static output; worst difference is 1.862645149e-9 FS. The nine trace-helper recordings exactly match their ordinary renderer bytes before coefficients are inspected.

The unchanged H1 was then broadened to 616 legacy, 243 v6, 84 v7 reference conditions, nine Output mapping guards, 72 four-knob static/history cases, and 32 Color static/history cases: 1,056 cases total, including 943 reference conditions. All H0 outputs exactly reproduce existing actual ARM goldens. All H1 outputs are finite. Static guards pass at 5.960464478e-8 FS; C0 pass counts do not decrease.

| Corpus / rate | H0 mean raw RMS | H1 mean raw RMS | H0 worst max | H1 worst max | Gate |
| --- | ---: | ---: | ---: | ---: | --- |
| legacy / 44.1 kHz | .0000662659 | .0000657633 | .04949176 | .04949754 | Fail: worst max |
| legacy / 48 kHz | .0000719875 | .0000766914 | .05334002 | .05450135 | Fail: mean and max |
| legacy / 96 kHz | .000274775 | .000286023 | .25592947 | .25878936 | Fail: mean and max |
| v6 / 44.1 kHz | .000403081 | .000399195 | .20338249 | .20338285 | Pass |
| v6 / 48 kHz | .000418849 | .000409441 | .15415162 | .15415162 | Pass |
| v6 / 96 kHz | .001061225 | .001040513 | .08154786 | .08154792 | Pass |
| v7 / 44.1 kHz | .001262421 | .001255957 | .04855124 | .04596134 | Pass |
| v7 / 48 kHz | .000877358 | .000897167 | .04755917 | .04917559 | Fail: mean and max |
| v7 / 96 kHz | .004710807 | .004953329 | .20731866 | .22013903 | Fail: mean and max |

The gate required strictly lower audio-only mean full raw RMS in every corpus/rate, no worst-max increase above 1e-6 FS, unchanged C0 pass counts, and preserved static behavior. Any failure rejects promotion. Every per-case improvement and regression is retained in `arithmetic-comparison/broad1056/NATIVE-RESULTS.json`; no fresh validation of H1 is justified after this rejection.

The independent read-only aggregate/source review by `exact_startup` checked all nine gate dictionaries against the frozen formulas, 1,056 rows, the H0 exact flags, and the unchanged H1 source. It agreed with rejection. That quick review did not independently recompute every metric from native audio.

## Evidence and limitations

- `arithmetic-comparison/FROZEN-BEFORE.json` locks the narrow hypothesis, sources, scripts, and dependencies before its native outputs.
- `arithmetic-comparison/broad1056/FROZEN-BEFORE.json` and `BUILD-FROZEN-BEFORE.json` lock the unchanged hypothesis, evaluator, build artifacts, and broader existing inputs before broader scores.
- `arithmetic-comparison-preparation-attempt1` preserves the initial compile/export preparation failure. It occurred before native output and did not select target math.
- `arithmetic-comparison/broad1056/SUMMARIZE-ATTEMPT1.json` preserves the infrastructure timeout; the unchanged summarizer passed with a longer timeout.
- `AUDIT.json` verifies all frozen dependencies and aggregates. `MANIFEST.json` inventories immutable files and the build-directory symlink; `MANIFEST.sha256` pins that manifest. Python caches are excluded.

Existing-data selection cannot establish unseen generalization or sample equality with the reference. Exact own-architecture parity and the passing current-setting guards are separate results from reference accuracy. The next approved study is a new, separately frozen dense-LF and zero-left-state impulse design. Its reserved unseen controls will remain unrendered until a general current-setting model is frozen.
