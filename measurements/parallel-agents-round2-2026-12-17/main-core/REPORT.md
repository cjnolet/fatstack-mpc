# Current main versus accepted sonic H2

**Whole-H2 screen: mixed; no automatic backport.** The current main raw206 and previously accepted H2 raw209 were compiled privately and compared on114 known reference conditions with matched intended physical Gain. All30 H2 cache controls reproduce word-for-word. Main runtime sources are unchanged.

This diagnoses a branch divergence, not a newly discovered DSP law. Current main has independent newer CPU/UI work outside this raw source; this study does not authorize overwriting it.

## Complete raw stereo results

| Cohort | Rate | Audio | Main mean RMS | H2 mean RMS | Main worst peak | H2 worst peak | RMS regressions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gain_held_automation4 | 44100 | 4 | 0.002291335897 | 0.000247592445 | 0.3575015664 | 0.01173228025 | 0 |
| neutral_prefix8 | 44100 | 8 | 9.965336563e-09 | 1.449682289e-10 | 5.960464478e-08 | 5.960464478e-08 | 0 |
| static_gain18 | 44100 | 6 | 4.752490317e-06 | 4.749085646e-06 | 7.319450378e-05 | 7.325410843e-05 | 0 |
| static_gain18 | 48000 | 6 | 4.744809604e-06 | 4.741416886e-06 | 7.420778275e-05 | 7.420778275e-05 | 2 |
| static_gain18 | 96000 | 6 | 4.758967144e-06 | 4.755554072e-06 | 7.486343384e-05 | 7.492303848e-05 | 0 |
| v7_broad84 | 44100 | 22 | 0.001262421209 | 0.001262420835 | 0.04855123907 | 0.04855125397 | 8 |
| v7_broad84 | 48000 | 22 | 0.0008773581598 | 0.0008773573762 | 0.04755917192 | 0.04755917192 | 12 |
| v7_broad84 | 96000 | 22 | 0.004710806704 | 0.004710805769 | 0.2073186636 | 0.2073186636 | 8 |

114 entries contain96 audio conditions and18 silence controls. Audio RMS improves66 times and regresses30 times; numeric1e-6 passes remain28/96. The largest peak regression is5.960464477539063e-8FS and largest RMS regression1.2949199217245078e-9FS. All individual failures remain in RESULTS.json; tiny regressions do not retroactively pass the strict predeclared gate.

The most concrete upgrade opportunity is the existing Gain-held0dB/Color0 Fatness automation witness: main peak/RMS .3456543088/.00426948275FS becomes H2 .0000668168068/.00000108976590FS. H2 substantially improves long-idle Fatness wake behavior while other differences are much smaller. This motivates a separately frozen minimal wake-only successor, not acceptance of the complete H2 patch.

## Matching controls and limits

Main Gain spans-24..24dB; H2 spans-36..36dB. The84 old-range records use main normalized Gain directly and H2 .5+(old-.5)*48/72. Current H2 cache controls remain unchanged and main uses .5+(H2-.5)*72/48. All selected controls fall in the overlap; outside-range controls are excluded before any output. Output remains nominal0dB using each original bridge/core anchor. Float encoding consequences are retained rather than fitted away.

Primary scores use every original stereo frame with no alignment, gain fitting, normalization or trimming. These are reused selection/regression recordings, not new reference validation or listening evidence. This harness builds owned raw native sources and desktop-style parameter bridges; current-main actual VST3 parity and MPC wrapper behavior were not established. Compiler flags are strict and identical, so current-main native scores remain conditional on the captured harness/environment.

## Evidence and reproduction

H0 main raw SHA2569c72481e63c43d46464f505d1c66c8c77d53a969e8f23e757bda0c4c999a6812; H1 H2 rawSHA256677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6. `H1.patch` contains the full independently accepted-core difference, not a proposed promoted product change.

Run `run.py prepare`, `build`, `run` with the existing NumPy/SciPy Python in a fresh empty copy of this folder. Prepare refuses to replace a freeze. RECORDS.json maps each zero-based index to exact input, reference, controls/events and H2 cache. `audio/H0/NNN.npy` and `audio/H1/NNN.npy` retain all228 complete outputs. FROZEN-BEFORE.json pins sources, scripts, inputs/references and caches; BUILD.json records commands/artifact hashes. All frozen dependencies were checked unchanged after scoring.

The first execution used a WAV-only cache loader on an NPY cache and failed before final result creation. The complete frozen attempt and partial outputs remain in attempt1-npy-cache-loader. CONTINUATION.json records the sole format-loader repair; no arithmetic, input, control, gate or scoring change followed the failed attempt.
