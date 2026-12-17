# Fatstack

Make your leads bigger, your bass hit harder, and your drums demand attention. Fatstack adds body, punch, and attitude to put your sound front and center.

Fatstack by FreqHeads adds weight, warmth and punch through stereo saturation and peak compression. Shape tone with Gain, Fatness and Color, blend with Mix, and manage level with Auto Gain, Output and stereo peak meters. Original code is MIT licensed; third-party notices are retained.

## Local raw 0.2.9 and MPC 0.2.21

The source branch includes the unreleased V20 DSP correction below. The recorded MPC installation is the preceding verified 0.2.21 package.

Gain now spans −36 to +36 dB, matching the measured Sausage Fattener range. A shared float inverse preserves representable Gain targets through the desktop parameter interface. The MPC version incorporates the approved Gain–Fatness–Color layout and Q-Links, forwards normalized Gain directly, and repairs recognized old-range saved Gain values before refreshing controls. Permanent plugin identities and parameter IDs/order are retained.

The fresh Gain study passes all nine declared encoding gates: all 42 held windows match the reference bit for bit, and 41/42 complete recordings remain within 1e−6 FS. The remaining 44.1 kHz/+36 dB startup case and broader Color/dynamics differences remain. Complete recordings include silence, startup and tails; none of these 42 recordings is wholly bitwise identical. This is progress toward the reference, not whole-plugin sonic identity.

The local MPC package retains 17 parameters, default 4x oversampling, Auto Gain Off, Mix 100%, 32-frame latency and Output-preserving factory programs. Native/ARM builds, validator, integration and dedicated saved-state checks pass. The generic SDK host's four volatile-meter comparisons still fail, as on unchanged UI20; the established meter-aware host passes all persistent controls. The exact 0.2.21 package was subsequently installed on the user's MPC XL (OS 3.11.0.12): all 37 plugin file hashes verified, followed by a user-approved app restart. Editor/audio feedback remains pending; [deployment record](mpc-skin/integration-v0221/deployment.json). No binary release was published.

![Fatstack interface](mpc-skin/skin-preview.png)

This offline preview uses illustrative settings, including Auto Gain On; new instances default to Off. It is not a hardware capture.

- [MPC controls and local status](mpc-skin/README.md)
- [User guide](docs/USER_GUIDE.md)
- [Build instructions](docs/BUILD.md)
- [Core sharing](mpc-skin/CORE-SHARING.md)
- [Reference matching policy](docs/REFERENCE-MATCHING-POLICY.md)
- [Gain correction and retained validation limits](measurements/refinement-v9-2026-12-15/README.md)

Old saved dB values are retained within measured float quantization; normalized automation uses the expanded range and must be reviewed. For raw reference comparisons use the macOS raw plugin. The enhanced MPC path adds oversampling, Mix, Auto Gain, Output and latency; its internal core-parity checks use 1x, Auto Gain Off, Mix 100% and Output 0 dB.

## Latest reference investigation

[Iteration 23](measurements/refinement-v23-2026-12-17/README.md) rejects three further Color arithmetic/forcing models under complete-recording checks. Fresh-process polarity and callback tests retain exact actual/native parity, zero reported raw latency and unchanged input-response onsets. A tiny, repeatable reference signal depends on callback packing; approximating that signal still worsens some active-audio comparisons. Full independent audits preserve these failures. No DSP correction is accepted; the next investigation uses exact conditional instruction-family constraints.

[Iteration 22](measurements/refinement-v22-2026-12-16/README.md) rejects five Color smoothing models. The strongest reduces the targeted 96 kHz/Color 25% complete RMS errors by 91.6–94.8%, but worsens RMS at Color 100% and in 43 of the 84 recordings in the wider EQ test; worst spectral magnitude error grows from 0.258 to 0.684 dB. Full raw comparisons and independent PCM/FFT audits preserve those failures. The matched-cut timing study passes 176 complete actual/native comparisons and retains zero reported raw latency and signal-significant onset offsets without alignment. No Color correction is accepted; the canonical H2 source and installed MPC package remain unchanged.

