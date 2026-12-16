# Prepared standard-log whole-model partial trial

This is a separate partial numerical hypothesis, not a claim that the reference uses a standard logarithm. The original scalar near-full-closure condition remains failed: only74 of1631 old failures closed and1557 remain. The later dimensionless reduction-interval distance diagnostic improves RMS from2.945001299933144e-5 to1.745947565766655e-5 for scalarH1, with1428 improvements and55 regressions; that is selection evidence, not waveform FS accuracy.

One general source change replaces the compressor reduction expression:

```cpp
fatstackMath::pow(float(clampedRatio), -.9f)
// becomes, at the same call site:
fatstackMath::exp2(-.9f * std::log2(float(clampedRatio)))
```

The C++ float overload of std::log2 is selected, matching scalarH1. The ratio remains clamped to float max and enters this branch only above1. Thus log2's argument is positive and bounded, and the exponent stays in the unchanged public helper's supported range. No rate-specific exception is added. Existing ratio<=1 unity behavior remains.

The only other source delta is private version metadata209to210. The audio graph, Gain helper/decibels, detector, double envelope, threshold and every constant are unchanged. FastApproxMath.h and FloatGainMapping.h are byte-identical inH0/H1. No global public-log or Gain-path edit occurs. The new expression introduces no buffer/allocation operation; standard log2f CPU cost and cross-architecture/real-time performance remain unmeasured.

There are88 complete raw stereo rows:67 from the frozen detector study, nine mechanically selected legacy Color/static controls, and twelve post-warm identification records. Seventy-nine complete H0native goldens already exist with raw209/H2 provenance. Nine Color controls need new H0 output afterGO. All referenced inputs, reference audio, goldens and source/artifact/math provenance are pinned. No new reference recording is requested.

The paired native harness retains the proven H2 Gain bridge. It may reuse the exact H0native library, but must freshly reproduce all79 existing goldens before any H1audio. H1 is a private native shared-library build only; no VST3 or MPC package is built.

CRITERIA-BEFORE.json states the authorized partial gates. Complete original-position stereo, including startup, automation, idle/prefix and tails, remains primary. Every per-case RMS, maximum and word-count regression remains visible even when allowed by an aggregate gate. The prior failed scalar closure and original failed cold instrument are unchanged.

Passing these partial gates would only make the hypothesis eligible for a separately authorized broader522-row/safety study and frozen fresh actual-plugin validation. No product promotion, full identity, unchanged CPU, cross-architecture behavior or proof of proprietary implementation follows. Root may reject this hypothesis before outputs when all-floatR evidence arrives.

Use the existing SDK Python. Preparation is prepare.py, followed by freeze.py. FROZEN-BEFORE-BUILD.json binds source, math, 88rows, runner, helper/SDK/licenses, artifacts and exact compiler command before compilation.

A permitted native-only compile is runner.py compile. It writes COMPILED-BEFORE-OUTPUT.json and stops without loading H1or generating audio. After review, root must add ROOT-GO.json binding source_freeze_sha256 to FROZEN-BEFORE-BUILD.json and compiled_lock_sha256 to COMPILED-BEFORE-OUTPUT.json, with explicitly allowed stages render-H0, render-H1, analyze.

The later approved commands would be:

1. runner.py render --role H0: all88baseline outputs, requiring all79complete golden matches.
2. runner.py render --role H1: all88candidate outputs.
3. runner.py analyze: complete raw metrics, all declared cells/gates and every regression.

No such output stage runs during preparation. Source/control/criterion changes after output inspection require a new study, while every failure here stays preserved. No production source, Git, MPC, reference plugin installation or network action is included.

