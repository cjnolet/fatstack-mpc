# FATSTACK 0.2.5 activity and sample-accuracy work

Version 0.2.5 corrects quiet-stage behavior and reduces complete-render RMS error on newly generated idle/re-entry audio. It is **not sample accurate** with Sausage Fattener 1.4.1. Filter/startup arithmetic and other waveform differences remain. Rejected HP, Color and dynamics candidates are preserved as research and are absent from production.

All primary comparisons use complete, unaligned float recordings with identical boundaries. No output gain fitting, trimming, or latency compensation is applied. Settled tail windows, warmed spectra and fitted identification slopes are separate diagnostics.

## Actual compiled output

| Cohort | Audio cases | Mean raw RMS error, 0.2.4 → 0.2.5 | Worst raw sample error, 0.2.4 → 0.2.5 | Passing 1e-6, before → after |
|---|---:|---:|---:|---:|
| Existing grid/rate/block matrix | 441 | 0.000214291277 → 0.000214291252 | 0.049160421 → 0.049160421 | 0 → 0 |
| Reused additional suite | 108 | 0.000587333918 → 0.000586426247 | 0.256154478 → 0.256154537 | 0 → 0 |
| New idle/re-entry seed 2026121525 | 72 | 0.000036189073 → 0.000011315233 | 0.005650878 → 0.005650878 | 18 → 18 |
| Additional odd-block validation | 6 | 0.000033653908 → 0.000030677907 | 0.002621740 → 0.002621770 | 0 → 0 |

The new targeted suite improves raw RMS in 72/72 cases, with a **68.73% decrease in mean case RMS**. This is an idle/re-entry result, not a 68.73% improvement on general audio. Its maximum error improves in 38 cases, regresses in 14, and ties in 20. The largest maximum-error increase is 7.45058e-8 FS; the global worst is unchanged. Its 18 already-passing cases are never-active quiet noise; the other 54 still fail tolerance. All 18 named-silence controls pass separately. Extra 63/65-frame host tests improve RMS in 6/6 audio cases; their six named-silence controls also pass.

The existing matrix is essentially unchanged at audio-float precision. The reused suite improves RMS about 0.155%; the selected gate model improves all 18 reused re-entry cases. The nominal Output-unity correction creates small strict regressions on other recordings: across the 549 reused audio cases, RMS improves in 307 and regresses in 242; maximum error improves in 173 and regresses in 95. The union is 276 cases with at least one regression. All corrected outputs differ from the selected gate parent by at most one float ULP on this reused cohort, bounded by 5.96046e-8 FS. That bound describes candidate changes, not reference error, and does not apply universally to other cohorts. Every regression remains in [corrected regression results](idle-gate-corrected-regression/REPORT.md).

## What changed

The reference does not use a single whole-plugin idle bypass. Independent recordings show distinct switch-off points for makeup, Input Gain, and filters. Never-active subthreshold input stays raw even at large knob settings. After an active burst, a quiet tail can retain Fatness amplification while losing filters or negative Gain; positive Gain can keep later stages active. Stereo channels share each stage's activity decision.

The raw activation threshold was identified at adjacent float values: equality at float bits `0x3727c580` stays inactive, and `0x3727c581` activates. This holds for left-only and dual-channel inputs at 44.1/48/96 kHz. The threshold equals the adapted public math result `fast_db(-100.f) = 9.999959729611874e-6`, not the old approximate `1e-5` literal. The comparison is strict `>`. A separate actual-VST regression on those identified neighbors matches all 18 activation classifications; 16/18 also meet raw waveform tolerance. The two active 44.1 kHz startup cases still fail. This boundary check uses identification data, not unseen validation; its first harness launch used reference parameter IDs and is preserved separately from the corrected candidate-ID run.

Six stereo stages now have separate activity states: HP1, HP2, Color, Input Gain, compressor/makeup, and limiter. A sleeping stage wakes on input above the boundary; an active stage sleeps after one second with both input and output at or below it. Updates follow chunks of at most 64 host frames, including short calls and event splits. Controls and the envelope continue advancing; sleeping filters retain audio state. Keep-state had a small complete-recording RMS advantage over reset-state on reused data; this does not establish state retention for every possible history.

The active-path reference-F0 detector coordinates, P² normalization, attack/release and filter equations are retained. When HP stages sleep, the model exposes the independently measured full makeup/limiter law rather than carrying active HP calibration through a bypassed path. Internal stage precision and exact ownership of every normalization remain hypotheses, not recovered proprietary implementation details.

The exact stored normalized Output=0 dB anchor now decodes to unity during reset and processing. This removes an SDK float mapping residue without a broad near-zero tolerance or output-level fitting. Adjacent automation values retain the ordinary mapping.

