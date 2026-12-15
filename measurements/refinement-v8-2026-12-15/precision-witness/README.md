# Different-mantissa precision witnesses

The frozen experiment produces a concrete scalar-order constraint. The original four hypotheses do not explain every reference precision point. A separately frozen, post-primary hypothesis—float reduction first, then float makeup, then separate float pre/post normalization—has a common reduction at all 2,664 reference points, including makeup transitions. Exactly one necessary public-gain-lattice word remains at every point. This is existing-data identification; genuinely new validation is required before promotion.

There is also a full-recording F0 result: the independently reconstructed owned 96 kHz HP output followed by three separate float products `((X*B)*L)*C` predicts all 288,051 reference left-channel samples exactly across the three witnesses. The original FATSTACK baseline remains different at individual float words. No DSP source or coefficient is changed by this study.

## Frozen experiment

`FROZEN-BEFORE.json` pins the exact code, models, public math/header, binaries, host, control plans, input words, predicted makeup trajectory and point grid before any plugin output. Rate is 96 kHz, block 64, length 96,017 frames. There are nine recordings per product: three input witnesses × F0/F100/F0→F100, giving 18 actual recordings total.

All three inputs have exactly the same right-channel bytes. Its period-2 carrier starts at ±2^-4, doubles at frame 48,000, and drops to ±2^-8 at frame 72,000. The quiet left carrier also alternates every sample, with three different exact mantissas:

| Witness | Positive left sample | Positive float word |
| --- | ---: | --- |
| w9 | 9 × 2^-18 | `0x38100000` |
| w11 | 11 × 2^-18 | `0x38300000` |
| w13 | 13 × 2^-18 | `0x38500000` |

Their ratios 9:11:13 are fixed before audio. No output scaling is inferred or fitted. Color0/Gain0/nominal Output0 remain fixed; the F-step occurs at frame 24,000. No warmup cycle is used. The complete raw stereo and left-witness comparisons use every sample, with no alignment, gain fit, deleted startup or corrected audio.

All declared public conditioning checks pass. Minimum F0 right/left magnitude dominance is 63.8901. Every right output word is identical across the three witness inputs for each product/case, both for the whole recording and for the below-knee right-key release. The largest release right output is .391277 FS; the quiet left peak is .00500104 FS. Thus the equality check also includes an informative unsaturated interval rather than relying only on a saturated key output. Every F0 witness denominator exceeds 1e-6 FS.

The unchanged actual FATSTACK/reference largest complete stereo error is 3.01003e-6 FS; the largest left-witness error is 1.95345e-7 FS. The three F0 stereo cases pass 1e-6; all six nonzero-F stereo cases fail. All failures and exact word counts remain in `RESULTS.json`.

## Quantization and original four hypotheses

The declared scalar hypotheses use B = 1.1219635009765625f, L = 1.011566162109375f and C = .9885520935058594f. The known public makeup recurrence supplies D; its exactness remains a hypothesis. The quiet shaper branch is linear. X is an unobserved effective pre-makeup sample and R is an unknown common reduction word in [0,1]. Neither is treated as observed proprietary state.

The four pre-audio hypotheses are: wide scalar products with final rounding; a rounded compressor result followed by combined normalization; a rounded compressor result followed by separate float L/C products; and reduction after the linear shaper/normalization. Exact equations and operation orders are in the lock.

Both F0 and compressed output quantization are included. For float-X models, the engine finds the complete positive-float baseline preimage by monotone binary search, then every admissible R-word interval for every latent X. It intersects the full unions across all three witnesses. The wide model uses outward-conservative real-X rounding cells and a fixed, negligible gamma16 binary64 arithmetic bound. No scalar is selected to synthesize a prediction or audio correction.

The predeclared grid has 888 frames per case: the first 128, every 257th afterward, and ±64 around each intervention. Raw primary scores still use every sample. Public fastapprox gain words in the declared range must lie on a modulo-64 word lattice; unrestricted float counts and this necessary lattice filter are reported separately. A unique lattice word is a conditional constraint, not proof of a reachable hidden detector ratio.

Reference results across the 1,776 non-F0-case points:

