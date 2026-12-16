# Exact underflow extension: feasible global FZ models, old failure preserved

The corrected arithmetic extension passes its declared synthetic tests and two independent math reviews. On all327680 retained main native pairs, the **global** surviving model set is `{fz_after_rne, fz_before_rne}`. Gradual underflow still fails at exactly the original1564 locations. No original result was changed, no tail was excluded, and no new DSP/plugin/reference output was produced.

This is known-native feasibility evidence. It is not a blind render, reference-plugin result, Float-state identification, coefficient recovery or correction to the original failed physical study. That study's native receipt and eligibility remain failed and immutable.

## Corrected pre-calculation freeze

Final freeze: `30642a66dfe887e3d9319790e8af036caa2484007eeb5a8910c4aac319ad525c`.

The initial pre-calculation source review found a real min-normal boundary error: a normal output can round up from a tiny product, so simple Float lifting is not sufficient for every IEEE-normal pair. The example input0x01ffffff produces gradual quarter/eighth words0x00ffffff/0x00800000. The original freeze/source is retained in `attempt1/`; no synthetic or retained-native classification was run under it. `SOURCE-REVIEW-AMENDMENT.json` records the correction: only strict **interior-normal** magnitudes above0x00800000 use the unchanged direct-word criterion. Min-normal outputs use exact cells and remain labeled boundary ambiguity. There is no tolerance adjustment.

## Mathematics and tests

The three named maps are gradual RNE, RNE followed by subnormal-result flushing, and tiny-exact-product flushing before RNE. Their signed-zero and min-normal cells remain distinct. Float preimages are complete inclusive ordered-rank intervals with exact counts, never enumerated or capped. Optional Float32 DAZ does not change FZ preimage sets for the declared positive normal multipliers≤1; this set identity does not prove an actual Float pre-Gain node.

The final producer tests pass894 forward/inverse boundary cases, signed zeros, min-normal midpoint/neighbors, inverse interval endpoints and neighboring exclusions, optional DAZ equivalence and a global-model contradiction control. With the physical quarter/eighth pair, the positive-zero Float preimage counts are:

| Model | Compatible positive Float words, including+0 |
|---|---:|
| Gradual | 3 |
| FZ after RNE | 25,165,823 |
| FZ before RNE | 25,165,824 |

A declared generic125/126-shift test represents1,056,964,608 words by one interval. No member is selected. A synthetic dataset whose individual samples have compatible models but whose common model intersection is empty is correctly rejected; the successor cannot choose a different model at each sample.

The independent source/math review passes24,693 checks using its own exact nearest-neighbor rational RNE. A second independent review passes2,496 cell comparisons and757 distinct pair comparisons, including complete Float endpoints/counts and the corrected minimum-normal witness. Neither review classifies the known native WAVs or invokes DSP. A separate owned standard-arithmetic helper observes pre-round tiny flushing under SDK.FZ; it loads no private plugin and does not establish the reference's private mode. Both FZ alternatives remain explicitly evaluated here.

## Complete retained-native classification

All20 main conditions contribute327680 quarter/eighth sample pairs over the full16384-frame stereo probe windows. The original24 native files remain pinned, including the four unchanged C0 negative controls. The new scalar classification concerns only the main active-coordinate pairs; the other causal/C0 gates are not redefined.

| Model | Incompatible pairs |
|---|---:|
| Gradual | 1,564 |
| FZ after RNE | 0 |
| FZ before RNE | 0 |

Each signed full probe has186 gradual-only failures per history; each signed half probe has205 per history. Cold and silent-first zero-left conditions have none. The exact original incompatible-index lists reproduce unchanged. All53012 zero/underflow/min-normal boundary observations remain recorded with their alternative real cells and symbolic Float sets; there are zero strict interior-normal mismatches. No values are omitted or replaced.

`KNOWN-NATIVE-CELLS.json` retains each distinct observed word-pair classification. `KNOWN-NATIVE-FEASIBILITY.json` retains every old failure, each model's incompatible indices, all boundary/precision ambiguity, per-condition model intersections and the final intersection across **every** condition/channel/sample. Both FZ models survive this dataset; neither is uniquely selected by these public outputs, and the actual pre-Gain precision remains unidentified.

A successor may transparently reuse these exact native files by hash with their original rejected provenance, then separately prove actual H2 metadata/parity and evaluate new reference data under its own pre-output freeze and audit. It must not rerender the baseline as though blind, alter the original failure, or treat arithmetic feasibility as coefficient-extraction authorization. No actual/reference rendering or production/Git/UI/device change occurs in this extension.
