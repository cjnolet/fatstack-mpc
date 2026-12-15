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
| Gain | Adjusts the wet processing path's gain response, from -24 to +24 dB. |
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

Requires MPC OS 3.10.1+ with Enable Enhancements and External Plugin Support. The folder is `FreqHeads - VST - Fatstack`; the UID remains CnFs and all 17 parameter IDs/order are retained. Save projects before restarting the MPC app. Legacy chunk tests verify saved control values; host project lookup across manufacturer/name changes still needs separate confirmation. The 0.2.18 skin/popup behavior was confirmed on MPC XL / OS 3.11.0.12, while local 0.2.20 combines that interface with raw 0.2.8 and passes local integration validation and awaits separate hardware testing. See [build instructions](BUILD.md) and [local integration status](../mpc-skin/INTEGRATION.md).
