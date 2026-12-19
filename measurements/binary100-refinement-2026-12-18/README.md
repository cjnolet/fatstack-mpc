# Original-binary matching campaign

The unreleased FATSTACK 1.0.1 source now reproduces every Float sample in the 285-recording native regression panel and 81 complete recordings through the final built Mac VST3. These include the previously failing Color, Gain, startup, silence/wake and host-lifecycle cases. A new 384 kHz stress recording remains a whole-record mismatch: the original produces NaNs while FATSTACK remains finite. Universal identity is not established.

Source checkpoint: `a86ab758`, following `e173225a`, based on main `49cf8517`. The canonical source file SHA-256 is `83abb846f04ff0c43ac166d2079d7393ebe901b2554b92be576d8ecf41e333f1`. A file hash identifies source bytes, not a Git revision. This work is an unreleased improvement; no new device installation, application restart or formal release was performed.

## Complete-record results

| Panel | Exact recordings | Float sample values scored | Unequal values |
| --- | ---: | ---: | ---: |
| Broader native regression | 141 / 141 | 81,793,124 | 0 |
| Color native regression | 102 / 102 | 189,628,812 | 0 |
| Gain native regression | 42 / 42 | 56,624,372 | 0 |
| Native panel subtotal | 285 / 285 | 328,046,308 | 0 |
| Final built Mac VST3 | 81 / 81 | 77,206,994 | 0 |
| Additional saved holdout panel | 26 / 27 | 12,785,286 | 614,350 |

The holdout panel has 26 finite-reference exact comparisons and the one nonfinite-reference failure described below. It includes reused scenarios; panels overlap and these counts must not be added as unique recordings. The 285-recording regression corpus is reused qualification material. Additional independent prospective records, scalar probes, stereo-invariance tests and lifecycle tests support the fixes without turning finite testing into an exhaustive equivalence proof.

![Exact complete-waveform comparison counts](comparison-counts.png)

Scores retain both channels and every original sample index, including startup, automation, silence, wakes and tails. There is no signal alignment, fitted gain, fitted delay, DC removal, normalization or discarded prefix/tail. Exactness compares Float bit patterns, including signed zero. Numerical metrics use Double differences; nonfinite full-record metrics are recorded as undefined.

## What fixed the Color and Gain discrepancies

The original binary was inspected read-only for DSP arithmetic and lifecycle behavior, and run through its normal audio interfaces. Fixes follow observed equations and update ordering:

- Preserve separate Float rounding boundaries in Fatness makeup, threshold and Color targets. Disable implicit contraction while retaining the explicit fused operations used by the controllers.
- Give compressor threshold/envelope, makeup, input Gain, pre/post limiter gain and limiter their observed activity behavior. Sleeping controllers retain their actual states and independent elapsed clocks; their first wake advances from that state.
- Capture dirty controls before stagnation absorption in each internal chunk. A sleeping dirty compressor latches its pending envelope reset. A sleeping dirty Color filter requests its reset before the wake scan can reactivate it.
- Use general high-pass target and sample-rate conversion math, including the observed startup ramp, rather than per-rate fits.
- Preserve DSP state through repeated host mains-on/reset events. Apply the observed filter-history, coefficient and control behavior to same-rate and changed-rate setup notifications. Grow MPC scratch storage on host block-size notification.

Color drives a peaking EQ's frequency and gain, controller/coefficient smoothing and the limiter knee. Its observed silence/wake state matters during transitions. Gain feeds the downstream dynamics; it is separate from Output trim. The 42 Gain reference timelines and actual VST3 Gain comparisons are exact at their tested normalized settings. The desktop state regression also passes 593,388 checks, including 20,000 normalized Gain and 60,000 other-control checks. Generic SDK plain-value getters can differ by small Float round-trip amounts from the effective audio target; these results do not establish the original GUI's displayed dB labels at every position.

The example below shows the large discrepancy caused by changing Color while its node slept. The before image uses the retained intermediate candidate immediately preceding the final correction. The final whole stereo recording has zero unequal values. The waveform panels display the left channel; scoring covers both.

![Complete waveform and Color wake discrepancy before and after the fix](waveform-before-after.png)

## Remaining failure at 384 kHz

