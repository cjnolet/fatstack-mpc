# Twenty-agent Fatstack matching study

**All 20 different agents completed actual computational experiments. One focused short-initial-silence correction progressed through fresh reference tests, exact optimization, actual plugins, sanitizers and MPC wrapper validation.** It is implemented as uncommitted review changes on `codex/fatstack-twenty-short-wake`, at `/Users/cnolet/.codex/worktrees/fatstack-twenty-short-wake/fatstack-mpc`. Existing main and installed plugins are unchanged.

Only three worker agents can run alongside the coordinator, so the 20 workers ran in overlapping waves. Each worker owned a separate numbered folder. The main baseline is `8d9e96c656377c64c82282ad9dadf488b7f9218e`, raw `bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd`. Later sonic-research H2 was consulted as prior evidence, not silently substituted for main. Gain±24 remains unchanged in the proposed source fix.

## Main result: short initial silence

Main already handled control wake after roughly one second of quiet. It could still start with the wrong Gain/makeup/threshold state when a stage first woke after a shorter initial silent prefix. Exact replay from each stage's reset seed toward its current target reproduces the measured behavior. The corrected stage then performs its ordinary current-sample update. Active smoothing, Color, detector/audio math, ranges, IDs, presets and latency remain inherited.

The scalar realization is correct but too expensive at some supported rates. The final source preserves its exact words while using already-existing general Float32 integer/distance skips and batched/paired replay. It can share a local partial computation only when independently captured stage quiet counts agree; compressor values are consumed only after its own real wake predicate passes. No per-rate/prefix performance switch, fitted gain, approximation, iteration cap, waveform correction or history-indexed table is introduced.

Final raw source SHA 256:`c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6`; generated MPC core:`97809636a548cc3910af74f6fe1573b08f95eeffacd090562961a7a51d309d67`.

- **741 complete native recording entries:** no peak/RMS regressions;25 RMS and 12 peak improvements.1e-6 FS full-peak passes 147→148. These include 165 initial,558 additional known and 18 fresh entries, with overlaps/repeats/controls identified; not 741 independent musical samples.
- **Fresh 18-condition panel:** all 12 short-initial-silence targets improve both complete peak and RMS by more than 99.98%; six continuous-input controls remain bitwise identical.11 of 12 short-wake targets still exceed 1e-6 FS, so this is not sample identity.
- **Actual native ARM VST3:** all 18 direct-reference gates pass, including 12 target improvements and six exact continuous controls. Both stock scan/load/preset/state/rate/block validators pass. Standalone/actual outputs are not universally word-identical; their differences reach 5.96e-8 FS and remain separately recorded.
- **Exactness:** final implementation equals scalar replay on all 741 complete recordings. Construction covers 8000 bundle/pair cases plus 32000 own-counter compositions; prior helper checks and allintermediatefailedvariants remain retained.
- **Actual SDK VST2 ABI timing:** all 25 sampled first-wake configurations pass nominal 32-frame deadlines at 44.1/48/96/192/384 kHz, seven alternating paired repetitions.175 candidate+175 baseline callbacks are retained; all 350 callback arrays match scalar words BEFORE deadline summaries. Tightest observed margin 21.35%.
- **Other timing evidence stays visible:** scalar replay fails 7/25 configurations; first optimization fails 3/25. The final direct-process run passes 25/25 but has only 2.2%minimum margin. The separate actualSDKABI result does not erase that narrow direct-run margin. No half-baseline-headroom gate was declared or claimed.
- **Sanitizers and MPC wrapper:** unchanged raw ASan/UBSan stress tests pass; all six existing synchronization/core-parity/features/AutoGain/skin/meter suites pass. Standard parity covers 2,293,095 comparisons;24 dedicated short-quiet cases add 400,896 word-exact checks after the wrapper's declared 32-frame internal delay. UI,17 parameters,default 1x and package identifiers stay unchanged.

The timing screen measures the first-wake raw SDK callback in a bounded ARM Mac proxy. It is not a broad active/oversampling lifecycle budget, Intel/ARM32 qualification, MPC hardware scheduling proof or release qualification. No installation occurs.

[Detailed source, audio and failure history](18-short-wake/REPORT.md) · [Actual plugin validation](17-release-expm 1/actual-short-wake-integration/REPORT.md) · [Sanitizer/wrapper validation](17-release-expm 1/actual-short-wake-integration/qa/REPORT.md) · [Actual ABI timing](18-short-wake/final-bundle/abi-cpu/REPORT.md) · [Independent source/executor review](14-fatness-decode/FINAL-REPLAY-SOURCE-REVIEW.md)

## All 20 experiments

The table summarizes each initial primary screen. Agent 18's stronger final validation is above. Counts include silence controls and reused inputs; most ordinary screens use 141 records, including 114 golden anchors and 27 matched-Gain 0 benchmarks. Many rejections concern minute rounding changes, not demonstrated audible damage. Numerical RMS improvement percentages are not percentages of sonic similarity.

