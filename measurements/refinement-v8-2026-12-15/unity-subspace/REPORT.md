# Exact unity subspace: known selection passes, new validation required

The one frozen candidate prevents numerical residue from being created while the measured-rate Color filter is in its exact mathematical identity subspace. It closes the identified quiet one-word mismatch and passes all predeclared known-data and safety gates. It does not solve the large Color/automation residuals or establish whole-plugin sample identity. No product source, release, installed plugin, MPC or original Git state was changed.

## Minimal source and mathematical scope

H0 is exact frozen raw208 scalar H4 source `6bd2c88957a42fce6d155fd3069ef574a9cfae05f980886b9f2de4dbe5c138cd`. H1 is `f1097e6bd044fddc6da77bff05c4562a4b99e90dd7ab70f213fd3588ad242119`; `H1.patch` is the complete change.

Only measured-rate stage2 dispatches to `processUnityAware`. The method returns x and updates both x/y histories to the same input only when `b0==1`, `b1==a1`, `b2==a2`, `x1==y1` and `x2==y2`. In real arithmetic those conditions make the recurrence exactly y=x. Numeric equality treats signed zeros as equal and the returned x retains its input sign, as declared before output.

When any coefficient or history equality fails, it calls the original double `process(x)` without altering state first. A genuine represented tail is preserved. HP processing, fallback/sleeping expressions, Color targets/interpolation/bandwidth/clocks, detector/envelope, scalar H4 graph and parameter mapping remain unchanged. There is no Color request test, epsilon, reset, first-wake change, target/ramp revival, bias or sample-specific branch.

The prior source search found no matching coefficient-plus-history identity optimization. The closed quiet trace motivated this general hypothesis; the saved quiet word is therefore identification data. Root reviewed the exact source and mechanism-specific gates before any candidate output. `FROZEN-BEFORE.json`, followed by `EVALUATION-FROZEN-BEFORE.json` and `safety/FROZEN-BEFORE.json`, pins sources, builds, SDK/helper/licenses, plans, inputs and expected baseline data. `REVIEW.json` records actual review scope; no separate post-output peer metric audit is claimed.

## Known-data selection

The selection contains 1,056 earlier cases plus 102 previously new v028 cases, now explicitly known selection. The 32 existing measured v7 Color histories are attached to their corresponding color32 records, with exact initial/event mapping asserted. This adds reference comparisons to existing recordings rather than creating extra waveforms. The static72 own-history records remain diagnostics where matching full reference histories are unavailable.

All 1,056 H0 outputs reproduce the earlier scalar H1 cached payloads exactly. All 102 H0 public-bridge outputs reproduce both saved actual ARM and native208 payloads exactly. Every H1 sample is finite. Separate bridges preserve the earlier broad SDK mapping and actual desktop JUCE/SDK mapping.

All applicable gates pass:

- The three complete known quiet F0/C0/G0 reference recordings are bitwise exact at 44.1/48/96 kHz. The general method changes exactly the one previously wrong 96 kHz word while leaving the complete 44.1/48 kHz quiet outputs unchanged.
- No individual reference-case maximum increases, and no previously full raw 1e-6-passing recording fails.
- Every reference cohort/rate mean RMS is within its frozen H4 + 1e-12 FS budget. Equality is allowed. The largest mean increase is 4.446584159906175e-17 FS, in the 32 measured Color histories.
- All nine original audio corpus/rate mean improvements versus canonical 207 remain strict, reported separately in `canonical 207_continuity`.

Across 941 reference audio recordings (silence separate), 105 improve RMS and 6 regress; 830 are unchanged in RMS. Full-raw1e-6 passes remain 145/941, while literal whole-record reference equality increases 6 → 36. H1 changes 211/1,158 total recordings; its largest change from H4 is 5.960464477539063e-8 FS. All case metrics, hashes, strict regressions and per-rate summaries are retained.

The six strict RMS regressions are preserved even though they satisfy the frozen budget:

| Case | Rate | RMS increase FS | Maximum increase |
|---|---:|---:|---:|
| v6fresh243/0767 | 96k | 6.352747104407253e-22 | 0 |
| color32/1042 | 96k | 1.4223648300837333e-15 | 0 |
| color32/1043 | 96k | 7.111824150418666e-16 | 0 |
| F863_C0_Gp237 / bus_chirp_impulses | 44.1k | 6.113320494019968e-13 | 0 |
| F863_C0_Gp237 / stepped_full_band_white | 96k | 2.949958926426791e-13 | 0 |
| F863_C0_Gp237 / bus_chirp_impulses | 96k | 7.793211334507916e-17 | 0 |

Every score uses complete raw stereo words at the original level/position, including startup, events, quiet intervals and tails. No alignment, normalization, trimming or gain fitting was performed. The known odd bus cases remain separate and byte-unchanged from H4. Their large errors and the positive-Color automation errors remain unresolved.

## Reference histories and safety

Each of the 32 Color histories is now compared to its corresponding measured reference, including 96 matched-time reference windows. Only 48/96 of those reference windows meet 1e-6 FS; this is further evidence that broad Color behavior is still inaccurate. The 234 own-cold/static windows are descriptive only under the user's preference to reproduce measured history behavior. Their worst difference remains 9.313225746154785e-10 FS.

Safety passes under address, undefined-behavior and float-cast-overflow instrumentation, with platform-appropriate leak detection disabled:

- 50,001 exact identity input/state checks, including signed zeros.
- 42,000 false-predicate checks against original `process`, including one-ULP unequal histories, larger tails and nonunity coefficients; outputs and all audio histories match bitwise.
- The established 3,726,800 finite stress output checks, invalid-rate/nonfinite-input cases, negative-gain settling and 304,920 exact in-place comparisons.
- All 144 fallback cases at 12 unmeasured rates are finite and byte-identical to H4 across 9,438,048 channel words.

The first safety preparation failed to compile because the reused harness included `sdk/` rather than this study's `sdk/broad1056/`. `safety/preparation-attempt1/` preserves that compile-only failure. Only the include path was corrected before the successful additive safety freeze; no test formula, candidate source or audio output had changed or run.

## Disposition

The result is **promising known-data selection only**. Source and thresholds remained frozen after scores. Genuine new actual-plugin reference validation, architecture/artifact checks and parent review remain necessary before any promotion. The exact identity-subspace mechanism explains and prevents an own numerical contribution; it does not identify the reference's internal topology or prove sonic identity across arbitrary controls/audio.

Generated audio, input arrays, shared libraries, sanitizer executables/debug bundles and caches remain local. The selective source/text manifest excludes them and retains their provenance hashes. Completed scalar/Color/floor/trace studies remain untouched; parent owns any new validation, promotion or commit.
