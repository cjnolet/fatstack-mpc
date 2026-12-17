# H2 latency: source assessment and conditional plan

Source inspection finds **no added transport buffering in H2**. The physical patch snaps Gain and compressor controls on an expired stage's wake; bookkeeping advances asleep quiet counters. The remaining diff relocates existing smoother calculations to their own stage. It adds no audio delay, queue, lookahead buffer, output-index shift or reporting change. The candidate model writes `context.outputs[ch][offset+n]` at line 429. Its bridge is exactly the accepted bridge (`cb6e6377…`), preserving matching input/output indices at lines 47–61. Exact source paths, hashes and locations are recorded in `SOURCE-ASSESSMENT.json`.

The existing gate scans at most 64 samples before deciding a whole chunk's activity. A new control snap can therefore alter waveform amplitude, envelope or tiny pre-pulse floor within that existing scheduling model. This is not a new fixed audio delay. Structural inspection predicts no additional buffering; it does not measure the built candidate's onset, host or device latency.

## Public reporting

The native `render_schedule` API exposes status/audio only. It cannot report plugin latency. The desktop processor passes current buffers directly to the core and has no `setLatencySamples` call (`desktop/PluginProcessor.cpp:66–92` in the authoritative checkout). The offline VST host queries actual JUCE `getLatencySamples()` after prepare/reset at `desktop/OfflineRender.cpp:288`, records `files[].latency_samples` at line 352, and disables compensation at line 376. Its current single query does not test dynamic reporting changes.

The SDK defaults `PluginInfo.latencySamples` to 0, maps it to VST2 `initialDelay`, and exposes `setLatency` plus `audioMasterIOChanged`. H2 changes none of these paths. If H2 passes the sonic gates, verify reported latency using its actual built VST3 before/after prepare/reset and representative control changes; source predicts unchanged raw reporting of 0 but is not a new measurement.

MPC UI21 is a separate wrapper contract: it declares 32 samples and retains dry/wet/FIR history (`mpc-skin/plugins/Fatstack/src/Fatstack.cpp:14,82–83,98` in the authoritative checkout). H2 does not alter that wrapper. MPC physical I/O and DAW/audio-interface round trips remain unmeasured here.

## Conditional onset regression, after sonic acceptance

Reuse the admitted V15 latency study's exact frozen inputs and reference caches, with a separately authorized H2 render. There are 54 conditions: 44.1/48/96 kHz × blocks 64/127/128 × Color 0/25/100% × cold/warm, Fatness 0 and normalized Gain .5. A LEFT pulse of 1/16 FS occurs at sample 17 cold, or `2Fs+17` with a warm RIGHT 1 kHz guard. The matched control omits only the pulse.

Retain every original stereo sample for primary sonic scores. Separately compare pulse/control differences at the known input frame with the existing fixed 6.25e-9 FS onset threshold. Retain exact first differences, all pre-onset counts/max/RMS, absent/early/late flags, both channels and peak locations separately. Do not fit shifts, cross-correlate for alignment, trim, pad, normalize or compensate latency. Nonlinear linked dynamics make this a signal/history-specific perturbation test; later peaks, phase and local group delay do not establish transport delay.

Historical V15 metadata reports host latency 0 for all 108 actual FATSTACK files and all 108 reference files, and significant onset offset 0 in all 54 conditions. Reference cold prefixes retain tiny differences (maximum 5.039e-16 FS); cold 44.1 kHz peaks occur 329–366 samples after onset. These are historical observations, not new H2 results. The neutral Gain/Fatness coverage does not validate H2's nondefault idle snaps by itself.

The 32-record Gain-prefix panel keeps its full raw original-coordinate scores. It is not a matched pulse/control experiment, so first output versus suffix start is descriptive and cannot replace causal-onset evidence. Additional nondefault-Gain onset checks should reuse admitted matched pulse/zero controls only where identical-history/only-pulse-difference provenance is established. No new panel, acquisition or executor is prepared here.

This assessment used source and admitted JSON metadata only. No render, reference, prepared-module import, audio/trace-array read, numerical latency calculation, candidate change, stage GO, Git operation or device action occurred.