A new frozen 800,017-frame stereo recording at 384 kHz and 127-frame host blocks produces 614,090 NaN output values in the original plugin. Four complete normal captures through its VST2 and public VST3 interfaces are byte-identical. Both interfaces accepted and processed this rate; this is not a claim about the vendor's documented rate support.

FATSTACK stays finite. Of 1,600,034 Float words, 614,350 differ: the 614,090 reference NaNs plus 260 finite-value differences during overflow propagation. The first 985,684 words are exact. The first reference NaN occurs at zero-based frame 492,842 on the right; the left first becomes NaN at frame 493,102. Whole-record real peak/RMS error is undefined (`null`), not zero. The finite-pair-only diagnostics locate divergence and do not convert this case into a pass.

The first owned input-gain overflow clamp coincides with the initial divergence. The original's full instability mechanism remains unresolved, and offline guard-removal experiments did not reproduce it completely. Existing finite guards remain. The MPC wrapper also now bounds its final Double result before converting to Float, preventing extreme dry input plus positive Output trim from overflowing; ordinary admitted output remains unchanged. Neither change resolves the failed reference identity condition.

## Latency, wrappers and build limits

Across the 81 final actual Mac VST3 comparisons, all 367,508 public latency queries report zero. The raw reference and raw FATSTACK outputs retain their original indices. MPC adds its separately declared 32-frame FIFO and optional oversampling, Mix, Auto Gain and Output behavior. Canonical parity verifies the shared core at the declared wrapper delay; it does not establish that all wrapper feature settings reproduce the original plugin. Delay is never fitted into the DSP model.

The final Mac VST3 passes strict ad-hoc signature verification, scan/load, all seven presets, mono/stereo processing at 44.1/48/96 kHz with 32/128/512-frame blocks, state handling and unload. SDK native/ARM32/ARM64 builds pass; both ARM validators report zero errors and warnings. The simulator passes 18 checks with no warnings or failures. Reference comparisons ran on the local Mac; sample equality against the original was not executed on the ARM plugin builds. These are local build/host results, not new MPC hardware validation or hardware CPU measurements. Existing JUCE compiler warnings are not represented as zero-warning builds.

All seven core-check groups and all 17 final built-plugin host checks pass. The latter comprise seven compile checks, six positive runtime checks and four expected runtime rejections. They cover canonical parity, features, Auto Gain, UI structure, clipping, lifecycle, presets, legacy Output chunks and meter recovery. A separate final native Gain-migration host passes 101,237 checks against the pinned UI20 plugin, including 1,082 legacy states, 13,336 exact new-state normalized words and 45 malformed/adversarial cases. Native and ASan/UBSan runs pass 1,181 Color assertions, 35,604 control checks, 1,709,490 limiter checks, 6,386 forcing checks and 9,570 raw finite-overflow checks. Seven Color, twenty control and three DSP deliberately broken variants compile and fail the intended runtime checks.

## Campaign and reproducibility

The campaign completed 100 distinct agent tasks, scheduled in batches of at most three workers with the coordinator occupying the fourth slot. `AGENT-CAMPAIGN.json` records actual completion states and each agent's private result/report hash. Agent tasks include experiments, independent arithmetic/lifecycle reviews, holdouts and integration/count/provenance audits; they are not 100 independent full-corpus renderings. Completed assignments include retained failures and rejected intermediate candidates as well as passing final checks.

Owned regression tests require no vendor binary:

```sh
python3 plugins/Fatstack/tests/run_dsp_regressions.py \
  --sdk-framework /path/to/mpc-plugin-builder-sdk/framework \
  --sanitizers --negative-controls
python3 plugins/Fatstack/tests/run_color_regressions.py --help
python3 plugins/Fatstack/tests/run_control_contracts.py --help
python3 mpc-skin/tests/run_core_checks.py --help
```

`NATIVE285.json`, `MAC-VST3.json` and `HOLDOUTS.json` retain per-record numerical results and hashes. The native scorers did not retain every candidate audio buffer; independent count audits verify their recorded metrics and pins. All final public VST3 candidate recordings were retained locally and independently rescored. `TESTS.json` records owned regression/negative-control outcomes. `SOURCE-ARTIFACTS.json` pins source and local build executables. `FIGURE-METRICS.json` gives complete-record scores for the plotted example. Vendor binaries, disassembly, addresses, native traces, reference audio and cloned state remain local and are not included in this report.
