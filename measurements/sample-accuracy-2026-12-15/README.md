# FATSTACK 0.2.3 DSP and 0.2.6 skin reconciliation

This December 15, 2026 checkpoint reconciles the two chats' committed histories and their actual DSP source. The raw MPC/Mac VST3 model is 0.2.3; the skin wrapper package is 0.2.6. Both use the same measured core. **FATSTACK still does not match Sausage Fattener sample accurately.**

## Algorithm improvement

Color controls the limiter's knee, not only the EQ. A separate float normalized-knee state starts at 0.9 and smooths toward `0.9f + 0.1f*Color` using the recovered FMA/stagnation-snap recurrence. The knee is `ceiling*kneeState`; its span is `ceiling-knee`. Color 100 is a hard clip once settled. Independent static/automated Color measurements validate this law at 44.1/96kHz, including odd event frames, within 3.71e-7 FS after reference-derived causal reconstruction. This is an isolated-stage result, not a whole-plugin equality claim. [Identification and independent validation](dynamics-v3/README.md).

The actual compiled VST3 retains the prior HP/Color coefficient math and compressor constants. No unstable coefficient candidate or unexplained envelope correction was added.

| Complete-render comparison | Before 0.2.2 | After 0.2.3 |
|---|---:|---:|
| 441-case regression: median relative waveform RMS error | -51.86dB | -64.63dB |
| Regression: mean absolute level error | 0.007627dB | 0.002151dB |
| Regression: worst raw sample error | 0.06325167FS | 0.06325167FS |
| Reused 108-case suite: median relative waveform RMS error | -52.19dB | -64.54dB |
| Reused suite: worst raw sample error | 0.25613958FS | 0.25613958FS |

[Full regression report](upgrade-analysis/REPORT.md) and [reused suite](reused-holdout-analysis/REPORT.md) report all cases without alignment, loudness fitting, resampling, or boundary trimming. Silence is separated. Full-spectrum regression extends 20 Hz to 0.49×sample-rate at 44.1/48/96kHz with 32/128/512-frame host blocks. These are reused development/validation data, not exhaustive coverage.

A genuinely new suite was generated only after freezing both models, using a new seed, signals, off-grid controls and odd-frame combined automation. On 36 audio cases, 0.2.3 improves RMS in 29 and maximum error in 23. Mean RMS error falls 65.0% (0.00218395→0.000764874), and median relative RMS changes −47.06→−59.52dB. **Worst raw sample error regresses 0.0507796→0.0524890FS**, on a 44.1kHz startup stereo-key case. All 36 audio cases still fail the 1e-6 criterion; all 12 separate silence cases pass. No model changes were made after those results. [New unseen validation, every failure and hashes](unseen-v023/README.md).

## Cross-chat reconciliation

Main incorporates c519968 and 52eb658, preserving the working skin repair, calibrated +10dB Output, preset refresh dispatcher, AGC-off default, and saved states. The skin's previously frozen 0.2.0-derived DSP is replaced with a generated copy of the canonical 0.2.3 source, the licensed math header and notice. [Core sharing and regeneration](../../mpc-skin/CORE-SHARING.md) records the only code adaptations: class name, entry suppression and higher internal rate cap for oversampling. Drift tests compare exact source hashes. The four raw parameters and all 11 wrapper parameter IDs/order remain intact; the approved 22 skin files are byte-identical to the other chat's 0.2.5 commit. Later UI/preset work in that chat remains its own follow-up.

Canonical processing and the wrapper's 1×/AGC-off/Mix100 path agree exactly in 2,293,095 compared samples after its declared 32-sample delay. This includes off-grid controls, variable block sizes, resets, aliasing, mono/stereo and 44.1–384kHz. Oversampled internal rates through 3.072MHz remain finite. Oversampling, AGC and partial Mix intentionally change the signal path; they are not reference-equivalence modes. [Core and wrapper validation](../../mpc-skin/integration-v026/final-checks/results.json).

## Builds and limits

- Native/ARM32/ARM64 raw and skin packages pass SDK validation with 0 errors/0 warnings. Representative native host simulations pass 19 checks. [Raw build evidence](mpc-v023/results.json), [skin build evidence](../../mpc-skin/integration-v026/sdk-build/results.json).
- Universal arm64/x86_64 VST3 validates on both architectures, with presets, layouts, rates/blocks, state restore, invalid state and unload. Its ad-hoc signature verifies.
- Actual-source ASan/UBSan passes 3,726,800 stress checks and 304,920 identical-input in-place checks, maximum aliasing error 0. Additional 100,005 analytic limiter cases cover Color 0–100 including hard clipping. [Source-bound sanitizer evidence](native-sanitizer-v023.json).
- Existing Output/dry/AGC tests, compiled preset/state/meter hosts, source drift and skin-structure tests pass for the reconciled wrapper. [Compiled host evidence](../../mpc-skin/integration-v026/built-host-checks-final/results.json).

The other chat manages device UI testing/installations. It reported user-confirmed 0.2.5 behavior; the new core-synced 0.2.6 package remains local and uninstalled. No deployment or restart was performed by this chat.

Startup, coefficient history and low-level stage activity still differ. New endpoint experiments confirm history-dependent Color output, but a coefficient candidate that improved some 44.1/96kHz tests develops unstable/marginal poles in 4/24 wider-domain cases. It is rejected for production. [Research and stability counterexamples](linear-v3/README.md). New quiet-tail probes expose additional stage-specific activity shortcuts; these observations are recorded but not implemented prematurely. [Activity research](activity/README.md).

Source and artifacts are hashed; selected evidence is versioned, while large WAVs, archives, binaries and numerical intermediates remain local. Reference rendering requires the user's licensed local plugin. No proprietary code or binary inspection was used.