| Original model | Empty common float intersections |
| --- | ---: |
| Wide/final rounding | 521 |
| Rounded comp + combined normalization | 1,284 |
| Rounded comp + split normalization | 854 |
| Reduction after linear shaper | 970 |

The combined-normalization model also has 60/888 F0 baseline incompatibilities under its float-X hypothesis. Split normalization and the after-shaper model share a baseline and fit all F0 points. The known wide FATSTACK control has zero empty intersections and exactly one necessary lattice word at all 2,664 points, supporting the engine's interpretation of that known source graph. None of the original four models is a complete reference precision law.

## Fixed owned-HP F0 check

`OWNED-HP-F0-BEFORE.json` separately locks a post-primary fixed-input check using the already-declared F0 scalar orders. It supplies X from the independently reconstructed owned HP pair without changing any scalar order or fitting a sample.

The split-float chain predicts 96,017/96,017 reference left samples for each of w9/w11/w13: 288,051 exact in total. The combined-normalization and central wide predictions leave many one-ULP differences. The wide prediction matches the actual FATSTACK left baselines except three one-ULP samples. `OWNED-HP-F0-RESULTS.json` retains every count and raw error. This supports the finite F0 scalar graph; it does not by itself establish arbitrary signal/settings equivalence.

## Post-primary reduction-first hypothesis

At the parent's request, `post-primary/reduction-first/HYPOTHESIS-BEFORE.json` freezes one additional physically standard order before scoring the existing data:

```
round32(round32(round32(round32(X * R) * D) * L) * C)
```

This changes the multiplication order only. It retains the same complete preimages, public makeup prediction, point grid and lattice tests. No attack, release, threshold, constant or output gain is fitted.

All reference groups pass: 888 F0 points, 551 primary makeup-transient points and 1,225 primary predicted-makeup-settled points. Each has exactly one necessary lattice word. Unrestricted float sets are unique at 2,647 points and remain multiple at 17. There are no baseline incompatibilities or capacity failures. The actual wide FATSTACK baseline rejects this float order at many points; those negative-control results remain reported. The new hypothesis is explicitly existing-data selection and has not been promoted.

## Current model reduction words remain imperfect

`post-primary/reduction-word-comparison/` adds a read-only trace to a private copy of unchanged source207. Complete native audio matches the nine actual FATSTACK recordings over all 1,728,306 channel samples. The trace changes no audio arithmetic. All current envelopes are identical across the cases/witnesses; the current standard-target float-FMA threshold formula reproduces every logged R word.

Comparing those predicted words with the conditional H4 lattice constraints, current arithmetic matches 516/551 primary makeup-transient points and 1,075/1,225 primary predicted-makeup-settled points. The same eight predeclared threshold arithmetic formulas are tested with that exact fixed envelope. Unfused float delta improves the transient count only to 520/551; no tested arithmetic explains every word. Fast-dB targets regress sharply in the settled cohort. There is no retuning or model selection.

The primary cohort names describe the predicted makeup state, not complete threshold settling, and include F-step pre-event frames. A supplementary own-control classification retains that distinction: current R matches all 285 F-step pre-event points, 251/296 active F100 current-control-transition points, and 1,055/1,195 points where both current makeup and threshold controls have reached their known targets. The remaining discrepancy therefore also exists after current control settling. Reference internal states remain unobserved.

## Audits and scope

Before audio, 576 independent Python operation-order checks verify that known latent/gain words survive the exact inverse engine. `FINAL-AUDIT.json` independently rechecks all 18 WAVs/plans/raw scores and reproduces 79,920 Python preimages and 26,640 common intersections, including exact rational quantization cells. It confirms that the closed 7ecabcd dynamics evidence is unchanged. The trace subexperiment has an additional full-array/word read-back audit.

`CHECKPOINT-MANIFEST.json` selects source/text, locks, metrics, failed models and audits. WAVs, dylibs and native NPY arrays stay local with hashes. No product, Git, device or deployment action is performed. H4 is a concrete conditional scalar-precision identification result; a genuinely new validation set is required before any implementation promotion, and the remaining reduction-word law is not exact.
