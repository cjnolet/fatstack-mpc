# FATSTACK 0.2.2 — MPC skin and meter fixes

This isolated build fixes the 0.2.1 hardware feedback. The original source checkout and the previous 0.2.1 package remain untouched.

## Changes

- The four peak meters publish fresh values to the host at 30 Hz. Previously only the plugin's internal parameter values changed, so the screen could show stale levels until another host refresh.
- Mix uses fully opaque, padded film-strip frames and an opaque value box. These cover the artwork's fixed example slider, glow, thumb, and value. The live thumb remains within its bounds at 0% and 100%.
- Oversampling uses four labelled touch buttons (1x, 2x, 4x, 8x), replacing the popup that was empty on the MPC. Q-Link/data-wheel stepping is retained.
- Auto Gain now measures average energy over one second instead of 250 ms, reducing gain movement on individual drum hits. It matches the input's average RMS level. Its output is expected to be quieter than Auto Gain off when the saturation adds loudness. Gain still changes input drive; Output sets final level after compensation.

The frozen saturation core, UID CnFs, all eleven parameter IDs/order, seven persistent controls, preset mapping, and 32-sample reported latency are retained. The approved background PNG is unchanged. Defaults remain 4x, Auto Gain on, Mix 100%.

## Validation

- Native macOS, ARM32, ARM64 compilation; SDK validator: 0 errors, 0 warnings.
- Meter-aware SDK host: 19 passed, 0 warnings, 0 failures. As in 0.2.1, only the four volatile non-automatable meter outputs are excluded from persistent-state equality.
- A separate host loads the built dylib, caches screen values, and updates them only on VST host notifications. Nine rate/block combinations at 44.1/48/96 kHz and 32/128/512 frames all receive about 30 updates/sec per meter; maximum measured gap 42.67 ms. Input/output response, stereo values, decay to silence, notification limits, and exclusion from automation lanes pass.
- All 127 Mix asset frames have opaque coverage and an unclipped thumb. Four explicit oversampling button labels/IDs and meter/slider bindings pass. See mix-regression-preview.png.
- ASan/UBSan feature tests pass: 36 rate/block/mode dry-path cases, exact 32-sample dry alignment, oversampling alias check, state, meters, channel isolation, live controls, and in-place processing.
- ASan/UBSan Auto Gain tests: 54 bypass RMS comparisons using 31.5 Hz–16 kHz tones, filtered noise, and synthetic drums at 44.1/48/96 kHz. All modes are covered for noise/drums; tones use 4x. Worst RMS error: tones 0.0014 dB, noise 0.0502 dB, drums 0.4486 dB. These figures are for the documented test signals, Fatness 70%, Color 50%, Gain/Output 0 dB, wet Mix, and settled measurement windows. They measure RMS, not perceived loudness for every recording.
- With the former 250 ms measurement, the 44.1 kHz / 8x drum case differed by +1.503 dB from bypass; it now differs by +0.449 dB. The original diagnostic log is retained.

The new build still needs an on-device screen/touch/meter-rate check. The images are local layout previews. Hardware CPU has not been measured. Desktop VST3 builds are outside this skin-fix package.

## Installation

Use dist/fatstack-0.2.2-mpc.zip. It contains both ARM builds. Requires MPC OS 3.10.1+ with Preferences → Enhancements (Beta) → Enable Enhancements and External Plugin Support. The plugin folder belongs in the chosen drive's VST2 Plugins folder. Save the project before restarting the MPC app; then find FATSTACK under External Plugins. Installation and restart require the user's agreement.

On MPC Sample (firmware 1.4.0+), this effect runs as Knob FX from microSD with Dev Enhancements (Beta) and Custom Plug-In Support enabled. Its knobs are Fatness/Color/Gain, with Output/AutoGain/Mix under SHIFT. The touchscreen skin applies to the other supported MPC models.

## Rebuild

Use the existing MPC Plugin SDK and its Python environment:

    python -B build_skin.py --sdk /absolute/path/to/mpc-plugin-builder-sdk
    python -B /absolute/path/to/mpc-plugin-builder-sdk/tools/build.py plugins/Fatstack
    python -B /absolute/path/to/mpc-plugin-builder-sdk/tools/package.py plugins/Fatstack --out dist

See BUILD-SNAPSHOT.json for provenance and hashes, BUILD-REPORT.md for log paths, and tests/ for the regression sources. The SDK and frozen core are not modified by this build.