[Iteration 21](measurements/refinement-v21-2026-12-16/README.md) preserves a short-silence replay candidate that passes 994 established and 48 additional reference nonregression panels, with independent full-metric audits and 54 unchanged causal onsets. It substantially reduces the targeted startup errors, but eight native callback conditions fail the prospective performance screen, including deadline overruns at high sample rates. The candidate is not promoted; canonical DSP remains the accepted V20 H2 source below. The new Color right-polarity test is null under exact controls, and Color discrepancies remain. No installation or release accompanies this research checkpoint.

[Iteration 20](measurements/refinement-v20-2026-12-16/README.md) accepts a long-idle Gain/Fatness control correction. In the original complete 44.1 kHz automation case, peak error falls from 0.967934 to 0.008568 FS and RMS error from 0.018129 to 0.000338 FS. Isolated Gain and Fatness startup RMS errors fall about 99.83% and 99.97%. Strict 930-record and fresh-prefix nonregression checks pass, with independent audits and complete built-VST3/native parity. The same core is validated in the approved MPC wrapper; its 17 IDs, layout, controls and 32-frame latency are retained.

The focused public-audio regression passes the fix and fails the old implementation. Neutral startup matches the reference through the first 100 ms across all eight tested prefixes, while shorter-silence automation and fixed low-Color errors remain. A redundant Color notification leaves every reference sample unchanged. Raw onset checks and reported latency remain zero; full reference comparisons use no alignment or compensation. This is an unreleased development checkpoint, with source version IDs unchanged; exact sonic identity and a full release are not established.

## Earlier reference investigations

Iteration 16 measures an unchanged held Color response across two pulse ages in one guarded history; a tiny long-memory difference remains. It rejects a raw-six coefficient model for instability and a normalized coefficient-ramp candidate under all nine broad audio gates across 930 complete recordings. No DSP update is accepted. The 72 fresh validation conditions remain sealed and unrendered. Onset, peak timing and EQ phase stay separate, with complete primary recordings unaligned. The next investigation measures Color transition motion directly across host buffer sizes. See [what Color does](docs/COLOR-BEHAVIOR.md), [latency measurements](docs/LATENCY-MEASUREMENTS.md), and [the complete iteration](measurements/refinement-v16-2026-12-16/README.md).

Color transition research now includes [iteration 17](measurements/refinement-v17-2026-12-16/README.md): tested first-output trajectories agree across buffers 64/127/128, but reference/FATSTACK first-output step patterns still differ. Measured audio onsets remain zero with unaligned full-recording scores. Accepted raw/Desktop 0.2.9 and MPC 0.2.21 are unchanged; exact sonic identity is not established.

[Measured spectrum gallery](measurements/refinement-v17-2026-12-16/spectrum-charts/README.md): six Color settings across 44.1/48/96 kHz, startup histories and input levels, with reference/FATSTACK overlays, signed magnitude errors and separate phase comparison.

The [full-waveform gallery](measurements/refinement-v18-2026-12-16/waveform-charts/README.md) exposes larger low-Color and rapid-automation residuals that averaged spectra can hide. Iteration 18 rejects one combined coefficient/audio-rounding model: all nine prospective gates fail across 930 complete stereo recordings. The accepted runtime stays unchanged; [results and limits](measurements/refinement-v18-2026-12-16/README.md).

[Iteration 19](measurements/refinement-v19-2026-12-16/README.md) separates held-control Color errors from the large 44.1 kHz automation transient. With all controls neutral, the first 100 ms match exactly in both channels; moving Gain or Fatness restores large errors. A single dormant-control policy passes a 1.31-billion-word refactor control but fails its complete 930-record trial and remains rejected. Raw/Desktop 0.2.9 and MPC 0.2.21 are unchanged.
