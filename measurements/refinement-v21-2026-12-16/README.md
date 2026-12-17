# V21: short-silence accuracy improved; replay cost blocks promotion

The accepted canonical DSP is still the H2 correction committed and pushed as `74a41459e2fe61e1b23364b6e621b45af96271ea`, raw SHA `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`. This iteration preserves an isolated H3 research candidate, its complete measurements and a new Color discriminator. It does not promote H3, change a plugin version, install anything or publish a release.

## Audio result

H3 reconstructs initially dormant Gain and compressor controls by replaying the inherited Float32 recurrence toward their current targets for each stage's preceding quiet samples. Normal current-chunk smoothing follows. H2's one-second expiry behavior remains unchanged. The one model is `6992c4cf69319d091e82a9c26aaf1653ecc0df0eb93c41a1ebe97da2522765b2`; no fitted delay, gain, normalization, waveform correction or endpoint/history table is used.

All 994 established recording entries pass the prospective nonregression/preservation gates and all 341 mean groups; 972 complete outputs remain word-identical to H2. All eighteen required short-prefix conditions improve both complete peak and RMS errors by at least 1%. All 48 additional reference recordings pass their prospective gates and eighty mean groups. Both native prediction sets were locked before new reference acquisition. Overlap anchors, A/B repetitions and known suffix content remain explicitly identified.

For example, after 256 silent frames at 44.1 kHz, combined-control peak error falls from 0.726358 to 0.009374 FS and RMS error from 0.017907 to 0.000301 FS. At 8,192 silent frames, peak falls from 0.967934 to 0.008568 FS and RMS from 0.026703 to 0.000498 FS. These remain nonzero errors, not sample identity. [Full audio report](H3-AUDIO-RESULTS.md) retains representative Gain-only results and all evidence pointers.

An independent implementation reproduces every complete pooled/channel score, exact count, gate and declared mean group for both panels with zero discrepancies. The exact recurrence helper passes 1,960 construction checks. A new nine-case, 4,626-word public short-wake Gain regression passes H3 under ASan/UBSan; H2 passes the older checks and then fails specifically the new assertion. Earlier compile/sysroot and unsupported macOS LeakSanitizer startup failures remain preserved with their environment-only corrections.

## Callback cost prevents promotion

The actual SDK VST ABI benchmark times the complete in-place `processReplacing` call, including the unchanged wrapper and host callback stub. It preserves real quiet input history, all completed output bytes and all durations. Thirty fixed rate/mode/block configurations, two default lifecycle controls and seven alternating paired repetitions produce 448 fresh release captures. An additional 128 witness/release captures establish exact output parity and real initial short-wake, expiry and crossfade paths before budget timing. Only the uninstrumented release durations enter performance decisions.

The policy was accepted before timing: deadline D = actual callback frames / host rate, with no allowance for the wrapper's declared signal delay. H3 must meet D and retain at least half H2's observed headroom. Maxima retain every outlier. There are 55 passing and eight failing phase conditions; all failing conditions are initial short wakes. Every tested H2 baseline meets its deadline.

| Profile | Rate | Mode | Frames | H2 max ms | H3 max ms | Deadline ms | Result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Wrapper | 44,100 | 8x | 32 | 0.047375 | 0.508833 | 0.725624 | Headroom fails |
| Wrapper compatibility | 48,000 | 8x | 32 | 0.047500 | 0.513167 | 0.666667 | Headroom fails |
| Raw | 192,000 | 1x | 32 | 0.003666 | 0.264375 | 0.166667 | Deadline fails |
| Raw | 192,000 | 1x | 128 | 0.010959 | 0.755375 | 0.666667 | Deadline fails |
| Raw | 384,000 | 1x | 32 | 0.003417 | 0.463125 | 0.083333 | Deadline fails |
| Raw | 384,000 | 1x | 128 | 0.010375 | 0.485958 | 0.333333 | Deadline fails |
| Extreme wrapper diagnostic | 384,000 | 8x | 32 | 0.053500 | 3.013250 | 0.083333 | Deadline fails |
| Extreme wrapper diagnostic | 384,000 | 8x | 128 | 0.190583 | 3.142250 | 0.333333 | Deadline fails |

All other tested phase conditions pass, including the tested 44.1 kHz/4x default, ordinary expired wake, active processing and default crossfade. This is a bounded native ARM Mac screen, not Cortex-A17/A55 or real MPC scheduling evidence. The extreme 384 kHz/8x profiles exercise the generated core cap, not an MPC hardware operating mode. No failing row is removed or redefined.

The fixed stress fixture's 3.072 MHz witness counts 193,718 Gain, 196,178 makeup and 317,259 threshold recurrence steps before exact target absorption. The computation is the next optimization target. A replacement must prove equivalent Float32 results, preserve signed-zero/current-sample/own-stage semantics and pass the complete audio and timing gates, including shorter prefixes that could become slower than this fixed stress condition. Approximate powers, caps, per-setting tables, added latency or changing supported modes are not accepted substitutes.

The current candidate was built natively with matched SDK release `-O2` recipes; its witness and timed artifacts remain separate from the strict CLT `-O3` audio model and sanitizer tier. The proposed ARM cross-build stage and JUCE Mac VST3 rebuild were not executed after the performance screen blocked promotion. Canonical and installed plugins remain unchanged by H3.

## Latency and Color

The exact original 108 probe/control recordings reproduce all 54 historical H2 onset dictionaries and put every H3 significant response at its known input frame. Every H3-minus-H2 significant onset offset is zero. No threshold search, shift, fitted alignment or sample correction occurs. These onset controls do not expose declared plugin latency or physical I/O latency. Actual SDK ABI captures independently retain raw declared latency 0 and wrapper declared latency 32. CPU deadline, EQ phase, error-peak time and audio transport delay remain separate measurements.

The fixed Color 25% right-polarity experiment flips every RIGHT input Float32 sign bit, including zero, while preserving every LEFT word, control, event and time coordinate. All native predictions, current V20 original reference caches, A/B controls and the older tiny first-pulse/history contrast reproduce exactly. All twelve reference LEFT variant pairs, matched-zero differences and tiny history contrasts remain word-identical. This null excludes only that sign-sensitive cross-channel explanation. Low-Color/state/numerical discrepancies remain unresolved; no Color DSP change is accepted.

## Evidence and status

- [Complete audio results and source limits](H3-AUDIO-RESULTS.md)
- [Known-set independent audit](control-wake-catchup-independent-audit/COMPLETE.json)
- [Additional-set independent audit](control-wake-catchup-fresh-independent-audit/COMPLETE.json)
- [Public short-wake regression](control-wake-short-regression/evidence-attempt3/VALIDATION.json)
- [Causal-onset results](control-wake-catchup-latency-check/analysis/ONSET-RESULTS.json)
- [Complete callback budget results](control-wake-catchup-performance-execution/BUDGET-RESULTS.json)
- [Independent performance source review](control-wake-catchup-performance-review/independent-source-review/REVIEW.json)
- [Color polarity result](color-next-discriminator-review/analysis/RESULTS.json)

The [archive map](ARCHIVE-MANIFEST.json.gz) records physical compressed names and exact logical hashes for larger reports; [retained local artifact hashes](RETAINED-LOCAL.json.gz) identify excluded data and binaries. Raw audio/arrays, callback buffers, plugin binaries, compiler caches and build objects remain local and are hash-inventoried. Earlier V17–V20 evidence is unchanged. The unused Color v2 preparation, source-review correction and failed test environment attempts are preserved. No reserved validation response data, proprietary source or disassembly is used. Sample identity and readiness for a full release are not established.
