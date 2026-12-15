# C0 makeup and linked-dynamics isolation

The new public-audio experiment strongly constrains the makeup application clock, but does not identify an exact compressor law. Both actual plugins produce bitwise-identical complete outputs across host blocks 1/31/63/64/65 in every condition. The current per-sample makeup model predicts the uncompressed reference witness within 5.59e-9 FS; a one-sample delay produces 9.48e-6 FS and coarse holds produce roughly .0003–.0006 FS. The remaining linked-dynamics witness error reaches 1.08e-6 FS. No source candidate, fitted attack/release or product change results from this experiment.

## Existing v7 error was first localized

`EXISTING-DATA.json` recomputes all 66 existing v7 audio comparisons, pins 132 complete WAV file hashes and retains early/late regions and the neighborhoods of combined-event maxima. The .2073186636 FS worst occurs at 96 kHz, block 65, `combined_events/program_bus.wav`, frame 226639 (2.360822917 seconds), left channel: reference −.3730314374, FATSTACK −.5803501010. It is 23,762 frames (.247520833 seconds) after the last event. It is not an early-startup maximum. The main block-128 chirp has a separate .2071985602 FS maximum at .332625 seconds.

| Frozen v7 setting | Audio recordings | Largest raw error FS | Mean recording RMS FS | Pass 1e-6 |
| --- | ---: | ---: | ---: | ---: |
| F0/C0/G0 | 9 | .00006377697 | 5.19888e-7 | 7 |
| F0/C.019/G−7.31 | 9 | .03608561 | .00153729 | 0 |
| F.137/C.089/G+3.73 | 9 | .06008211 | .00232369 | 0 |
| F.411/C.37/G−3.17 | 9 | .005562745 | .000382026 | 0 |
| F.793/C.73/G+6.29 | 15 | .002422750 | .0000195774 | 0 |
| Combined events | 15 | .2073187 | .00748183 | 0 |

At 96 kHz all three neutral F0/C0/G0 probes have maximum error at most 5.96046448e-8 FS. Static F0/C.019/G−7.31 already has .03608561 FS chirp error and .009628523 FS bus error. The existing cohort contains no Fatness-positive/C0 ablation: Color, Gain and Fatness are confounded outside the neutral condition. Those observations do not uniquely assign the large combined-event residual to the compressor. Odd-block conditions reuse the main bus waveform and are not new independent material.

## One frozen synthetic experiment

`run.py prepare` wrote `FROZEN-BEFORE.json` before any new plugin audio. It pins source207 `ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`, actual FATSTACK executable `56b19f3d84766a15e8809a541e651f0acbbf3c98674226fd660adcd4adb6ad12`, reference executable, public generic host, scripts, public math helper, inputs and exact parameter plans. Only public plugin audio/parameters and owned/public math are used; reference binary access is limited to hashing and normal plugin loading.

Rate is 96 kHz, with 32,785 frames, C0, Gain0 and nominal Output0 throughout. The known measured 96 kHz HP chain is used by the frozen source. The left witness alternates ±2^-12 each frame. The weak right channel repeats `[+,+,−,−] * 2^-11`. The strong-key file has the exact same left-channel bytes, while its right amplitude visits powers 2^-3, 2^-2, 2^-4, 2^-2, 2^-6 and 2^-3 at declared sample boundaries, with 2^-11 guards. No instrument recording, random amplitude fitting or phase correction is involved.

Seven cases are F0, F100, and F0→F100 at frames 8193/8223/8255/8256/8257 (8192 + 1/31/63/64/65). Each is rendered through actual reference and FATSTACK VST3 at blocks 1/31/63/64/65. There are 70 recordings per role, 140 complete WAVs total. The five block variants are deliberate duplicates for clock discrimination; they provide 14 unique input/control conditions per role.

All declared conditioning checks pass. The F0 strong-key output peaks at .282538 FS, below the limiter. Its left witness is bitwise equal to the F0 weak-input left witness in each plugin. Complete weak stereo output peaks below .049203 FS; the strong-key left witness peaks below .024576 FS. Every witness denominator exceeds .000272 FS. Continuous power-of-two guards keep the stages active. Only the quiet left channel supplies the linked-reduction inference because the strong right output can enter the limiter; complete raw stereo metrics remain reported as well.

## Makeup clock and precision constraints

The public helper uses the already accepted float decay `.99896240234375`, state target `1 + 39*Fatness`, explicit float FMA recurrence and public fastapprox dB math. No coefficient is fitted. Five application-clock predictions were locked before rendering; all share that same state trajectory.

