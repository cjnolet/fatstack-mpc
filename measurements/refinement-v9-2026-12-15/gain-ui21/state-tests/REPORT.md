# UI21 Gain state migration and host publication

The dedicated state/UI-callback suite passes against the actual UI20 and UI21 native artifacts and a separately instrumented private UI21 build. No audio, reference plugin, prepare/resume/process call, project-source edit, Git operation or device action occurred. All files from this assignment are contained in `state-tests`.

The primary run performs 101,238 checks with zero failures for each build. It covers 541 actual UI20 states loaded as MPCP v1 and the same 541 as v2; 13,336 deterministic sampled UI21 v2 normalized Gain words; and 45 adversarial/bounded-malformed cases. Sample definitions and expected gates are frozen in `state_host.cpp` and `attempt2/FROZEN-BEFORE.json` before compilation/execution.

| Primary result | Actual UI21 native | ASan/UBSan/float-cast-overflow UI21 |
| --- | ---: | ---: |
| Old v1 maximum saved-plain change, dB | 2.86102294921875e-6 | 4.76837158203125e-6 |
| Old v2 maximum saved-plain change, dB | 1.9073486328125e-6 | 3.814697265625e-6 |
| New v2 exact normalized-word cases | 13,336 / 13,336 | 13,336 / 13,336 |
| Failed checks | 0 / 101,238 | 0 / 101,238 |

Both v1 and v2 old-state bounds are below the frozen 2e-5 dB requirement. The report retains exact returned normalized and saved-plain words per case. V1 has no saved normalized coordinate and does not receive the v2-only repair; it is not claimed to preserve every plain word exactly. Samples include old endpoints, near-zero controls and their float neighbors, off-grid controls, and seeded normalized-bit/linear draws. This is sampled state loading, not an exhaustive state-blob proof.

The 17 parameter IDs/order and UID remain stable. Version 221, default 4x oversampling, Auto Gain Off, Mix100, Gain0 and closed popup controls pass. All seven factory programs and same-program reselections return Gain to zero, preserve Output trim, close popups, and publish all seven final controls before one display refresh. During every accepted state load, the first published Gain already equals the final corrected Gain; no earlier cached UI refresh exposes the SDK's transient old-range coordinate.

## Partial/malformed state semantics

An unchanged SDK Gain-only oracle establishes the expected normalized result of each bounded input, including partial application. The actual UI21 wrapper must agree with that result plus only the eligible frozen repair. Duplicate Gain IDs are processed in order. A later new-mapping, invalid or nonfinite Gain record cancels any earlier repair eligibility; all tested cases pass. Unknown parameter IDs, including their nonfinite data, remain ignored.

The tests retain SDK behavior rather than asserting atomic rejection. For example, truncations after the complete Gain record but before the final extra-length word are accepted by the SDK, and an excessive record count is rejected after its first complete Gain record has already applied. UI21 performs no additional Gain repair when its stricter observer cannot parse the complete chunk. The exact returned result and Gain word for each case remain in the primary JSON.

Every SDK call uses a non-null owned buffer and a positive size, with its SDK read bounds preflighted. Negative sizes and null buffers are tested only on the owned observer; they are never passed to the SDK. No malformed nonfinite value is supplied to a choice/integer parameter, and no audio is processed with a nonfinite Gain state. These checks do not establish that unchanged SDK loading is transactional or universally validates arbitrary external state.

## Additive old-unfused branch coverage

The primary explicit old-unfused example at normalized .5+1 ULP also matches the new unfused mapping. Correctly declining repair there did not exercise an old-unfused-only positive case. Without changing any primary source/result, `unfused_supplement.cpp` and `run_unfused.py` freeze and test the complete 541-word old selection using explicitly constructed unfused 48-span plain words.

Both native and sanitized runs pass 3,788 checks: 538 old-only repairs and three overlapping mappings retained. Maximum saved-plain changes are 1.9073486328125e-6 and 3.814697265625e-6 dB respectively. `unfused-supplement/FROZEN-BEFORE.json` predates these outputs and verifies unchanged dependencies.

## Execution and retained failure

The first host-compile invocation was mistakenly given a 1000 ms tool timeout. It terminated before any test output; `attempt1/ATTEMPT.json` and its original freeze/log remain. Attempt2 uses the unchanged source with a longer timeout and passes all five declared compile/execution commands. Platform-appropriate leak detection was disabled for ASan; address, undefined-behavior and float-cast-overflow instrumentation were enabled. Both primary and supplemental dependency checks pass.

Reproduce into a new output directory:

```
python3 run.py --execute-reviewed --sanitize --output new-run
```

The supplemental runner deliberately uses its fixed fresh `unfused-supplement` output directory and the retained instrumented library from attempt2. Its exact commands and input hashes are recorded there. Existing evidence must be preserved when choosing a separate rerun location.

These results verify parameter/state handling and host callback order. Audio equality, popup rendering, background-worker timing, external normalized automation compatibility and device behavior are outside this suite.
