# Independent own-wake trial audit: verified rejection

**Audit PASS, zero discrepancies. The candidate remains rejected.** Independent
complete raw scoring reproduces every trial decision: only one of five frozen
aggregate gates passes. The per-record tolerance/pass-loss gate passes, while
overall mean RMS, the18-cohort condition, target maximum improvement and target
RMS improvement fail. No criterion, source or failed case was revised.

All822 maximum errors are unchanged. RMS improves in two recordings, regresses
in one and ties in819. No old1e-6FS peak pass is lost. Peak passes remain78/822,
combined numeric passes73/822, and complete reference-word matches0/822 for
both baseline and candidate. Passing the tolerated per-record increase bound
does not override the four failed gates.

| Frozen aggregate gate | Independent result |
| --- | --- |
|All822 per-record max/RMS increases<=1e-6FS, no peak-pass loss|Pass|
|Overall822 mean RMS nonincrease|Fail|
|All18 cohort mean RMS values nonincrease|Fail:17/18 pass|
|Delayed44.1k jumps complete maximum strictly improves|Fail:unchanged|
|Delayed44.1k jumps complete RMS strictly improves|Fail:worse|

Overall mean recording RMS increases from
**.00033811480031075753 to.00033811483046119534FS**. The sole worsening cohort
is main/automation/44.1kHz/delayed/block128, whose six-record mean increases from
.003307064842215922 to.0033070692774911105FS. All remaining cohort means are
unchanged or lower. Every cohort and all822 raw/phase scores are retained in
RECOMPUTED-RESULTS.json.

Only three RMS scores change:

| Recording | Baseline RMS FS | Candidate RMS FS | Difference FS |
| --- | ---: | ---: | ---: |
|main-r44100-immediate/automation_jumps|.00036927236751740087|.0003692714535218123|−9.139955885781141e-10|
|odd-block-r44100-immediate/automation_jumps|.00036927236751740087|.0003692714535218123|−9.139955885781141e-10|
|main-r44100-delayed/automation_jumps|.018129300643019645|.018129327254670775|+2.6611651129243574e-8|

The declared macro target's complete maximum remains
**.967933502048254FS**, at original frame353175/right, or live frame151.
Its candidate first100ms maximum is the same; first100ms RMS is
.21830788958658165FS. The separate post100ms diagnostic maximum is
.008567571640014648FS and RMS.0004980162725066949FS. These phase diagnostics
do not replace the complete recording score or remove its prefix/startup.

## Independent evidence and scope

The auditor was frozen while candidate renders, candidate RESULTS.json and
OUTPUTS-FROZEN.json were still absent:

- Auditor freeze414fe94aceb58bb19be7311c6b2f4ebac996f6fb77cf78383a3e7483ef329f71.
- Root trial source freezebd02f7e881b1be4ee11554108fd4b8130347314f645c70d5e71d113e1798fa6c.
- Independent audit7ce933cc67c871cc8c6af48507bff3c76fb62f7cb32506453e412237cbb93fb5.
- Recomputed scores2e863f6127bace18250ff3a49872641597453cbd09cf32c917cc42d39abff06e.

After the parent reported all822 variant outputs complete, the frozen auditor
bound the completed parity/output/result receipts, rehashed frozen sources,
artifacts and inputs, and reread all822 candidate/actual-golden/reference
recordings. Shapes, rates, finite float32 stereo data, file hashes and raw audio
hashes verify. It independently scored **1,082,388,776 candidate channel words**.
It never imports the trial runner/preparer, loads a plugin/library, renders
audio, or scores a holdout. Selection remains786 main grid/automation and36
odd-block automation recordings, with zero holdouts/repeats.

RMS uses an independent reduction:65536-value C-order chunks, per-chunk
`einsum` squared norms and compensated `math.fsum`, instead of the trial's
whole-array `mean(d*d)`. Maxima, locations, exact word counts, pass flags,
strict regression/tie membership and gate decisions all agree. Only small
RMS scalar/delta numerical tolerances, declared before candidate output,
account for changed summation order; no gate or strict decision is relaxed.
All complete/phase scores, before/after deltas, pass losses,
all18 cohort means and the macro target are independently reconstructed.

All822 reported native/refactor/golden parity proofs are verified against
the raw bytes of the retained actual goldens: each recorded native/refactor/
golden raw hash equals the independently recomputed golden raw hash, with zero
reported parity error and exact record coverage. Under the root's frozen
retention rule, exact native/refactor outputs alias those goldens. This auditor
does **not** independently rerender the unretained native/refactor PCM arrays;
it verifies all recorded equality proofs and their source/artifact bindings.

The trial is one general first-Color-wake snap hypothesis, tested on reused
benchmark data. Its failure rejects that frozen mechanism as an improvement;
it neither identifies the remaining Color cause nor establishes complete
reference identity. The current raw209/UI21 runtime, controls, Git, installed
plugins, MPC and public release state remain unchanged by this audit. No
retune, additional candidate/model output or device action was performed.
