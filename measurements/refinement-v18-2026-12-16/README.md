# Iteration 18: rejected rounding composition and full-waveform examples

Accepted raw/Desktop remains **0.2.9**, MPC remains **0.2.21**. No runtime improvement or sample identity is established. All primary accuracy comparisons retain complete original stereo recordings at their recorded level and sample positions, including prefixes, parameter changes and tails, without alignment, trimming, padding, normalization, gain fitting, delay fitting or trace correction.

## One complete rounding composition: rejected

The [source candidate](coefficient-audio-composition/README.md) combines the already rejected V16 normalized Float-current/current-origin Double-delta coefficient ramp with V15's Float DFI/FMA non-unity Color fallback. It preserves exact unity handling, original stage guards and the unknown-rate Double path. Targets, control smoothing, global32 clock, Gain, highpass, parameters and product versions stay at canonical209. This is one fixed whole-runtime composition, not a target/precision grid. The conditional motivation was the measured V17 public first-output steps and earlier C1 Float-kernel evidence; neither establishes a private implementation.

The complete source reverse-projects to canonical raw209. Source model `5f6e5d7d…` was independently reviewed, frozen with107 source/toolchain/runtime pins, then compiled once with strict accepted CLT flags. The library `4cbd45af…` was loaded for exactly one930-record known-data trial; accepted-H0 cached output/proofs were reused after hash checks, without a baseline rerender. All1,310,264,056 candidate sample words and every regression remain retained locally and hash-bound.

**All nine prospective gates fail.** Mean full-record RMS error rises from0.0002993838743579768 to0.0005522339564524213 FS. There are349 per-record guard failures,456 strict peak regressions,494 strict RMS regressions and4 lost prior peak passes. All four mandatory96k immediate low-Color targets worsen. Twenty of38 full cohorts and19 of26 individual field groups exceed the fixed allowance. Maximum absolute target magnitude error grows0.2579823992545508→0.5401359785978115 dB; phase error grows1.5161202522170765→3.1785423774239807 degrees. Signed extrema and all1536 response rows remain retained; there is no opposite-tilt rescue or threshold adjustment.

See [full result report](coefficient-audio-broad-checks/REPORT.md), [raw result/lock provenance](coefficient-audio-broad-checks/REPORT-RECEIPT.json), [independent source review](coefficient-audio-composition-review/SOURCE-REVIEW.md), and [independent rejection audit](coefficient-audio-composition-review/DATA-REVIEW.md). The latter checks all930 output hashes, every result flag/aggregate/cohort and all1536 signed response rows, plus complete PCM metrics for eight decisive witnesses; it does not claim every930 PCM score was independently recomputed.

Earlier exact/coefficient/broad failures remain failures. The rejected composition does not receive new actual VST3/MPC builds, causal-onset validation, heldout reference renders or promotion. The V16 locked72 fresh cases remain unrendered; the32 reserved off-grid settings and C.067 recordings remain unread.

## Full-waveform comparisons requested by the user

The [waveform gallery](waveform-charts/README.md) shows the **accepted** core against its reference, not the rejected trial. All930 accepted baseline records are ranked in [the selection packet](waveform-chart-selection/SELECTION.json), with both complete peak/RMS rankings retained. The four displayed examples intentionally distinguish post-hoc stress cases from one centered-controls example; the input is a synthetic sweep/noise/keys/transient benchmark, not real music.

| Example | Complete stereo peak error FS | Complete RMS error FS |
| --- | ---: | ---: |
| 96k static F50/C25/G0dB, known weak setting |0.059873998165130615|0.007937552459817263|
| 44.1k delayed rapid multi-control stress, worst of930 |0.967933502048254|0.0181293006|
| 96k F100/C25/G+36dB, extreme-Gain stress |0.11674286425113678|0.014240506440888165|
| 48k F50/C50/G0dB, coordinate-chosen centered controls |0.00008821487426757812|0.000006579806662549149|

Full LEFT/RIGHT views use the same FS axis for both products and min/max bins that include every source frame and preserve all extrema. Difference plots show actual Float64 FATSTACK−reference values on a separately labeled axis with explicit visual magnification. A fixed50ms worst stereo-RMS window and a256-sample peak window supplement the full record at original timestamps. No audio was rescaled to draw the charts. The centered case's residual axis is magnified by about11206×, which is stated explicitly.

[Independent waveform review](waveform-display-review/REVIEW.md) verifies all four original input/PCM/file hashes and exact accepted209 payload proofs, full/per-channel metrics, peak witnesses, every4096 bin/49152 bounds, all frames/extrema, both zoom-selection rules and every figure/PDF hash. These sample differences do not by themselves establish audibility or a similarity percentage.

The automated stress residual's largest peak is151 frames after the declared live-input boundary, not evidence of151-sample transport latency. Error-peak times and response/control behavior remain separate from measured causal onset. Earlier onset tests are preserved; these charts make no new onset claim and apply no compensation.

## Off-grid phase work: preparation only

The [phase proposal](color-event-phase/README.md) retains the V17 age set at Color event phases240000/240013 with matched empty-event callback cuts. The historical frozen host's exact source-at-compile chain could not be proved from co-listed old hashes, so a source-bound arm64 host-only rebuild was planned. No configure, public helper compilation, host compilation, phase input, phase executor, phase model prediction or phase audio rendering occurred.

[Stage A](color-event-phase/owned-host-build/stage-a/STAGE-A-RECEIPT.json) completes symlink-aware public source/SDK/compiler/CMake/tool inventories with two identical passes and an [independent metadata review](color-event-phase-review/STAGE-A-INDEPENDENT-REVIEW.json). Seven unrelated CLT Python/crashlog links remain explicitly bounded, not silently omitted or a claim of universal environment closure. One derived directory-symlink table needed five prefix-range corrections; the prior table and unchanged complete base inventories remain preserved. The phase-owned host output directory remains absent. This prepared measurement is not claimed executed or accepted.

## Operational chronology and preservation

Source preparation initially mislabeled five SequenceMatcher non-equal opcodes as unified patch hunks. Current metadata correctly distinguishes four unified patch hunks from five `autojunk=False` opcodes; old metadata and the original bookkeeping failure remain exact. Candidate code did not change. Root's first precompile freeze attempt called an older runtime auditor tied to the previous Git checkpoint; the guard rejected before any freeze/build and a dependent builder stopped on the missing GO. That operational mistake is preserved. Root then verified all57 current worktree/mode and committed5557 runtime blobs against the immutable accepted-runtime receipt before the successful source freeze/compile. No scientific gate changed.

All57 protected production files remain exact accepted bytes/modes. No plugin install, MPC restart, release/catalog publication, other-chat message or Git configuration change occurred. Research commits use command-only unsigned signing under the user's task approval. Binary audio/libraries/PDF/PNG stay local with hashes; source, licenses, standalone SVGs, every failure and lossless large-text aliases are retained for check-in.
