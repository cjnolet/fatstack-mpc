# FATSTACK 0.2.4 measured refinement

The actual rebuilt VST3 is closer to Sausage Fattener 1.4.1 on aggregate, primarily at 44.1 kHz. It is **not sample accurate**. All non-silence cases below still fail a raw maximum-sample-error tolerance of 1e-6. No alignment, fitted gain, latency compensation, or startup removal is used for the primary results.

## Complete-render comparisons

| Cohort | Audio cases | Mean absolute error RMS, before → after | Worst absolute sample error, before → after | Median relative RMS error, dB, before → after |
|---|---:|---:|---:|---:|
| Existing grid/rate/block matrix | 441 | 0.000247238 → 0.000214291 | 0.0632517 → 0.0491604 | -64.63 → -65.29 |
| Previously used additional suite | 108 | 0.000592118 → 0.000587334 | 0.2561396 → 0.2561545 | -64.54 → -64.86 |
| New locked seed 2026121512 suite | 36 | 0.000539489 → 0.000514075 | 0.0296720 → 0.0223533 | -61.30 → -61.84 |

The 441-case matrix improves mean RMS error 13.3% and worst sample error 22.3%; RMS improves in 329 cases and regresses in 52, with 60 ties. Its 49 named silence controls are separate. The 108-case suite improves mean RMS 0.81% but slightly worsens its worst error; 30 cases regress in at least one metric. The new suite improves mean RMS 4.71% and its worst error 24.7%, with 11 cases regressing in at least one metric. All 18 reused-suite and 12 new-suite silence controls pass. Counts describe their own cohorts and must not be summed as independent datasets.

The new suite's source, inputs, plans, host, reference binary, and both candidate binaries were frozen before rendering and checked afterward. It uses new signals, off-grid controls, and odd-frame Gain/control events at 44.1/48/96 kHz. No refitting followed these results. Existing matrices and previous holdouts are selection/regression data, not unseen evidence. See [new suite protocol](unseen-v024/PROTOCOL.md), [all new results](unseen-v024/README.md), and [reused results](reused-holdout-v024/REPORT.md).

## Algorithm changes

- A quarter-strength physical high-pass/startup refinement improves both full-render and settled mean errors on the selection matrix. Stronger blends and a full retune are rejected because they worsen settled response. Target gain and 48/96 kHz target anchors remain unchanged. This is a regularized model fit, not recovery of exact proprietary coefficients.
- The existing reference-F0 detector coordinate system now uses the independently measured P² normalization, with P = public_fast_db(0.1) * public_fast_db(-0.1). Release uses the float-rounded 32.9 ms coefficient at a fixed 44.1 kHz clock. Attack remains unchanged because independent fits vary by Fatness. See [dynamics evidence](dynamics/README.md).
- Color coefficient experiments are research only. The guarded trial passes a finite stability grid but worsens whole-plugin audio and is rejected. Production Color processing is unchanged. See [Color evidence](color/README.md).

A separate locked native HP-only validation uses seven new files, four control pairs, and three block sizes: 84 audio cases improve mean RMS 20.1% and worst sample error 0.0326538→0.0246844. Settled mean improves 0.63%, but settled maximum regresses 0.0011710→0.0013269. One early impulse unexpectedly clips and is retained; an additional separately frozen unclipped control is reported without altering the original aggregate. These prototype results do not replace actual VST3 results. See [HP selection and independent validation](hp-startup/README.md).

## Regressions and remaining work

At 96 kHz the complete candidate's mean RMS error slightly increases: 0.000294151→0.000294172 in the main matrix and 0.000589474→0.000589495 in the new suite. The main 48 kHz worst error increases 0.00615680→0.00619280 despite improved mean RMS. All per-rate and per-case rows are retained in [raw summary](release-analysis/raw-summary.json) and [compiled report](release-analysis/REPORT.md).

The 72 separate 250 ms automation windows improve RMS in 31 cases; overall median relative error slightly worsens -67.78→-67.68 dB, and worst error rises 0.0145758→0.0145951. These are event-window diagnostics, not complete-render acceptance. Remaining discrepancies include startup/filter arithmetic, Color history-dependent endpoints, idle-stage behavior, and dynamics/automation timing. A guessed whole-plugin silence gate was not added.

## Full-spectrum diagnostic

The full-band suite was rerendered through both frozen actual plugins at 44.1/48/96 kHz, with one warmup cycle. Three probes (quiet white noise and quiet/moderate logarithmic chirps) cover nine Fatness/Color settings. Chirps reach 21.609/23.520/47.040 kHz, with audible, near-Nyquist, and ultrasonic bands retained. The 81 warmed comparisons improve mean raw RMS slightly, 0.0000884176→0.0000882246; 28 improve, 11 worsen, 42 tie. Worst raw error regresses 0.00902599→0.00904769 at 96 kHz. Fifteen quiet/warmed comparisons meet 1e-6 in both versions, while the complete cold-start suites above have zero audio passes. These warmed results do not establish equality. [Spectrum results and band regressions](spectrum/README.md) retain every comparison.

## Build and verification

Raw source SHA-256: `8de1be7ed587027b1a3bdaaaf58b375cc8b8641b9a28ba2f8c24ce0529b8c056`.

The source sanitizer passes 3,726,800 stress sample checks and 304,920 identical-input in-place checks, seven public-math golden values, nonfinite parameter/audio/rate recovery, and limiter regressions. The signed universal Mac VST3 passes arm64 and x86_64 host validators, mono/stereo, all seven presets, 44.1/48/96 kHz, 32/128/512 frames, state restore and invalid-state handling. Native/ARM32/ARM64 MPC builds pass the SDK validator with zero errors/warnings; two pre-existing unused-constant compiler warnings remain. The native SDK simulator passes all 19 checks. [Validation](validation.json), [source hashes](SOURCE-SHA256.json), and [local artifact hashes](ARTIFACTS-SHA256.json) record the build.

Local raw builds are frozen under `dist/0.2.4/`, preserving all earlier versions. Shared-core skin 0.2.9 preserves the reconciled 0.2.8 UI and preset Output behavior. Its internal parity tests establish agreement between our wrappers, not agreement with Sausage Fattener. No candidate from this work was installed or restarted on the MPC or copied into the Mac plugin directory.

## Reproduction

Use the SDK Python environment described in the desktop build notes. Build and sign before rendering; use a fresh output directory. Existing WAVs are local and ignored by Git.

```sh
python tools/render_candidate_matrix.py --prior-index measurements/sample-accuracy-2026-12-15/release-0.2.3/run-index.json --host build-mac/FatstackRender_artefacts/Release/FatstackRender --candidate dist/0.2.4/FATSTACK.vst3 --output measurements/refinement-v4-2026-12-15/release-0.2.4
python tools/evaluate_model_upgrade.py measurements/sample-accuracy-2026-12-15/release-0.2.3/run-index.json measurements/refinement-v4-2026-12-15/release-0.2.4/run-index.json measurements/refinement-v4-2026-12-15/release-analysis
```

Research scripts, pinned prototype sources, plans, and output hashes accompany accepted and rejected experiments. Absolute paths in local provenance identify the measured checkout and frozen inputs; regenerate into fresh roots rather than editing frozen recordings.
