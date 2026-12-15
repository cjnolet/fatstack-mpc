# Rejected float-target plus float-state interaction trial

H2 is rejected by its predeclared 1,056-case gate. Adding float Color DFI/FMA state to the frozen float-target model does not repair its broad regressions, and it introduces a failed matched-time history guard. No dense-LF or reserved C=.067 output was scored. No candidate was changed after scores, and no product, artifact, Git or device was modified.

H0 is canonical 0.2.7 (`ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`). H1 is the unchanged rejected float-target/double-state model (`ad01c15618d6b9e4c3142a6d3b74fe681646e0d106d6fb1c81b4a4a242f2adee`), reused from 1,056 hash-pinned cached outputs. New H2 is `63b0cd8d64bddfb67a4c439c73f747f6561f8e0ab18f9cd14e35741f8c44652a`. Its only difference from H1 is the anchored sample-dispatch predicate `stage<2` to `stage<3`. The separate HP coefficient-preparation guard remains `stage<2`.

At 44.1/48/96 kHz Color therefore uses the existing float coefficient/input/output/state DFI/FMA kernel. Absolute double coefficient interpolation, current-setting targets, control clocks, first wake/snap, bandwidth and every other source byte are retained. There is no endpoint accumulation or coefficient/target fitting.

This was a genuinely missing stored combination: the earlier float-state-only model retained double target math; the old full float RAMP used float target/state with accumulated coefficient endpoints; H1 kept double signal state and absolute interpolation. The prior graph-buffer cast changed output buffers rather than Color feedback state. H2 is a conditional state test at fixed H1 target math, not a complete 2×2 interaction estimate.

All 1,056 new H0 outputs reproduce their prior ARM golden bytes exactly. H2 is finite, and every reused H1 output hash is checked before and after scoring. The same 616 legacy, 243 v6 fresh, 84 v7 reference, nine non-reference Output and 104 static-history conditions are used. All complete raw startup/event/tail samples remain in primary scores, without alignment, gain fit or normalization.

| Corpus | Rate | Mean complete RMS H0 → H1 → H2 | Worst max H0 → H2, FS | H2 mean/max/C0 gates |
|---|---:|---:|---:|---|
| legacy616 | 44,100 | 6.62659163e-05 → 6.5763342e-05 → 6.58033326e-05 | 0.0494917631 → 0.0495931506 | [True, False, True] |
| legacy616 | 48,000 | 7.19874923e-05 → 7.66913945e-05 → 7.68553523e-05 | 0.0533400178 → 0.0543862581 | [False, False, True] |
| legacy616 | 96,000 | 0.000274774597 → 0.00028602256 → 0.000286441935 | 0.25592947 → 0.258603156 | [False, False, True] |
| v6fresh243 | 44,100 | 0.000403081121 → 0.000399194621 → 0.000399162948 | 0.203382492 → 0.2033813 | [True, True, True] |
| v6fresh243 | 48,000 | 0.000418848839 → 0.000409440719 → 0.00040951605 | 0.154151618 → 0.15415293 | [True, False, True] |
| v6fresh243 | 96,000 | 0.00106122473 → 0.00104051299 → 0.00104063952 | 0.0815478563 → 0.0814289451 | [True, True, True] |
| v7ref84 | 44,100 | 0.00126242101 → 0.001255957 → 0.00125606412 | 0.0485512391 → 0.0460032746 | [True, True, True] |
| v7ref84 | 48,000 | 0.000877358307 → 0.000897167044 → 0.000897882186 | 0.0475591719 → 0.0492629111 | [False, False, True] |
| v7ref84 | 96,000 | 0.00471080672 → 0.00495332948 → 0.00495420845 | 0.207318664 → 0.220435858 | [False, False, True] |

Legacy 44.1 kHz fails the worst-max criterion; legacy 48/96 kHz and v7 48/96 kHz fail mean RMS and worst maximum. V6 fresh 48 kHz also fails its worst-max limit: .1541516185 → .1541529298 FS, more than the allowed 1e-6 increase. All C0 reference pass counts remain unchanged. Every per-case H0/H1/H2 error and strict regression is preserved in `NATIVE-RESULTS.json`, including cases where a corpus average improves.

The static behavior failure independently rejects H2. Of 234 meaningful matched-time history windows, 47 exceed 1e-6 FS. The worst is 96 kHz set01, final Output0/Fatness0/Color11/Gain−7, at 20 seconds after the final request: 3.012828528881073e-5 FS maximum and 7.384005826108136e-6 FS RMS versus H2 own static history. All-minimum, all-maximum and cycled histories share that worst value. H1 had passed the same guard. Source targets remain absolute/current-setting-only; this is a failed observed finite-history behavior criterion under the changed float feedback arithmetic, not evidence of an explicit history-indexed target law.

Exact full/half power-of-two equality in the separate dense-LF study cannot override these failures. IEEE float arithmetic can preserve power-of-two scaling while exhibiting finite-precision state effects and nonstationary periodic output. Effective LTI fits alone therefore do not establish a unique internal target or state precision.

`DECLARATION.json`, `BUILD-FROZEN-BEFORE.json` and `FROZEN-BEFORE.json` pin the exact sources, compiler, SDK/helper, built H0/H2 libraries, existing controls/inputs/reference/goldens and all cached H1 outputs before new audio. Source and data remained unchanged through final verification. The independent read-only review checked source containment and all nine aggregate gate formulas, and independently reread the worst retained static pair to reproduce its maximum/RMS exactly. It did not independently recompute all 1,056 raw metrics.

Generated native audio, libraries and caches remain local. The handoff contains source/text/hash evidence, including the rejected models and every regression. The broad rejection ends this trial; no dense42 or reserved validation, alternate state order, endpoint adjustment or model grid follows from it.
