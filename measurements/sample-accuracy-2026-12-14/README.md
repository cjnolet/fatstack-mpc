# FATSTACK sample-accuracy checkpoints

Latest source/build checkpoint: **0.2.2**, described in [Gain refinement](GAIN-REFINEMENT.md) and [current metrics](CHECKPOINT-v022.json). It preserves all 490 static 0 dB Gain renders and improves separately measured Gain automation; sample accuracy remains unachieved. The 0.2.1 checkpoint below is preserved for comparison.

This work began December 14 and continued December 15, 2026 (America/New_York). The directory name is preserved. The target is raw-sample agreement with the user's locally installed Sausage Fattener 1.4.1. **That target is not met.**

## Actual compiled results

The frozen 0.2.0 checkpoint is compared with the actual universal 0.2.1 VST3, using unchanged reference recordings. No alignment, output gain fitting, normalization, resampling, or latency compensation is applied. Complete renders are primary.

| Suite | Non-silence cases | Maximum raw sample error, 0.2.0 → 0.2.1 | Median relative waveform RMS error, 0.2.0 → 0.2.1 | Cases within 1e-6, 0.2.1 |
|---|---:|---:|---:|---:|
| Existing grid/rate/block regression | 441 | 0.69999292 → 0.063251674 | -45.43 → -51.86 dB | 0/441 |
| Independent new signals/off-grid controls | 108 | 0.89858685 → 0.2561444 | -50.15 → -52.19 dB | 0/108 |

Silence is reported separately (49 existing comparisons and 18 new comparisons). Neither non-silence suite has a sample-identical case. Small average level errors are not a substitute for sample agreement. The independent suite's largest discrepancy is 0.256144 FS at 96 kHz during simultaneous Fatness/Color/Gain automation; the existing matrix alone therefore understates the remaining worst error.

The full-band regression includes 20 Hz through 0.49×sample-rate at 44.1/48/96 kHz and host blocks 32/128/512. New probes include near-Nyquist AM/FM, opposite channel polarity, linked detector keys, idle/re-entry, off-grid controls and odd event boundaries. These are finite probes, not exhaustive signal/parameter coverage. The existing matrix and automation were available during identification; the independent suite was frozen before this candidate was evaluated and was not used to fit 0.2.1.

## Changes

- Separate smoothed linear threshold and dB makeup states correct the large Fatness startup/automation error in 0.2.0.
- Public BSD-3-Clause fastapprox math, with explicit float FMA operation order, reproduces all 129 measured steady gain ratios to the measurement floor. Full license is in the source and both binary packages.
- Quiet automation identifies a float dB-state smoother with a target snap on rounding stagnation. Decay bits are measured independently at all three test rates. Its isolated maximum error across three directions is 1.76e-9; this does not establish whole-plugin equality.
- Float threshold smoothing further improves the isolated 96 kHz C0 startup model to maximum 8.51e-5 FS, still above 1e-6.
- Attack/release and compressor power are refined using linked stereo measurements. Their exact state arithmetic and the threshold's absolute placement remain provisional.
- Color uses the public fastpow nominal center law and float control smoothing. Some isolated Color cases improve; 96 kHz C50 remains worse than the old empirical law. Float coefficient/state realization is unresolved.
- Fix dB lookup boundary access for tiny negative Gain values. Add endpoint and negative-Gain-to-zero regression coverage.
- Add host-block automation events, immutable artifact comparison, input provenance following, binary/source hashes and an independently generated validation suite.

## Validation and evidence

- [Compiled regression and all per-case errors](upgrade-analysis/REPORT.md), [machine-readable summary](CHECKPOINT.json).
- [Independent suite and scope](holdout/README.md), [0.2.1 results](holdout/analysis-release021/REPORT.md).
- [Makeup and compressor evidence](dynamics/README.md), [threshold refinement](startup/threshold-exact-makeup-validation.json).
- [Linear path findings](linear/README.md), [next discriminating experiments](linear/NEXT.md).
- [Actual-source sanitizer report](validation/native-sanitizer.json): 3,726,800 stress sample checks; 304,920 identical-input in-place checks, maximum difference zero; invalid controls/samples/rates and Gain settling covered. Golden float math checks pass.
- VST3 validator passes natively and under x86_64/Rosetta: seven presets, mono/stereo, three rates/blocks, state restore, invalid state, unload. Both architectures are present; ad-hoc signature verifies.
- [MPC builds and checks](validation/mpc/results.json): native, ARM32, ARM64 and package validation pass; native host simulator passes at 32/128/512 blocks with no warnings/failures. Real-device audio and ARM runtime equivalence remain untested for this build.

The source/header and immutable local artifact hashes are recorded in CHECKPOINT.json and release manifests. WAVs, binaries and intermediate builds remain local. Some measurement paths reference the staging checkout used to render the data. Reproduction needs the local licensed reference plugin and untracked generated audio (or rerunning the probe generators). No proprietary source or binary inspection was used.

## Reproduction

Use the SDK Python environment with NumPy/SciPy/Numba, build the host and shared VST3 as documented in [desktop/README.md](../../desktop/README.md), and re-sign after JUCE metadata generation.

```sh
python tools/render_candidate_matrix.py --prior-index measurements/sample-accuracy-2026-12-14/baseline-v020-index.json --host /absolute/FatstackRender --candidate /absolute/frozen/FATSTACK.vst3 --output /absolute/fresh-matrix
python tools/evaluate_model_upgrade.py measurements/sample-accuracy-2026-12-14/baseline-v020-index.json /absolute/fresh-matrix/run-index.json /absolute/fresh-analysis
python tools/research_sample_holdout.py render --plugin /absolute/frozen/FATSTACK.vst3 --label freshCandidate
python tools/research_sample_holdout.py analyze --candidate-label freshCandidate --output /absolute/fresh-holdout-analysis
```

Host automation is implemented by splitting process blocks before event samples. It does not test VST3 intra-block parameter queues. Fixed/no-op event regressions are bit-identical to the earlier host outputs on the tested probes. See [host regression](automation/host-regression.json).

No new plugin installation or MPC restart was performed for 0.2.1.
