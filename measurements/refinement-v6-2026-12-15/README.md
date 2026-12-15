# FATSTACK 0.2.6: measured high-pass arithmetic

The complete plugin is closer to Sausage Fattener 1.4.1 on the tested recordings, but is **not sample accurate**. Both HP stages now use independently measured float coefficients, state and chained-FMA arithmetic. At 44.1 kHz each stage advances its own startup ramp only after its input wakes that stage. Color, dynamics, intermediate rounding and parts of control scheduling remain approximate.

All primary errors compare complete raw stereo recordings, including startup and silence. There is no alignment, gain fitting, normalization, latency correction or trimming. The reference is the user's locally installed VST3. Measurements use its public audio/parameter interface; no proprietary binary/source inspection was used. Raw audio and binaries stay local.

## Fresh validation frozen before rendering

Seed 2026121561 produces eight audio families plus a separate silence control at 44.1/48/96 kHz: broadband, synthesized bus, quiet/loud full-band chirps, transients, intermodulation, asymmetric channels and idle/reentry. Seven control settings include off-grid Color, positive/negative Gain and combined events around 1/31/63/64/65-frame boundaries. The main suite has 168 audio recordings and 21 silence controls at block 128. An additional 48 audio/6 silence conditions reuse those inputs at blocks 63/65; they are not independent new waveforms.

The source, compiled models, copied host, reference binary, inputs and plans were frozen before any output. The source remained unchanged afterward. [Fresh results](unseen-full-plugin/RESULTS.json) retain every failure and strict regression.

| Main audio | Cases | Mean RMS 0.2.5 → 0.2.6 FS | Worst sample 0.2.5 → 0.2.6 FS | Pass ≤1e-6 |
|---|---:|---:|---:|---:|
| 44.1 kHz | 56 | .00326945608 → .000249786967 | 1.97710419 → .203382492 | 0 → 5 |
| 48 kHz | 56 | .000322517010 → .000257143460 | .154253662 → .154151618 | 2 → 10 |
| 96 kHz | 56 | .000901097438 → .000717678357 | .0813391209 → .0815478563 | 1 → 10 |
| All main | 168 | .00149769017 → .000408202928 | 1.97710419 → .203382492 | 3 → 25 |

Main mean RMS falls 72.7%; 153 cases improve and 15 regress in RMS. Including the reused odd-block conditions, mean RMS falls .00290473449 → .000627718229 FS, with 195 improvements/21 regressions. Raw maxima improve in 167 and regress in 49 of those 216 audio conditions. There are 52 unique cases with either metric regressing; all remain recorded. All 27 silence controls pass the tolerance, retaining the reference's approximately 1e-18 FS signal.

The old strict rule prohibiting a per-rate/cohort worst-error increase **failed** on existing data: the 48 kHz worst error increases .0526686907 → .0533400178 FS. This failure was not removed. Before fresh rendering, a revised tradeoff rule was declared: mean complete-render RMS must improve at each adopted rate, and overall maximum error must not increase. That fresh rule passes, including main-only summaries; the fresh 96 kHz maximum still regresses by .000208735466 FS. This is an explicit tradeoff, not uniform improvement or a pass of the original rule. See [model lock](candidate/MODEL-LOCK.json) and [independent review](candidate/REVIEW.md).

## Existing regression and full spectrum

The 549 existing audio recordings improve in mean RMS from .000287498136 to .000111921545 FS (61.1%). Their overall maximum changes .256154537 → .255929470 FS; 73 pass 1e-6, including 72 of the 441-audio main matrix. There are 30 strict either-metric case regressions. The 67 silence controls are separate. [HP-pair integration evidence](hp-pair-own-wake/README.md) retains both the public-gain candidate and rejected alternatives.

All 81 warmed full-spectrum regression recordings improve both RMS and maximum error. Mean case RMS falls 8.82247020e-5 → 4.57048092e-6 FS (94.8%), with 15 → 45 raw passes at 1e-6. White noise reaches Nyquist; chirps cover 20 Hz to .49 Fs at quiet and moderate levels. Audible, ultrasonic and near-Nyquist residual powers improve in all 27 cases at each rate. Fine-band tables retain individual spectral/level regressions. These existing warm tests do not replace cold/automation validation or establish sample equality. See [spectrum evidence](spectrum/README.md).

## What is exact, and its limits

Causally isolated HP1 recordings match all 131,072 fresh 48/96 kHz samples; isolated two-HP recordings match 230,400. At 44.1 kHz, 1,536 active HP1 samples and 1,024 active cascade samples match, with approximately 1e-18 FS error only in preactivation silence. The own-wake clock matches all 18 targeted first-HP2-wake samples, where the previous shared clock matched none. These are stage-specific tests with later stages held asleep. The cascade tests explicitly replay their original warmup history.

The numerator is `b0, -2*b0, b0`. Measured float state uses one multiply followed by FMAs for b1, b2, -a1, -a2 in that order. At 44.1 kHz each coefficient receives 32 repeated float additions and holds the accumulated endpoint, without a target snap. At 48/96 kHz static measured coefficients apply. Both channels consume the same prepared coefficient set. Unmeasured sample rates keep the previous physical-parameter approximation. [Stability evidence](candidate/STABILITY.json) and independent checks cover every static denominator and all 33 startup snapshots per stage, not a general theorem about time-varying induced gain.

