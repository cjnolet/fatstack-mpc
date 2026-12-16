# Post-freeze source and state-call review

The actual generated sources implement the intended isolated mechanism. No source defect or unintended DSP change was found in this review. The baseline refactor still requires the full822-case exact-parity proof; source inspection does not substitute for it.

Reviewed against `FROZEN-BEFORE-BUILD.json`, SHA256 `bd02f7e881b1be4ee11554108fd4b8130347314f645c70d5e71d113e1798fa6c`:

| Source | SHA256 |
|---|---|
| Canonical209 snapshot | `094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b` |
| Generated refactor | `8b35c286d87d4e4f839730da141f8345ebed6667b50e32c4a0e574ba28a124b5` |
| Generated own-wake | `5eaae314544d0e9624e8e84532cf88ba2aae4760d8537bf3ef53805f98519c7e` |
| H2 bridge, identical in all three source locations | `cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9` |

All six inspected model/bridge files match their frozen hashes. The compiled receipt binds the refactor library `73f28fc0ba1bcefc41d2acefec580fb16cbb31d9ced827cb6295792af6719110` and own-wake library `e3e2fbdb986b1d7fb03d3c434d4f0978d702dc5d4bfb9a2280d5ca5074341d99` to those source hashes and the same source freeze. The compiler receipt reports Apple Clang21.0.0, arm64. This review reads sources and receipts; it does not load libraries or execute a stage.

## Refactor equivalence contract

The raw control loop still updates every smoothed parameter on every sample, including silence. It captures the already-updated float Color frequency/gain and the original `frameCount&31` before advancing the frame counter. It also captures the unchanged old raw `newActivation && n==0` condition. No control clock, decay, target, parameter range or event is changed.

Color scheduling is relocated to stage2 preparation. It executes for every stage2 chunk regardless of `awake`, once before either channel processes audio. Phase0 advances `colorStart=colorEnd` and calculates the unchanged double target; the captured old raw-first condition then performs the old start/end snap; the unchanged absolute double interpolation produces each sample's coefficients. Stage2 preparation does not mutate HP state, gates or other controls. Thus the refactor preserves the logical operation sequence for Color state while changing its placement relative to independent HP processing. All822 raw comparisons are the required practical proof that the movement also preserves compiler-level results.

## Only variant difference

The generated refactor→own-wake diff contains only:

1. A private `colorHasRun` boolean initialized false and reset false with DSP reset.
2. Replacement of the captured raw-first snap predicate by `awake && !colorHasRun`.
3. Setting `colorHasRun=true` immediately after that first snap.

The `awake` value is the existing Color gate's result on the output of the two HP stages. It is determined before Color coefficient preparation and before either channel processes Color. Because the flag is set in the first preparation iteration, the snap occurs at n0 of the first Color-active chunk. It does not wait for a positive Color value or the first individual above-threshold sample within that chunk. This matches the declared chunk-based first-wake contract.

Ordinary Color sleep/reentry does not reset the flag. An earlier active C0 interval consumes the first-wake flag, as intended; a later C0→positive request gets ordinary control/target updates. Global raw activation, HP startup, all six idle-gate thresholds/timeouts, global32phase, target/interpolation arithmetic, unity-aware Color sample kernel, Gain encoding, compressor/limiter scalar graph and public parameters remain unchanged.

The accepted H2 bridge is byte-identical. It still creates a fresh DSP per call, sets the complete four-parameter vector before preparation, prepares/resets through the existing sequence, and synchronizes full current controls at every host-call split. The822 record selection contains786 main grid/automation plus36 odd-block automation; it excludes holdout and repeat records. Every native event retains the full `[Output,Fatness,Color,Gain]` vector and original frame. Output remains the exact nominal0dB normalized anchor.

## Interpretation and status

The mechanism can alter startup audio-state trajectories when Color wakes after raw input, particularly fragmented44100 HP startup. It cannot be assumed to repair the retained96k Color25 transfer: absolute current-setting coefficient updates overwrite an initial snap difference after later target updates. Cross-block or own-static equality is not a target where the corresponding reference differs.

At this review's source read, the root's parity stage was running; the parity receipt did not yet exist, no variant output directory existed, and no variant result was inspected. A refactor mismatch must stop variant interpretation. Once all822 variant results exist, acceptance requires every frozen gate, including all18 cohort means and the strict44100 delayed-jump full-record improvement. This review makes no acceptance claim.

No frozen file was edited, no stage was run by this reviewer, and no production/Git/UI/device action occurred.
