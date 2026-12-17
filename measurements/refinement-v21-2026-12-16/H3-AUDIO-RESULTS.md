# V21 short-silence control replay: audio validation

This is an isolated research candidate, not the canonical plugin source or an installed package. The committed and pushed H2 baseline is `74a41459e2fe61e1b23364b6e621b45af96271ea`; its raw source remains `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`.

The one H3 model (`6992c4cf69319d091e82a9c26aaf1653ecc0df0eb93c41a1ebe97da2522765b2`) reconstructs initially dormant Gain and compressor control states from their reset seeds, replaying the inherited Float32 recurrence toward the current target for each stage's own preceding quiet samples. It preserves the accepted H2 target initialization after the one-second retention boundary. Exact target-word absorption permits an early exit; no approximate power, lookup table, fitted gain, alignment, output delay or waveform correction is used. The original current-chunk smoother still supplies step N+1.

## Complete-recording results

All 994 established recording entries pass their prospective individual peak/RMS nonregression, old-pass preservation, required-word preservation and 341 mean-group gates. These are recording entries with overlaps and A/B repeats, not 994 unique parameter settings. Exactly 972 complete H3 outputs remain word-identical to H2. All eighteen required short-prefix peak AND RMS improvement targets pass. Designated fixed-target, negative-Gain, long-prefix, neutral and factorial outputs retain H2 words.

Representative A-repeat errors at 44.1 kHz follow. Both stereo channels, complete prefixes, original event/sample positions and tails are retained.

| Controls moving | Silent prefix frames | H2 peak FS | H3 peak FS | H2 RMS FS | H3 RMS FS |
| --- | ---: | ---: | ---: | ---: | ---: |
| Combined | 256 | 0.7263575196 | 0.00937402248 | 0.0179074703 | 0.000301251614 |
| Combined | 8192 | 0.9679335020 | 0.00856757164 | 0.0267033487 | 0.000497720743 |
| Combined | 32768 | 0.9679335020 | 0.00856757164 | 0.0256555133 | 0.000478190256 |
| Combined | 44032 | 0.9679335020 | 0.00856757164 | 0.0252147765 | 0.000469975412 |
| Gain only | 0 | 0.00159075856 | 0.0000762343407 | 0.0000392912925 | 0.0000141867345 |
| Gain only | 256 | 0.2090216503 | 0.0000762343407 | 0.00502445858 | 0.0000141804056 |
| Gain only | 8192 | 0.3442801964 | 0.0000762343407 | 0.00837450897 | 0.0000139882614 |

All 48 additional reference recordings pass their prospective gates and eighty mean groups. Both complete 48-output native prediction sets were locked before new reference acquisition. All reference repeat/cache controls pass without a tolerance fallback. Twenty-eight H3 outputs in this additional panel remain word-identical to H2. Prefix zero is an explicitly known overlap anchor, and the live suffix is known content; the panel adds startup-history coverage.

Independent implementations reproduce every complete pooled/channel metric, exact-word count, individual gate and declared group mean for both panels with zero discrepancies. See `control-wake-catchup-independent-audit/COMPLETE.json` and `control-wake-catchup-fresh-independent-audit/COMPLETE.json`. Primary scores are in `control-wake-catchup/executor/KNOWN-RESULTS.json` and `FRESH-RESULTS.json`.

## Construction and remaining limits

The exact replay helper passes 1,960 finite Float32 recurrence/current-sample checks, including signed zero, zero steps and expiry-edge counts. These are construction checks, not reference-identity claims. The synchronized isolated MPC core passes the prior parity/high-rate/long-idle checks and a new nine-case, 4,626-word public short-wake Gain regression under ASan/UBSan. Exact H2 passes the older checks then fails specifically the new short-wake assertion. A missing macOS SDK sysroot in the first compile command and an unsupported LeakSanitizer startup option in the next attempt are retained; correcting the build environment did not change DSP or test source.

The paired actual-ABI native performance screen is complete and blocks promotion: 55 of 63 phase conditions pass, while eight initial short-wake conditions fail. Six miss the nominal callback deadline (raw 192/384 kHz and the extreme 384 kHz/8x diagnostic); two meet their deadline but fail the prospectively required remaining headroom (44.1/48 kHz, 8x, 32 frames). All H2 baselines meet the tested deadlines. All 128 witness captures and 448 fresh release timing captures retain exact required output/FP controls; no outlier is removed. Native ARM Mac timing is not MPC Cortex hardware timing. See `control-wake-catchup-performance-execution/BUDGET-RESULTS.json` and the main V21 README.

The direct SDK release builds cover native ARM64 for this isolated candidate. ARM32/ARM64 cross-compilation and built JUCE Mac VST3 validation were not pursued after the performance screen blocked promotion. The accepted canonical H2 source and the installed MPC package remain unchanged. No source promotion, installation, restart or release follows from these research results.

Color and other small complete-recording residuals remain. The fixed Color 25% RIGHT-polarity study passes all original-cache, repeat, native-LEFT and tiny-history controls, yet all twelve reference LEFT variant pairs remain word-identical. It excludes only the tested sign-sensitive cross-channel explanation; it does not solve Color or establish a replacement topology. See `color-next-discriminator-review/analysis/RESULTS.json`.

Reference acquisition reports zero latency with compensation disabled. Primary comparisons remain unaligned. The candidate passes all 54 original causal-onset controls at the known input sample; every significant-onset offset relative to H2 is zero, and all H2 baseline diagnostic dictionaries reproduce exactly. These controls render the 108 original complete probe/control recordings with unchanged thresholds and coordinates; see `control-wake-catchup-latency-check/analysis/ONSET-RESULTS.json`. Causal onset, callback deadline measurements, filter phase and error-peak positions remain separate evidence; none supplies fitted transport delay. The wrapper's existing 32-frame declared delay is retained.