| Makeup application clock | Worst complete witness error FS |
| --- | ---: |
| Update then apply every sample (current) | 5.58794e-9 |
| Apply one sample later | 9.48366e-6 |
| Hold on global 32-frame boundaries | .000291062 |
| Hold on global 64-frame boundaries | .000591467 |
| Hold each host block, block 31 | .000281700 |
| Hold each host block, block 65 | .000600721 |

Both actual plugins are bitwise identical across all five blocks for all 14 input/control conditions. The independent audit verifies 112 complete block comparisons, totaling 7,343,840 literal channel-sample pairs. This rules out the tested host/chunk-hold makeup-clock explanations for this C0 experiment. It does not constrain every internal clock under arbitrary Color, Gain, wake or silence histories.

Actual FATSTACK versus reference weak-input error is at most 3.72529e-9 FS in complete stereo and 1.86265e-9 FS in the left witness. This is very small, but is not bitwise identity. A stricter conditional model—one shared scalar acting on an unrounded F0 signal with only final output rounding—contains the current public makeup factor in 171,011/196,710 positive-F witness quantization intervals. Its failures show that this scalar/final-round-only model is insufficient at exact precision. Intermediate rounding or another small scalar-path detail remains plausible; this observation was sent to the separate stage-rounding investigation. No arbitrary output scale was fitted.

## Linked reduction and conditional arithmetic bounds

For each case, the strong/weak left ratio removes the actual reference makeup trajectory while keeping identical left input/filter history. Prediction uses the actual uncompressed F0 strong stereo waveform, unchanged accepted peak envelope (attack `.00839442`, release `.0006889700889587402`), current float threshold state and accepted P² measured-coordinate normalization. This is a reference-derived isolation, not a complete replacement-plugin model.

| Case (unique block-1 data) | Actual FATSTACK/reference left-witness max FS |
| --- | ---: |
| F0 | 2.91038e-11 |
| F100 | 2.62633e-7 |
| F0→F100 at 8193 | 1.05798e-6 |
| At 8223 | 1.05239e-6 |
| At 8255 | 1.05612e-6 |
| At 8256 | 1.07661e-6 |
| At 8257 | 1.07475e-6 |

Only two of these seven witness conditions pass 1e-6 FS; all five step failures are retained. The worst complete stereo error, including the strong right channel, is 1.78218e-5 FS. The accepted fixed-envelope/reference-makeup prediction tracks the actual FATSTACK residual closely. Its worst reduction-ratio discrepancy is about 6.5e-5 during the post-step threshold transition. This experiment does not establish whether that discrepancy originates in the envelope, threshold or their coordinate arithmetic.

After observing that residual, `THRESHOLD-ARITHMETIC-BEFORE.json` declared a separate exploratory comparison on the same frozen data: standard-dB versus public-fast-dB threshold targets, each with float delta-FMA, unfused float delta, unfused float weighted sum, or double delta-FMA smoothing. Attack, release, decay, normalization and reference makeup stay fixed. These eight algebra/precision variants have no fitted parameters and are not fresh validation.

The lowest mean RMS here is standard target/unfused float delta: 9.65044e-8 FS versus current 1.16856e-7 FS across six unique nonzero-F cases. Its maximum is 9.18284e-7 versus 1.07661e-6 FS. That improvement is insufficient to establish an exact law or justify a production change.

The follow-up also enumerates exact public-fastpow float ratio words inside conditional observed gain intervals at the declared compressed sample points. All 11 such points have compatible public gain words. Assuming the unchanged accepted envelope and scalar-coordinate/output-rounding model, these constrain an effective threshold interval. No tested threshold arithmetic fits all 11 intervals: current fits 0/11, and the best variants fit only 4/11. For example, at frame 10605 in the 8256-step case, the compatible effective threshold is .105400026–.105400519, while current state is .105407335 and all tested alternatives remain above .105405278. Therefore the tested threshold alternatives do not close the exact discrepancy. The envelope/coordinate assumptions remain material; these are conditional constraints, not direct observations of proprietary state.

## Integrity, retained evidence and next boundary

`INDEPENDENT-AUDIT.json` rechecks all 132 prior v7 WAV hashes, all 140 new complete WAV hashes/shapes/finite values, 70 actual host manifests against the plans, all 140 raw actual metric groups and every literal block equality. All pre-render and follow-up declarations remain unchanged. Frozen root207 and skin214 sources remain unchanged. `MANIFEST.json` selects source/text/provenance/metrics only; audio and public helper dylibs remain local.

The useful new constraint is that per-sample makeup and block independence hold tightly under guarded C0/F-only transitions, while a small unresolved linked-reduction arithmetic discrepancy remains. This does not explain or bound the much larger arbitrary Color/Gain combined-event residual. No attack retune, failed prior float-envelope alternative, history-dependent target lookup, candidate promotion, Git change, device operation or deployment was performed. A threshold change would require a new causal constraint and independent prediction evidence before promotion.
