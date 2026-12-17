# Fatstack user guide

Make your leads bigger, your bass hit harder, and your drums demand attention. Fatstack adds body, punch, and attitude to put your sound front and center.

Fatstack adds weight, warmth and punch through stereo saturation and peak compression. Shape the sound with Fatness and Color, blend it with Mix, and manage level with Auto Gain, Output and stereo peak meters. Oversampling helps reduce aliasing when pushing the effect harder.

## Quick start

Insert Fatstack on a track or bus, start with modest Fatness and Color near zero, and leave Output at 0 dB. Raise Fatness until the sound has the body you want, then add Color for brightness and bite. Match loudness with Output when comparing bypass. The software defaults are 4x oversampling, Auto Gain Off and Mix 100%; these are not a factory-preset recommendation for every source.

## Controls

| Control | Use |
| --- | --- |
| Fatness | Adds saturation and peak compression for a denser sound. |
| Color | Shapes brightness and high-frequency character. |
| Gain | Drives the wet processing path, from −36 to +36 dB. This changes how later compression and limiting respond; Output controls the final mixed level. |
| Output | Final level after dry/wet blending, from -24 to +12 dB; factory preset changes preserve it. |
| Mix | Dry/wet blend from 0 to 100%; tap the value to open the slider. It closes about 400 ms after edits stop. |
| Auto Gain | Smoothly compensates the processed level toward the input RMS. It defaults Off and is not a limiter or loudness standard. |
| Oversampling | Tap the value for 1x, 2x, 4x or 8x. Selecting a row closes the popup, including the current choice. |
| Input/output meters | Stereo peaks over -60 to +6 dBFS. Reached upper cells turn red at clipping, with a 750 ms hold. |

## Mixing ideas

Use modest Fatness to add body to a lead, increase it for a more assertive bass, or blend a heavily processed drum sound with the dry signal. Back off Fatness or Mix if transients soften too much. Use the Output fader to keep the signal at the level your mix needs; a louder setting can skew a bypass comparison.

## Oversampling and CPU

Higher oversampling reduces aliasing while increasing work. All four engines are prepared ahead of time; mode changes crossfade without allocating in the audio callback. The aligned dry/wet paths share the reported 32-frame latency. Mix at zero does not bypass processing; host bypass behavior depends on the MPC. No on-device CPU percentage or Gen1 performance claim has been measured. Use lower factors for less exposed sources or many instances, and render tracks when needed.

## Compatibility and installation

Requires MPC OS 3.10.1+ with Enable Enhancements and External Plugin Support. The folder is `FreqHeads - VST - Fatstack`; the UID remains CnFs and all 17 parameter IDs/order are retained. Save projects before restarting the MPC app. Legacy chunk tests verify saved control values; host project lookup across manufacturer/name changes still needs separate confirmation. The 0.2.18 skin/popup behavior was confirmed on MPC XL / OS 3.11.0.12, while local 0.2.21 combines the Gain–Fatness–Color layout with raw 0.2.9 and passes local integration validation; the exact package was subsequently installed with a user-approved app restart, and its hardware UI/audio feedback remains pending ([deployment record](../mpc-skin/integration-v0221/deployment.json)). See [build instructions](BUILD.md) and [local integration status](../mpc-skin/INTEGRATION.md).

## Gain layout and compatibility

The main knobs are Gain on the left, Fatness in the middle and Color on the right. Screen Q-Links 13–16 follow Gain/Fatness/Color/Output; parameter IDs/order and Program Mode mappings remain unchanged. Gain previously spanned −24…+24 dB. Saved dB values migrate within the tested float tolerance, while external normalized automation covers the new −36…+36 dB span and should be reviewed. Factory programs start Gain at 0 dB and preserve the current Output trim.

Reference comparisons use the raw macOS plugin. The enhanced MPC path adds processing features; its internal core-parity configuration is 1x oversampling, Auto Gain Off, Mix 100% and Output 0 dB, accounting for its fixed latency. Default 4x intentionally differs from that configuration. Matching is incomplete: remaining startup, Color and dynamics errors are recorded in the [Gain validation report](../measurements/refinement-v9-2026-12-15/README.md).
