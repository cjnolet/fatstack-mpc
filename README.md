# Fatstack

Make your leads bigger, your bass hit harder, and your drums demand attention. Fatstack adds body, punch, and attitude to put your sound front and center.

Fatstack by FreqHeads adds weight, warmth and punch through stereo saturation and peak compression. Shape tone with Gain, Fatness and Color, blend with Mix, and manage level with Auto Gain, Output and stereo peak meters. Original code is MIT licensed; third-party notices are retained.

## Local raw 0.2.9 and MPC 0.2.21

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

Iteration 15 rejects two proposed explanations for the remaining low-Color/startup discrepancy. A unity-preserving Float Color fallback fails eight of nine gates across 930 complete recordings, and one exact fixed-coefficient Float transposed-filter family is inconsistent with the reference impulse response. The accepted DSP remains unchanged. New latency measurements find zero signal-significant onset offset in all 54 conditions for both current VST3s and the tested native candidate; reported latency, tiny prefix differences, impulse-peak timing and EQ group delay remain separate. No waveform alignment or fitted delay enters the primary scores. See [what Color does](docs/COLOR-BEHAVIOR.md), [measured latency and its limits](docs/LATENCY-MEASUREMENTS.md), and [the complete investigation](measurements/refinement-v15-2026-12-16/README.md).
