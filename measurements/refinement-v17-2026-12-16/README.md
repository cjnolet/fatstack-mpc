# Iteration 17: measuring Color transition motion

This iteration measures the public first-output response after a Color change instead of selecting another held-endpoint correction. Accepted raw/Desktop remains 0.2.9 and MPC remains 0.2.21. No runtime change or sonic improvement is accepted in this iteration.

## Declared experiment

At 96 kHz and Fatness zero, Color moves from 25% to 100% at frame 240000 after one fixed right-channel history. A same-Gain event at frame 168000 is retained. A tiny left-channel pulse occurs at one of 147 prescribed ages, including age −1, dense ages 0–129 and later ages through 32767; each has a matched zero-pulse control. Quarter/eighth public Gain settings, blocks 64/127/128 and two repeats produce 1776 complete stereo recordings per role. All inputs share EOF 276900.

The primary comparison retains every original stereo sample with no alignment, trimming, padding, gain fit, normalization or trace correction. Onset relative to the known input pulse, response-peak timing and host-reported latency are distinct measurements. The first-output proxy is the raw observed first LEFT sample scaled by a prescribed power of two. It is not a literal private coefficient, and matched-zero differences remain separate diagnostics.

Native controls must pass before the actual accepted FATSTACK VST3, which must also match the native output exactly before reference rendering. Reference causal eligibility requires all declared gates and one global compatible scalar/retention family. Earlier uncertain activity cells cannot certify hot activity; their failures remain retained. Host callbacks are cut at public events and internally chunked at most 64 frames, so block 127 is normally 64+63 rather than a global 64-frame grid.

## Completed checks

The native baseline passed all eight control gates across 1776 outputs and 888 exact repeat pairs. The actual FATSTACK VST3 then matched all 1776 full native recordings exactly, including 983548800 scalar sample words, with all eight control gates and twelve public-host metadata checks passing. Combined and LEFT significant onsets have zero offset under the fixed 1e-12 FS threshold. RIGHT is invariant and has no difference onset; its zero-difference argmax placeholder is not early audio.

Reference also passes all eight original gates, including all 888 exact repeat pairs, all 1764 excited combined/LEFT significant onsets at offset zero, quiet/headroom checks and all three compatible scalar/retention families. All 36 public first-output curves are eligible under these bounded instrument assumptions.

## Observed transition

For each role, all twelve first-output proxy sequences agree across both gains, both repeats and all three host block sizes. All 24 frozen cross-block comparisons have zero word differences at all 147 sampled ages. This supports sample-age invariance for this one 96 kHz upward Color transition, event phase and history; it does not establish global buffer independence. Reference matched-zero LEFT backgrounds differ across host blocks at the sampled ages, even though those backgrounds do not change the first-output proxy words.

The reference first-output proxy is unchanged from age −1 to age 0 and then advances by these constant raw Float word increments:

| Pulse ages | Reference increments | Accepted FATSTACK increments |
| --- | --- | --- |
| 1–32 | +20 | +20 |
| 33–64 | +684 | +683 / +684 |
| 65–96 | +760 | +760 / +761 |
| 97–128 | +828 | +827 / +828 |

The frozen increment summaries include the predecessor-to-first boundary; these ranges explain the within-span observations without changing those summaries. This is a public-output rounding distinction, not a direct observation of private Float coefficients. All 147 sampled reference/H0 proxy words differ, including an initial reference proxy of 1.0012364387512207 versus H0 1.0012388229370117. Both continue evolving for thousands of samples; this is not evidence for an immediate switch or a ramp whose length equals the host buffer.

Full unaligned H0/reference peak errors span 0.00013146545461495407–0.00026293090922990814 FS. Complete RMS errors span 1.6001092079702642e-5–3.178924609774684e-5 FS. Much of this score is the shared prior Color-25 history; the worst post-step peak error is 3.365744305483531e-8 FS. These are baseline diagnostics, not an improvement claim, and different duration/guard inputs cannot be used to claim a lower error than earlier studies.

The data motivate a controlled off-grid event-phase measurement before choosing a new update law. The previous broadly rejected Float-current model remains rejected; constant steps in this one public proxy do not identify all coefficients, target math or audio state. No endpoint table, opposite-tilt correction, precision grid, fitted audio delay or production candidate follows from this study.

## Operational records and plots

The original reference command timed out at 600 seconds after five full jobs and 142 files of the sixth. Its exact timeout/process-stop evidence and the entire partial sixth directory are preserved. A separately reviewed continuation retained the first five jobs and rerendered the whole sixth job from a fresh process with the same frozen command/settings. It did not combine case subsets. New byte anchors for the original five jobs are explicitly post-timeout anchors, not retroactive pre-timeout proofs. An initial mistyped continuation authorization hash stopped before import or mutation and remains recorded.

The optional chart stage initially lacked matplotlib. Original raw results and the failure remain exact. [Plot follow-up](plot-followup/PLOTS-COMPLETE.json) uses unchanged frozen plot source with isolated temporary dependencies and the original SDK NumPy; it preserves the analysis receipt and scientific scores. PNG/SVG figures remain local. Some long plot labels crowd the axes; the raw tables and interpretation provide the precise values.

All 57 protected runtime files remain unchanged. No plugin install, MPC restart, release or catalog publication occurred. The sealed V16 fresh validation inputs remain unrendered.

See [frozen protocol](color-transient-feedthrough/PROTOCOL.json), [questions declared before outputs](QUESTIONS-BEFORE-OUTPUT.md), [independent source review](color-transient-feedthrough-review/METHOD-REVIEW.md), [native data audit](color-transient-feedthrough-review/DATA-AUDIT-NATIVE.md) and [source-only interpretation limits](color-transient-interpretation-review/INTERPRETATION.md), [final interpretation](color-transient-interpretation-review/FINAL-INTERPRETATION.md) and [independent results audit](color-transient-feedthrough-review/DATA-AUDIT-RESULTS.md).

## Additional spectrum charts requested by the user

The [spectrum gallery](spectrum-charts/README.md) replots all 72 measured quiet-probe V14 setting combinations, including Color zero, absolute response overlays, explicit magnitude-error panels, a Color/C0 overview and separate phase errors. It retains both periods and all stability failures. These charts visualize existing accepted-core recordings; they are not a new sonic improvement or validation suite. Standalone SVGs and sources are retained; local PNG/PDF exports are hash-bound.
