# Measured scalar audio graph: promising selection, no promotion

The one frozen candidate corrects the measured compressor/limiter audio rounding order while retaining the canonical 207 detector, envelope, Color model, controls, clocks and limiter law. It passes the reused broad selection and functional safety checks. Three quiet 96 kHz F0 witness recordings now match every stereo reference float word. It is **not a whole-plugin sample-accurate match** and has not received new independent reference validation.

## Source and pre-output review

`H0.cpp` is canonical `ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`. `H1.cpp` is `85e1f00f6324dedfb102a526fba66e20ba0af4d209dd8bc8e95a0043002b3408`. The exact delta is `H1.patch`.

At the identified 44.1/48/96 kHz rates, the compressor rounds X to float, then rounds float X times float reduction, then rounds that result times float raw makeup. The limiter rounds float input times `1.011566162109375f`, calls the unchanged output-coordinate limiter as `Tables::limit(double(driven)*ceiling, knee)`, and rounds its result to float before independent Output trim. All fallback and sleeping/bypass expressions remain literal H0 source. No detector, coefficient, threshold, constant or gain fit was performed.

Only these measured audio boundaries saturate finite values outside float range. Multiplications of two float operands are evaluated as exact double products followed by the clamped float conversion; normal and subnormal rounding is tested below. Existing raw nonfinite-input sanitization remains unchanged.

`FROZEN-BEFORE.json` pins the source, helper/SDK/licenses, native libraries, compiler, all 1,056 control plans/inputs/goldens/references and the H4 motivating evidence before any native output. Root and the linear peer reviewed the source/plan before outputs. `PEER-REVIEW.json` records their actual scope. No source changes followed the scores.

## Known-data results

All 1,056 H0 native recordings reproduce their prior actual ARM golden bytes. Every H1 sample is finite. Every case retains complete raw timing, startup, events, tail and original level; no alignment, normalization or gain fitting was used.

All nine corpus/rate cells strictly improve mean full raw RMS. No cell's worst maximum grows by more than `1e-6` FS; the largest individual case-maximum regression is `1.1920928955078125e-7`. Static C0 pass counts are unchanged. Mean RMS percentage improvements range from **0.0000137228% to 0.00155547%**. These small changes correct precision details without closing the broad spectral and dynamic errors.

Across 831 non-silent reference recordings, 456 improve RMS and 375 regress. Full raw `1e-6` passes remain **105/831**; literal whole-record equality rises from **0 to 2**. H1 differs from H0 by at most `3.5762786865234375e-7` across all 1,056 recordings. Every per-case regression remains in `NATIVE-RESULTS.json`; all per-rate summaries are in `RESULTS.json`.

The three complete precision-witness F0 recordings (`w9`, `w11`, `w13`, 96,017 stereo frames each) are now exactly equal to all **576,102 stereo reference float words**, with zero raw maximum and RMS error. This exceeds the declared left-only 288,051-word gate. Their H0 native outputs also reproduce the actual FATSTACK golden bytes. These reused quiet C0/96 kHz witnesses are known-data selection and do not establish compression, Color, limiter-knee or other-rate equality.

The linear peer independently hash- and finite-checked all 1,056 retained H1 arrays, reread all 943 reference WAVs, and exactly recomputed all H1 per-case raw maximum/RMS values and all nine H1 summaries. It did not independently rerender H0 or the witness and did not run the safety tests.

## History preference update

After the original source/plan freeze and before any native output, the user explicitly chose **“Reproduce all measured reference behavior.”** `POLICY-UPDATE-BEFORE.json` preserves that change without rewriting the original files. Matching a reference history takes priority over enforcing history-independent controls.

The frozen runner still computes its earlier own-cold/static comparisons. These are continuity diagnostics for this source, not an independent criterion for faithful reference history behavior. All 234 diagnostic windows happen to pass, worst `9.313225746154785e-10` FS. This candidate adds no history target or state law. Any future history model must be tested against matching measured reference histories.

## Functional safety

The separately frozen first safety attempt aborted before checks because macOS ASan reports that leak detection is unsupported. It is retained unchanged under `safety/`. The separately frozen `safety-platform-retry/` changes only `ASAN_OPTIONS detect_leaks=1` to `detect_leaks=0`; candidate source, test formulas and deterministic inputs remain unchanged. Address, undefined-behavior and float-cast-overflow instrumentation stay enabled. No sanitizer finding occurred.

The retry passes:

- 198,882 corner/random finite float multiply comparisons, including subnormal words in default and denormals-off modes; 25,048 signed saturation checks.
- 153,696 finite output/buffer-edge checks at 0/1/63/64/65/127/128/129/1,024-frame blocks across measured and fallback rates.
- The established 3,726,800 stress output checks, invalid-rate/nonfinite-input cases, negative-gain settling and 304,920 exact in-place comparisons.
- All 144 fallback cases at 12 unmeasured rates, including values just outside each measured-rate gate, are finite and byte-identical to H0 across 9,438,048 output words.

`BUILD.json`, `FROZEN-BEFORE.json`, `SANITIZER-RUN.json`, logs and per-case `RESULTS.json` retain the safety evidence. Generated audio, input arrays, libraries, executables, debug bundles and caches remain local and are excluded from the source/text handoff.

## Decision and limits

The candidate is **promising known-data selection only**. The applicable raw/witness/safety gates pass; independent new full-plugin reference validation and artifact checks remain required before promotion. The original frozen decision's outstanding safety condition is satisfied by the separately frozen safety retry; its outstanding fresh-validation condition remains open.

No product source, release, original repository Git state, installed plugin, MPC, catalog or reserved `.067` recording was changed. Existing H4 evidence and all prior studies remain immutable. The parent owns any subsequent fresh-reference plan, promotion and commit.