| Agent | Tested idea | Records | RMS better / worse | Peak regressions | Outcome |
| --- | --- | ---: | ---: | ---: | --- |
| 01 | [Gain range and inverse](01-gain-mapping/REPORT.md) | 130 | 31 / 7 | 0 | Real range benefit; strict regression and compatibility limits |
| 02 | [Float compressor audio](02-float-compressor/REPORT.md) | 114 | 64 / 32 | 16 | Strict numerical rejection |
| 03 | [Exact Color unity subspace](03-unity-color/REPORT.md) | 114 | 14 / 22 | 0 | Strict numerical rejection |
| 04 | [Double FMA Color kernel](04-color-fma/REPORT.md) | 141 | 58 / 36 | 0 | Strict numerical rejection |
| 05 | [Limiter audio boundaries](05-limiter-boundaries/REPORT.md) | 141 | 85 / 38 | 17 | Strict numerical rejection |
| 06 | [Half-angle Color trig](06-color-halfangle/REPORT.md) | 141 | 34 / 38 | 0 | Strict numerical rejection |
| 07 | [Residual Color realization](07-color-residual/REPORT.md) | 141 | 39 / 50 | 0 | Strict numerical rejection |
| 08 | [Power-coordinate Color smoothing](08-amplitude-smoothing/REPORT.md) | 141 | 11 / 66 | 48 | Strict numerical rejection |
| 09 | [Log-frequency smoothing](09-log-frequency/REPORT.md) | 141 | 9 / 68 | 51 | Strict numerical rejection |
| 10 | [Smoothstep coefficient interpolation](10-color-easing/REPORT.md) | 141 | 24 / 53 | 17 | Strict numerical rejection |
| 11 | [Public-fastapprox sinh alpha](11-alpha-approx/REPORT.md) | 141 | 52 / 70 | 29 | Strict numerical rejection |
| 12 | [Double exp2 amplitude](12-exp2-amplitude/REPORT.md) | 141 | 8 / 5 | 0 | Strict numerical rejection |
| 13 | [Explicit envelope FMA](13-envelope-fma/REPORT.md) | 141 | 0 / 0 | 0 | No measurable output benefit |
| 14 | [Normalized Fatness decode](14-fatness-decode/REPORT.md) | 141 | 7 / 23 | 1 | Strict numerical rejection |
| 15 | [Normalized Color decode](15-color-decode/REPORT.md) | 141 | 0 / 0 | 0 | No measurable output benefit |
| 16 | [Float attack coefficient](16-attack-float/REPORT.md) | 141 | 38 / 32 | 0 | Strict numerical rejection |
| 17 | [Double expm 1 release](17-release-expm 1/REPORT.md) | 141 | 32 / 38 | 19 | Strict numerical rejection |
| 18 | [Exact short-initial-idle recovery](18-short-wake/REPORT.md) | 165 | 13 / 0 | 0 | Promising; see fixed-source follow-ups |
| 19 | [Bilinear measured-HP rate warp](19-hp-warp/REPORT.md) | 157 | 6 / 2 | 2 | 6/8 off-anchor improvements; 2 regressions |
| 20 | [Off-anchor public scalar](20-offrate-scalar/REPORT.md) | 157 | 0 / 8 | 5 | Strict numerical rejection |


## Other useful findings

The Gain±36/inverse prototype increases the v 9 reference cohort's 1e-6 FS passes 4/16→12/16. At 48 kHz the+36 dB maximum error changes.185407→2.98e-8 FS. However, seven small overlap RMS regressions remain, and expanding the range changes normalized automation/legacy-state interpretation. Its actual VST3/wrapper migration path was not validated here. It is not included in the review fix.

The bilinear HP-warp prototype improves six of eight 88.2/192 kHz cases and adds two numeric passes, but both 192 kHz quiet multisines regress. This is a useful partial rate-generalization result, not an accepted selective correction. No per-rate exception was added after seeing outcomes.

The Color-state alternatives worsen multiple tests; mathematically equivalent double reformulations mostly change only rounding, or nothing at all. The large remaining Color response/phase/history and combined-automation errors are not solved by these trials. Main's±24 Gain range and off-anchor limitations also remain.

## Independent audit and preservation

The coordinator independently recomputed every primary full stereo RMS/max from 5622 saved native output arrays across all 20 agents. A separate audit recomputed 1482 final baseline/candidate recording scores plus 36 actual-plugin scores, checked all 741 final/scalar word matches, and decoded all 350 planar SDKcallback outputs to verify exact scalar containment and 25 timing summaries. That totals 7140 rescored complete outputs, including reused controls/repeated models; it is not 7140 independent validation conditions.

- [Primary audit](COORDINATOR-METRIC-AUDIT.json), reproducible with audit_completed.py.
- [Final candidate/actual/ABI audit](COORDINATOR-SHORT-WAKE-AUDIT.json), reproducible with audit_short_wake.py.
- [Original-source preservation](SOURCE-AUDIT.json): all 128 inventoried source/document files unchanged; originalmain HEAD/status unchanged.
- [Machine-readable experiment summary](EXPERIMENT-SUMMARY.json).

All primary scores retain complete original stereo frames, prefixes, events and tails, with no fitted gain, normalization, alignment or trimming. Matched physical Gain is explicit when comparing different parameter ranges. The 18 fresh native predictions were locked before new licensed-reference captures. An inherited fresh execution-helper snapshot was hashed after capture; model/data/protocol pins were prospective. That software-provenance limit is preserved, not relabeled as fully preregistered software validation. Final optimization/construction/timing and actual-plugin software are separately prospectively frozen.

Earlier failures remain: too-short outer command timeouts, missing compiler include paths, an initial missing-PIL environment, and the independent coordinator's initial incorrect assumption of interleaved rather than planar SDK PCM. Decoder correction changes storage interpretation only, with full callback rate/prefix/repeat/model mapping; no audio is shifted or fitted. The original failed audit source and correction note are retained. Independent review's initial executor-order blocker is preserved alongside its closure after stronger checks were frozen before the final timing runs.

Every numbered folder contains a report, source/patch, protocol/freezes, exact build commands, records, all raw metrics/regressions and indexed output files. No proprietary source/disassembly or sealed/reserved data was used. Generated WAVs, arrays, libraries and callback PCM remain local; source/text can be archived with their hashes. Historical absolute paths are retained for provenance; reproduction needs original local dependencies/data or an explicit path-remapping procedure.

The review source is a development change only. It does not claim complete sonic identity, audible equivalence under every signal, a binary release or hardware deployment.
