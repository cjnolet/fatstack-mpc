# Fatstack 0.2.21 — local integration

Fatstack is a stereo saturation and peak-compression effect by FreqHeads. This local build combines raw DSP 0.2.9 with the approved Gain–Fatness–Color layout and the current popup lifecycle. The main controls run Gain left, Fatness middle, Color right; screen Q-Links 13–16 follow Gain/Fatness/Color/Output. Gain spans −36…+36 dB. Native/ARM builds and local integration checks pass. This build has not been installed or published.

Oversampling opens a labeled 1x/2x/4x/8x popup. Selecting any row closes it, including the current choice. MIX opens a horizontal slider and closes about 400 ms after edits stop. Tap outside either popup to cancel. There are no X controls. Popup timing and refresh operate without host idle callbacks or audio processing.

All 17 parameter IDs/order and the CnFs UID are retained. Defaults remain 4x oversampling, Auto Gain Off and Mix 100%. Output is −24…+12 dB; meters span −60…+6 dBFS; latency is 32 frames. Factory programs preserve the live Output trim; saved chunks restore their own values. Popup state is transient and closes on reset, preset or chunk load. The worker pauses/joins around restore and joins before effect destruction.

New-range v2 Gain states retain their normalized words in the tested cohort. Recognized old-range v2 Gain records restore their saved dB through a local bounded observer; v1 retains its plain-value route. Native/sanitized old-state errors remain below 2e−5 dB. This is bounded float compatibility, not sample-identical old-project recall. External normalized automation rescales with the wider range. Other state loading remains with the unchanged SDK.

The 0.2.18 interface was confirmed on MPC XL / OS 3.11.0.12. Exact 0.2.21 layout/audio, CPU and Gen1 behavior remain untested on hardware. Raw Gain accuracy is separately measured; the enhanced wrapper intentionally adds oversampling, aligned Mix, Auto Gain and Output trim. Its internal parity path uses 1x, Auto Gain Off, Mix 100%, Output 0 dB and accounts for the 32-frame delay. Default 4x is not the raw reference-comparison configuration.

The preview uses illustrative control values, including Auto Gain On; actual defaults remain Off. See [the user guide](../docs/USER_GUIDE.md), [source integration](INTEGRATION.md), [core sharing](CORE-SHARING.md), [build instructions](../docs/BUILD.md) and [UI21 evidence](../measurements/refinement-v9-2026-12-15/gain-ui21/REPORT.md). The expected installation folder remains `FreqHeads - VST - Fatstack`. This checkpoint performs no device deployment or publication.
