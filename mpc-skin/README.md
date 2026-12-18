# Fatstack 1.0.0 release candidate

Fatstack by FreqHeads is a stereo saturation and peak-compression effect. Shape the sound with Gain, Fatness and Color; blend with Mix and manage levels with Auto Gain and Output.

New instances and all seven factory presets use **1× oversampling**, Auto Gain Off and Mix 100%. Optional 2×, 4× and 8× modes remain available. Saved projects retain their explicit settings; factory presets preserve Output trim. Gain spans −36…+36 dB and Output spans −24…+12 dB.

The 1280×628 page retains its layout and touch targets. Native filmstrips now have 65 frames; every texture stays below 16384 pixels. Oversampling closes on any selection, including the current choice; Mix closes about 400 ms after edits stop. Outside taps dismiss either popup. All 17 parameter IDs, CnFs identity, Q-Links and 32-frame latency remain stable.

This candidate packages current main DSP; separate experimental research is excluded. Internal parity does not establish sample accuracy or listening equivalence to Sausage Fattener.

Requires MPC OS 3.10.1+ with Enable Enhancements and External Plugin Support. This exact build is user-verified on MPC XL (Gen2), OS 3.11.0.12, on December 18, 2026. UI fit, 1× defaults, audio/controls, presets, both popups, Q-Links and save/reload passed. Gen1 is unverified. The preview is a composition of shipped assets, not a hardware capture. Original code is MIT licensed; third-party notices are included.

Build in an isolated stage with `python3 tools/build_mpc.py --sdk /path/to/mpc-plugin-builder-sdk`. The installed SDK folder is `FreqHeads - VST - Fatstack`. See [1.0 release preparation](../docs/release-1.0/README.md).
