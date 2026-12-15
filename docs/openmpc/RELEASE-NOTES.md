FATSTACK 0.2.13 is an initial MPC preview under the MIT license.

- Supplied FreqHeads skin with live dark-metal knobs/pointers and purple/gold rings, stereo meters, Output fader, Oversampling tap menu, Auto Gain toggle and draggable numeric Mix.
- Meters cover −60…+6 dBFS; only reached zero/positive cells become red, with a 750 ms overload-peak hold.
- Output remains −24…+12 dB, with an actual-gain readout and unlabeled marks aligned with the meter. Factory presets preserve Output; saved chunks restore their saved dB.
- Default 4× oversampling, Auto Gain Off, Mix 100%; 15 stable parameter IDs/order and 32-frame latency.
- Reconciled measured raw 0.2.6 core and existing idle/wake meter repair.

Requires MPC OS 3.10.1 or later with Enable Enhancements and External Plugin Support. MPC Sample effects/Knob FX require firmware 1.4.0+ with Dev Enhancements and Custom Plug-In Support, installed through microSD SD Card Access; the Sample does not display this skin.

Validation: native/ARM32/ARM64, SDK validator, ASan/UBSan, canonical parity (2,293,095 samples/max0 after 32 frames), features, 42 clipping cases, 54 Auto Gain comparisons, native/instrumented preset/state/idle tests, 84 Output-preserving selections and 54 recoveries per host. Per-CPU portable catalog checks pass with five filmstrips taller than the suggested 16384px. Full evidence and hashes are in docs/openmpc and mpc-skin/integration-v0213/freqheads-final.

Offline only for this release: skin rendering/touch/menu behavior, extended hardware idle recovery and MPC CPU need confirmation. Screenshot is a build-time composition; knob lighting/rings, meter density and fader finish are native approximations, not pixel-identical. No hardware Verified or exact commercial-reference claim. Device operations remain paused for the user's OS update.

Original FATSTACK code is MIT. Complete BSD fastapprox, inMusic SDK MIT and OpenMPC installer/tool MIT notices are retained. No bundled audio samples or proprietary firmware.