## Frozen and independent evidence

The original gate selection used only earlier data. The derivative then added the separately identified threshold, exact Output anchor and version metadata before any new seed-2026121525 reference output was rendered. Source, inputs, plans, host and baseline artifact hashes were frozen; no fitting followed validation. New signals include quiet re-entry, threshold changes, alternate-channel activity and never-active noise, at off-grid Fatness/Color/Gain settings with odd-frame combined automation. See [the model lock](idle/unseen-seed2026121525/candidate-lock.json), [actual VST results](actual-vst/REPORT.md), and [odd-block checks](idle/odd-block-validation/results.json).

The baseline native bridge was first proven byte-identical to all 616 frozen old recordings, including events. Both actual signed VST3 versions then matched their locked native audio byte for byte on all 90 new main and 12 odd-block recordings per version (204 matches). The rebuilt 0.2.5 VST3 also matches all 490 native matrix audio hashes. These establish consistency between our compiled test paths; they do not establish equality with Sausage Fattener. [Independent review](REVIEW.md) recomputes the fresh raw metrics and documents remaining model assumptions.

A settled-tail identification window on 66 earlier kick cases reduces mean maximum residual from 1.1724e-5 to about 1.0e-11 in the original gate prototype. This diagnostic excludes startup and cannot replace complete-render results.

## Full-spectrum diagnostic

Actual warmed VST3 output was rechecked on 81 broadband-noise/chirp comparisons at 44.1/48/96 kHz, reaching 21.609/23.520/47.040 kHz. Mean raw RMS slightly worsens, 8.822462692e-5→8.822470200e-5; worst error rises 0.009047687→0.009047747. RMS improves in 41 and regresses in 40; 15/81 meet tolerance in both versions. All 1,620 band rows and 7,749 fine cells, including regressions, remain in [the spectrum report](spectrum/README.md). Largest output change is 5.96046e-8 FS, but tiny quiet chirp samples can differ by five ULP; the reused cohort's one-ULP bound must not be generalized here. Warmup makes this a separate settled diagnostic.

## Rejected and conditional research

- [HP arithmetic](hp/FINDINGS.md): 1,104 configurations at 48 kHz and 1,248 at 96 kHz failed the declared acceptance gate. Apparent aggregate gains came from Nyquist steps while impulses and broadband noise worsened. New power-of-two amplitude scaling is bitwise homogeneous, supporting further precision work rather than another physical retune.
- [Dynamics](dynamics/README.md): new independent keys strongly confirm peak-envelope topology. The locked float-arithmetic candidate worsens independent quiet/stereo RMS; production attack/envelope arithmetic is retained.
- [Color endpoints](color/README.md): frozen conditional endpoints improve new isolated 96 kHz/Color .04 measurements, but do not identify a general control law or exact coefficients. They use measured C0 input and are not installed as a production lookup. All complete endpoint regions still fail 1e-6.

## Builds and runtime checks

Canonical source SHA-256 is `6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee`; the public helper remains unchanged. Exact-source ASan/UBSan passes the established 3,726,800 stress sample checks and 304,920 alias checks, plus an O3 extension with 7,575,990 edge comparisons, 484 zero-frame calls and 2,829,312 guard checks across mono/stereo, in-place and partial/odd chunks. Alias maximum error is zero. macOS leak detection was unsupported; bounds and undefined-behavior checks remained enabled. See [runtime findings](native-candidate/FINDINGS.md).

The signed universal Mac VST3 passes arm64 and x86_64 host validation, all seven programs, mono/stereo, 44.1/48/96 kHz, block sizes and state handling. Native/ARM32/ARM64 raw MPC builds pass SDK validation and the 19-check simulator. Existing unused knee-constant compiler warnings remain; SDK validation reports zero errors/warnings.

Local skin 0.2.10 shares the exact core and preserves all 23 approved UI assets and Output-preserving factory programs. Its wrapper changes only version209→210. Core parity passes 2,293,095 samples with maximum zero, alongside 54 AGC cases, features, 70 preset Output-preservation operations, meter/legacy-state and sanitized host checks. [Integration evidence](../../mpc-skin/integration-v0210/RESULTS.json) records its package and source hashes. Internal parity is not reference equivalence.

Frozen local artifacts are `dist/0.2.5/FATSTACK.vst3`, the raw MPC ZIP under that directory, and `mpc-skin/dist/fatstack-0.2.10-mpc.zip`. Earlier versions are preserved. No new package was installed or restarted on the MPC, and the Mac plugin directory was not changed. Generated audio, binaries and the frozen generic host stay local; source, plans, metrics, hashes and reports are reviewable.
