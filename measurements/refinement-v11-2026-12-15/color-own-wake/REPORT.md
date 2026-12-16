# Rejected isolated first Color wake hypothesis

The isolated own-first-Color-wake hypothesis is rejected by four of its five frozen gates. It leaves the target44100 delayed-jump maximum unchanged at `.967933502048254`FS and slightly increases that record's complete RMS. No production change, follow-up retune, holdout scoring or candidate deployment follows.

The baseline refactor passed first: pinned current209 native output, refactored native output and retained actual H2 golden words agree exactly on all822 conditions. This validates the scheduling refactor on the complete declared training set before the variant is interpreted.

## Scope and containment

The822 existing conditions are750 static-grid recordings,36 main automation recordings, and36 odd-block automation controls:786main plus36block63. They cover44.1/48/96k and immediate/eight-second delayed audio. The32off-grid cohort and repeat records are excluded. All1,082,388,776 interleaved channel words participate in complete raw scores, including original zero prefixes, startup, events and tails. No alignment, normalization, fitted gain, latency shift or trimming is used.

The only variant change is a first snap on Color's own first active chunk instead of the earlier raw-input activation. A private flag is consumed once, including an active C0 interval, and resets only with DSP reset. The double target formula/BW, absolute interpolation, audio kernel, clocks, always-running control/coefficient updates, gates, HP stages, scalar/compressor/limiter graph, public parameter encoding and accepted H2 bridge remain unchanged. `POST-FREEZE-REVIEW.md` records the actual generated-source/state audit.

The root built ARM Mac native libraries and ran native prediction arrays. Comparisons use the benchmark's already-recorded actual H2/reference VST3 audio. No new actual candidate VST3 was built/rendered and no new reference recording occurred in this experiment. All822 variant WAVs are retained. Under the frozen retention rule, exact baseline/refactor PCM aliases the retained actual golden words after its equality proof; there were no baseline/refactor failures requiring additional WAVs.

## Frozen gate results

| Gate | Result |
|---|---|
| Every record's max/RMS increase ≤1e-6FS and no old peak-pass loss | Pass |
| Overall822 mean complete RMS does not increase | **Fail** |
| Every one of18 cohort means does not increase | **Fail** |
| Target44100 delayed-jump complete maximum strictly improves | **Fail** |
| Target44100 delayed-jump complete RMS strictly improves | **Fail** |

Overall mean complete RMS changes from `.0003381148003107577` to `.0003381148304611956`FS. This is a small increase, but the mean criterion was strict and remains failed. The tolerance gate passing does not waive the four other requirements.

The target retains its maximum at absoluteframe353175/liveframe151, right channel,86frames after the last tightly spaced early request. Complete RMS increases from `.018129300643019583` to `.01812932725467071`FS, a `2.6611651125774127e-8`FS regression. Its variant first100ms still reaches the same .967933502FS maximum; the post100ms maximum remains `.008567571640014648`FS. The conspicuous burst is not repaired.

## Every changed result, ties and regressions

All822 complete-record maxima tie. Of822 RMS scores,819 tie, two improve, and one regresses. Exactly819 variant raw output hashes equal the baseline golden raw hashes; the only three changed WAVs are below. All750 static-grid outputs, including the persistent96k Color25 failures, remain byte-identical to baseline.

| Condition | Complete peak FS before/after | Complete RMS FS before → after |
|---|---:|---:|
| 44100 immediate jumps, block128 | .006920874118804932 / same | .0003692723675174014 → .0003692714535218129 |
| 44100 immediate jumps, block63 | .006920874118804932 / same | .0003692723675174014 → .0003692714535218129 |
| 44100 delayed jumps, block128 | .967933502048254 / same | .018129300643019583 → .01812932725467071 |

There are no strict maximum regressions and one strict RMS regression. The unchanged complete1e-6 peak-pass count is78/822; the unchanged combined peak/relative-RMS count is73/822. No complete recording is bit-identical to the reference, before or after. These are numeric corpus counts, not sonic-similarity percentages or audibility claims. Every per-record raw metric, strict regression and tie remains in `RESULTS.json`; nothing is omitted because a delta is small.

## All18 cohort means

| Kind/family | Rate | History | Block | Records | Mean complete RMS FS before → after | Nonincrease |
|---|---:|---|---:|---:|---:|---|
| Main automation | 44100 | Delayed | 128 | 6 | .003307064842215912 → .0033070692774911 | **Fail** |
| Main automation | 44100 | Immediate | 128 | 6 | .0004661743144487771 → .000466174162116179 | Pass |
| Main automation | 48000 | Delayed | 128 | 6 | .0004795040919761783 → same | Pass |
| Main automation | 48000 | Immediate | 128 | 6 | .0006870197825121736 → same | Pass |
| Main automation | 96000 | Delayed | 128 | 6 | .0013762613957698704 → same | Pass |
| Main automation | 96000 | Immediate | 128 | 6 | .002608721703259334 → same | Pass |
| Main grid | 44100 | Delayed | 128 | 125 | .000008691137006760497 → same | Pass |
| Main grid | 44100 | Immediate | 128 | 125 | .00001959832064604175 → same | Pass |
| Main grid | 48000 | Delayed | 128 | 125 | .000009172291995685172 → same | Pass |
| Main grid | 48000 | Immediate | 128 | 125 | .000022393398420123455 → same | Pass |
| Main grid | 96000 | Delayed | 128 | 125 | .000029960506512850726 → same | Pass |
| Main grid | 96000 | Immediate | 128 | 125 | .0014106711127479922 → same | Pass |
| Odd-block automation | 44100 | Delayed | 63 | 6 | .00040055389251207976 → same | Pass |
| Odd-block automation | 44100 | Immediate | 63 | 6 | .0004661743144487769 → .00046617416211617874 | Pass |
| Odd-block automation | 48000 | Delayed | 63 | 6 | .0004993701067249085 → same | Pass |
| Odd-block automation | 48000 | Immediate | 63 | 6 | .0006870197825121736 → same | Pass |
| Odd-block automation | 96000 | Delayed | 63 | 6 | .001475000726904003 → same | Pass |
| Odd-block automation | 96000 | Immediate | 63 | 6 | .0026087217032593336 → same | Pass |

## Provenance and independent verification

- Source/harness/data freeze: `bd02f7e881b1be4ee11554108fd4b8130347314f645c70d5e71d113e1798fa6c`.
- Compiled-before-output receipt: `bd95f54fedef733996de380ad2a2f9b334c63c23d89b162993238fad36b07e60`.
- All822 exact baseline/refactor proof: `2cdc7d4bc9092de132afe434f8c2516765a6e8b083ff257a8011405ee29c8b3c`.
- All822 retained variant outputs: `7d5c41cfadfe99992073c463299ff7bb30d604003eec47352907933fb5e5e312`.
- Complete results: `9c5af108d7c4389bda6853ff15a6421b74470e9f27713852662fef0d05361ad1`.

The separately frozen auditor in `../color-own-wake-audit/` reports PASS with zero issues. It independently checked all822 candidate/golden/reference hashes, formats and finite values, bound all822 parity proofs to retained raw golden bytes, and recomputed all raw/phase metrics, counts, regressions, ties and gates. Its parity review does not rerender the unretained exact baseline/refactor arrays; it verifies their recorded raw hashes/equality proofs under the frozen alias rule. The audit loaded no DSP and used no holdout.

The tested standalone timing change is rejected. That does not establish which different mechanism causes the startup error, nor invalidate measured stage-specific first-wake behavior under other arithmetic. No target, audio precision or schedule is adjusted in response to this rejection.
