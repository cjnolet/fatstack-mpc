# Accepted raw 0.2.8 accuracy checkpoint

The scalar audio graph and exact Color identity-subspace candidate passed all nine predeclared gates on a new actual-plugin cohort. This is a partial numerical accuracy improvement, not whole-plugin sonic identity. The complete raw scoring retains startup, automation, silence/reentry and all regressions, without alignment, scaling, gain fitting, normalization or trimming.

The user explicitly chose to reproduce all measured reference behavior, including startup-dependent response. Historical self-static checks are diagnostic; matched reference history is the target.

## Accepted mechanism and compatibility

The measured-rate audio graph rounds float input/reduction, raw makeup and pre-gain in the identified order. Finite saturation guards preserve the existing finite-output contract. The Color stage returns its input exactly only when its coefficients and both input/output histories lie in the exact identity subspace; unequal-state filter tails still use the original recurrence. No request-indexed table, epsilon, state discard or sample correction was added. All 144 unmeasured-rate fallback cases remain byte-identical to the scalar baseline. Sources and individual safety checks are retained in scalar-audio-graph and unity-subspace.

Raw version 0.2.8 adopts the approved Fatstack/FreqHeads metadata while retaining manufacturer code Cnlt, plugin code CnFs, bundle identifier and desktop XML state root FATSTACK. The actual new and old VST3 category/class-ID pairs match. The signed bundle is universal. This checkpoint does not change any installed plugin or publish a release. Enhanced MPC UI reconciliation is a separate step.

## New actual-plugin validation

New seed 2026121597, 44.1/48/96 kHz, 102 conditions per role: 96 main (72 audio and 24 silence), plus six reused odd-block controls. All 102 native predictions were frozen before any new reference output. The reference, old ARM, new ARM and new Intel roles each contain 102 complete recordings. The additive planrev1 was frozen before any rendering; the unused original plans are preserved.

All nine gates pass. New ARM/native and Intel/ARM are bit-exact over 35,693,880 sample values. All three quiet F0/C0/G0 reference recordings are bit-exact. Main mean recording RMS improves at all three rates, C0 tolerance pass counts stay 8/13/13, and no rate's worst maximum increases by more than 1e-6 FS. Eighteen of 72 main audio recordings are now literally reference-exact, compared with zero for raw207 in this fresh cohort.

The mean RMS improvements are small: approximately 1.02e-9, 1.70e-9 and 1.63e-9 FS at 44.1/48/96 kHz. Twenty-eight conditions have a regression in at least one retained metric. They are all included in RESULTS.json/PER-CASE-REGRESSIONS.csv. Fresh worst raw maxima remain 0.022501, 0.034685 and 0.078747 FS. Earlier cohorts include much larger Color/automation errors and remain evidence; this fresh cohort does not replace them.

Native, ARM32 and ARM64 SDK builds pass, validator reports zero errors/warnings, and all 19 simulator checks pass. Existing unused-constant compiler warnings remain. Known-data ASan/UBSan/float-cast-overflow identity, false-predicate, finite-stress, alias and fallback checks pass.

## Scope and next work

The primary unresolved problem is the general Color target/runtime graph and its measured startup dependence. Positive Color and automation still differ substantially. The tiny reference silence floor has an exact observed host-call pattern, but no causal placement is established and none was injected. Broad sample identity has not been achieved.

See unseen-unity-v028/REPORT.md and its original freezes/receipts for the fresh metrics; unity-subspace/REPORT.md for selection/safety; quiet-unity-trace/REPORT.md for localization; reference-floor-identification/REPORT.md for rejected floor hypotheses. Selective checkpointing excludes generated audio, arrays, libraries, executables, caches and symlinks, retaining their hashes.
