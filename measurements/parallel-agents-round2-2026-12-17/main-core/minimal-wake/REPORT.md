# Minimal accepted control-wake backport to current main

**Passes the separately frozen114-record selection screen. Product promotion is not yet established.** This private candidate ports only the accepted V20 long-idle Gain/Fatness wake semantics to main raw206. All main parameter ranges/IDs, scalar/audio/filter/limiter arithmetic, UI and wrapper code remain unchanged.

The preceding whole-H2 experiment remains mixed and failed under its original gate. This successor was separately declared and frozen after the discrepancy localized a previously accepted control-wake mechanism; it does not relabel the prior failure or fit a recording-specific correction.

## Exact patch

While a stage is asleep, accumulate its quiet sample count. Before its own input wakes Gain or compressor after at least one second, seed that stage’s Gain or makeup/threshold smoother to its current targets. Advance the same original Float32 recurrence per sample at the stage. This leaves unrelated controls and audio math intact. The quiet clock follows each existing stage gate and existing host subchunks; there is no replay loop, new delay, per-setting table or optimized helper.

`H1.patch` is the complete unified diff against current main. H0 SHA256 is9c72481e63c43d46464f505d1c66c8c77d53a969e8f23e757bda0c4c999a6812. H1 SHA256 isbebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd.

## Full raw stereo outcome

| Known factorial witness, Gain held0dB | Main peak FS | Candidate peak FS | Main RMS FS | Candidate RMS FS | RMS reduction |
| --- | ---: | ---: | ---: | ---: | ---: |
| factorial16/A/gain_held_0dB | 0.35750156641 | 0.0117322802544 | 0.00441577957437 | 0.000509206032199 | 88.468491% |
| factorial16/A/color_gain_held | 0.345654308796 | 6.6876411438e-05 | 0.00426948275027 | 1.08979497343e-06 | 99.974475% |

All114 complete original recordings pass strict peak/RMS nonregression and numeric-pass preservation. The two declared targets exceed their1% complete peak/RMS improvement requirements. The other112 recordings are word-identical to main. This includes all84 v7 records, all18 overlapping-range static Gain controls, all8 neutral-prefix controls and2 unaffected factorial controls. Numeric1e-6 full-peak passes remain28/96 audio conditions; neither changed target becomes sample accurate.

All114 fresh H0 renders match the preceding whole-H2 experiment’s main cache words exactly. A separately built candidate trace adds only two integer reset counters: all114 complete trace outputs match uninstrumented H1 word-for-word. All68 records with zero expired-stage reset invocations are H1/H0 word-identical. Of the46 records with at least one such invocation,44 remain word-identical and2 change/improve. The trace is owned candidate state, not an observation of proprietary reference state.

All342 full native stereo arrays remain under audio/H0, audio/H1 and audio/Trace with three-digit record indices. RECORDS.json binds exact input/reference/control-event paths and main cache paths; RESULTS.json retains all complete raw hashes, scores, invocations and gates. Primary scoring uses every original frame, with no alignment, fitted gain, normalization or trimming.18 silence controls remain separately identified.

## What still needs validation

This is a promising native raw-source selection result on reused known data. It has not been promoted to any shared source or installed plugin. Before a production backport:

- Build the current-main raw actual VST3 with only this patch and prove full actual/native parity, including the changed long-idle recordings and unchanged controls.
- Add matched physical-Gain long-idle Gain-only, Fatness-only and combined-control reference coverage across44.1/48/96kHz, host block/event cuts and shorter/longer silent prefixes. No old-range/ref-range normalized mismatch may be introduced.
- Reconcile only the accepted wake semantics into the current MPC generated/shared core, retaining newer UI/defaults/CPU work. Prove raw/core/wrapper parity under each wrapper’s documented configuration.
- Run existing finite-input/reset/state/in-place checks and sanitizers, parameter/identity/saved-state guards, and complete native callback timing. This patch adds no replay loop but realtime parity is still a separate property.
- Keep new validation independent of the known selection results and preserve all individual regressions. A successful finite panel would still not establish whole-plugin sonic identity.

## Reproduction

Use the recorded NumPy/SciPy Python. In a fresh copy, run `run.py prepare`, `build`, `run`. Prepare pins source/program/records/main cache hashes before any build/audio. Build records the strict CLT commands and library hashes; the diagnostic trace is separate from scored candidate audio. Existing freeze checks run before and after. The successor completed without compiler, arithmetic, containment or gate failure; the parent experiment’s earlier cache-loader failure remains separately preserved unchanged.

No source, device, plugin package, Git branch or deployment was modified by this study.

## Completed raw functional and sanitizer checks

The exact frozen candidate `bebedec7…` passes the unchanged current-main `tools/test_model_v2.py` under ASan+UBSan:1,863,400 stress frames,3,726,800 finite/ceiling output checks,304,920 identical-state in-place/out-of-place comparisons with zero difference,7 public-fastapprox goldens,100,005 Color limiter cases,lookup bounds,nonfinite input/parameter/rate/reset checks and negative-Gain settling. The test script was copied byte-for-byte; `SDKROOT` only supplies the macOS standard-header environment. No sanitizer/test guard was weakened. Full report is `sanitizer/RESULTS.json`.

A separately frozen long-idle functional program covers the new expired-wake branch directly at8/44.1/48/96/192/384kHz,blocks31/128,mono/stereo and Gain±18dB. Each of48 conditions processes more than one second of literal zero input,changes Fatness/Gain immediately before wake,and then processes4096 active frames. Both out-of-place and in-place instances of the exact uninstrumented candidate remain finite,ceiling-bounded and word-identical over9,564,792 comparisons. ASan+UBSan reports no error. It processes6,179,920 quiet and196,608 active frames; all commands,sources,freezes,logs and hashes are in `sanitizer/LONG-IDLE-*`. This establishes a functional property,not reference matching,physical latency or CPU deadlines.

Current-main actual-VST3/wrapper parity,saved-state/integration and independent fresh-reference/performance validation remain separate from these completed raw checks.

## Completed private current-main wrapper checks

The unchanged sync generator/check and all6 existing wrapper tests now pass in a separate private current-main snapshot; wrapper UI/metadata remain0.2.19. Core parity includes2,293,095sample checks withzero error. A new12-condition long-idle raw/wrapper panel and its independent NumPy audit are word-exact after only the declared32-frame internal wrapper delay. Full evidence and scope are in `wrapper-checks/REPORT.md`. Actual-VST3/fresh-reference and reviewableproduct integration remain owned separately by root.
