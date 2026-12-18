# Fatstack 0.2.19

Make your leads bigger, your bass hit harder, and your drums demand attention. Fatstack adds body, punch, and attitude to put your sound front and center.

Fatstack is a stereo saturation and peak-compression effect by FreqHeads. This build includes the hardware-confirmed 0.2.18 popup repair and changes the plugin display name from FATSTACK to Fatstack. Original code is MIT licensed; third-party notices are retained.

Oversampling opens a labeled 1x/2x/4x/8x popup. Choosing any row closes it, including the current selection. MIX opens a horizontal slider and closes about 400 ms after edits stop. Tapping outside cancels either popup. There are no X controls. Popup timing and screen refresh do not require host idle callbacks or audio processing.

The approved artwork, all 17 parameter IDs/order, 32-frame latency, 1x oversampling default, Auto Gain Off, MIX 100%, -24 to +12 dB Output and -60 to +6 dBFS meters are retained. Factory presets preserve Output; saved chunks restore their own values. The current row in the Oversampling menu has a conditional transparent close target because native radio buttons emit no value-change event when reselected.

The published 0.2.19 UI baseline used the raw 0.2.6 DSP. Current unreleased source also contains the reconciled Gain mapping and the validated Color target, interpolation and conditional sleep/resume correction. See [Color validation](../measurements/color-correction-2026-12-18/README.md) for exact active-region comparisons, built-artifact checks and remaining whole-plugin differences. Internal canonical parity alone does not establish commercial-plugin identity.

The 0.2.18 build was installed on an MPC XL, OS 3.11.0.12, on December 15, 2026; the user confirmed that the skin, controls and both popup closures work. Version 0.2.19 adds only case-sensitive display-name metadata and a matching tab label; it is locally validated and has not been installed. CPU and Gen1 hardware remain unmeasured. The image is an offline native-asset preview, not a device capture.

Build with the Akai MPC Plugin SDK using `tools/build.py mpc-skin/plugins/Fatstack`, then package using its package tool or the OpenMPC tools described in docs/openmpc. The SDK folder is `FreqHeads - VST - Fatstack`. Requires MPC OS 3.10.1+, Enable Enhancements and External Plugin Support. MPC Sample Knob FX require firmware 1.4.0+ and microSD installation; the Sample does not show this skin.
