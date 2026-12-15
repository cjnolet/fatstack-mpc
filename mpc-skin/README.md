# Fatstack 0.2.20 — local integration

Fatstack is a stereo saturation and peak-compression effect by FreqHeads. This local build combines accepted raw DSP 0.2.8 with the exact approved 0.2.19 interface, artwork and popup worker. Native/ARM builds and local integration checks pass. Nothing has been installed or published.

Oversampling opens a labeled 1x/2x/4x/8x popup. Selecting any row closes it, including the current choice. MIX opens a horizontal slider and closes about 400 ms after edits stop. Tap outside either popup to cancel. There are no X controls. Popup timing and refresh operate without host idle callbacks or audio processing.

All 17 parameter IDs/order and the CnFs UID are retained. Defaults remain 4x oversampling, Auto Gain Off and Mix 100%. Output is -24 to +12 dB; meters span -60 to +6 dBFS; latency is 32 frames. Factory programs preserve the live Output trim; saved chunks restore their own values. Popup state is transient and closes on reset, preset or chunk load. The worker pauses/joins around restore and joins before effect destruction.

The 0.2.18 interface was confirmed on MPC XL / OS 3.11.0.12. Exact 0.2.20 hardware behavior, CPU and Gen1 operation remain untested. The raw 0.2.8 DSP has separate accuracy evidence; this feature wrapper also adds oversampling, aligned Mix, Auto Gain and Output trim, so raw comparison results are not wrapper identity claims.

See [the user guide](../docs/USER_GUIDE.md), [source integration](INTEGRATION.md), [core sharing](CORE-SHARING.md) and [build instructions](../docs/BUILD.md). Install only a future complete validated package under VST2 Plugins; the expected folder name is `FreqHeads - VST - Fatstack`. No deployment is part of source reconciliation.