Color experiments remain research. A conditional C100 float kernel matches a separate isolated family, but lower Color and prior-history endpoints do not follow a recovered general law. Float-state-only, target-minus-current, previous-target-delta and bandwidth-neighbor hypotheses were rejected on full-path or endpoint constraints. No conditional coefficient lookup or experimental Color change is in 0.2.6. Failed experiments and their locks are retained under `color-*`.

The subsequent [closed-loop study](color-closed-loop/README.md) freezes 40 new reference recordings with phase/time/no-op controls and interval-wide isolation checks. Delayed first activation changes C100 feedthrough by three float ULP; one and four closed control loops retain that feedthrough but alter later response. This constrains initialization/history without identifying a unique target/update law. Those measurements did not change the frozen 0.2.6 source.

A further [coefficient-boundary study](color-b0-boundaries/README.md) retains 140 preregistered recordings. The upward transition fails its isolation checks and cannot support a coefficient-law conclusion. The isolated C100-to-C11 downward transition passes the signed, amplitude, scalar and channel controls; increment changes at offsets 33/65/97 support the declared phase-one diagnostic for this history. This does not select a complete general Color law or alter the production candidate.

The final [zero-target trial](color-zero-target-whole-path/README.md) removes only the exact-zero-gain identity shortcut from the already rejected float Color-ramp prototype. All 135 affected audio recordings regress in RMS; its mean audio RMS worsens 4.69% and tolerance passes fall from 73 to 1. The original HP-pair/old-ramp hashes are revalidated on all 616 existing recordings. The trial is rejected without new reference audio or production changes. A tiny positive smoothed gain and an exactly zero state remain distinct; this failure does not establish the reference's internal implementation.

[Residual localization](residual-localization/README.md) finds all 556 main-suite samples above .05 FS error within the first 20 ms, around rapid combined controls. However, 84.7% of candidate squared error is after 100 ms, and a static low-Color setting contributes substantial sustained residual. Idle/reentry windows contribute little error in this particular suite. Joint controls prevent unique stage attribution; startup repair alone will not resolve the remaining RMS.

## Actual artifacts and runtime validation

Canonical source SHA-256: `c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167`.

Universal macOS VST3 executable SHA-256: `0a162d987e0995a6db562529514728681937e189944463c2c4b5874569120e24`.

The actual ad-hoc-signed VST3 matches the locked native model's audio bytes and complete raw metrics in all 1,102 checks: 243 candidate fresh, 243 baseline fresh, 616 candidate legacy. These counts include silence controls and repeated odd-block input conditions. A concurrent output-parent creation failure is preserved as attempt 1; the unchanged frozen verification then passed after creating the common parent. See [artifact proof](unseen-full-plugin/actual-vst/PROOF.json).

Those artifact/native equalities and primary reference summaries use the native Apple Silicon host. A subsequent [Intel/Rosetta check](x86_64-vst/README.md) reruns the same 243 fresh conditions with the same universal plugin and host. Only three of 216 audio recordings are bitwise equal to Apple Silicon (all 27 silence controls also match); worst cross-architecture difference is 2.45571136e-5 FS. Mean recording RMS difference is 2.96727804e-7 FS. Every per-case difference and raw reference metric is retained. Universal binary support and successful functional validation do not establish architecture-independent sample identity. No candidate change followed this observation.

Both arm64 and x86_64 macOS validators pass plugin loading, four controls, seven presets, mono/stereo rendering at three rates/three blocks, state and invalid-state behavior. Native/ARM32/ARM64 MPC builds succeed; the SDK package validator reports zero errors/warnings (compilation retains existing warnings). The 19-check SDK host passes. ZIP CRC passes; all 11 plugin payload files match built bytes. The twelfth file is the SDK-generated INSTALL.txt.

The exact source passes ASan/UBSan at O1 and O3: 3,726,800 stress checks and 304,920 exact alias checks per build. The extension includes 7,575,990 block-edge comparisons, 484 zero-frame calls, delayed HP2 wake, timeout boundaries and all 32 frozen HP fixtures. No sanitizer finding occurred; macOS leak detection remains unavailable. See [runtime evidence](candidate/sanitizer/FINDINGS.md).

Local artifacts are under `dist/0.2.6/`. The raw MPC ZIP SHA-256 is `7cc5f4e2a2bd8b7a2a76a4c49f63102e627928535c54fc91f4f2df1e7e8579f2`. No plugin installation or MPC restart occurred from this DSP work. The later local skin 0.2.12 reconciles the other chat's frozen 0.2.11 meter/clip work with this unchanged core; integration evidence is under `mpc-skin/integration-v0212/`. The frozen 0.2.11 artifact remains separate for its hardware trial.

## Reproduction and next work

The research tools preserve generation, source locks, model trials, saved waveform hashes and reports. `tools/validate_unseen_full_plugin_v6.py` prepares/locks/renders/scores the fresh suite. The actual-VST runner lives under `unseen-full-plugin/actual-vst/`; `spectrum/run.py` and `spectrum/finalize.py` reproduce the warm diagnostic. Existing locked destinations refuse overwrites; use a fresh destination and restore the locally retained reference inputs when reproducing.

No metric here establishes universal or perceptual identity. [NEXT.md](NEXT.md) records the remaining general Color law, activity, startup and dynamics work.
