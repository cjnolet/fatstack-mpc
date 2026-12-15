# FATSTACK 0.2.3 — output fader and oversampling touch controls

This MPC hardware skin build adds a visible LEVEL fader beside the OUT meters and revises the oversampling buttons after on-device feedback about 0.2.2.

## Controls

- Drag LEVEL vertically to adjust final output from -24 to +6 dB. The yellow track mark is unity (0 dB), and the readout below shows the current setting. This uses the existing Output parameter, after Auto Gain and Mix. Its saved ID/order and Q-Link mapping are retained.
- Tap the native 1x/2x/4x/8x buttons for Oversampling. Each button binds directly to parameter 4 and has its own focusable touch target, with the caption drawn into its image. Oversampling is now advertised as editable/automatable, like the other user controls. The other four meter parameters remain non-automatable.
- Fatness, Color, Gain, Auto Gain, Mix, and the four live peak meters retain their 0.2.2 behavior. Defaults remain 4x, Auto Gain on, and 100% wet Mix.

UID CnFs, all eleven parameter IDs/order, seven persistent controls, 32-sample latency, core DSP, and the approved background are retained. This update changes the UI and Oversampling's host metadata. It does not change the processing algorithm.

## Validation

- Native, ARM32, and ARM64 builds; SDK validation: 0 errors, 0 warnings.
- Meter-aware SDK simulator: 19 passed, 0 warnings, 0 failures. Only the four volatile meter outputs are excluded from persistent-state equality, as documented in tests/meter_aware_host.py.
- ASan/UBSan: 60 stereo Output trim cases across all oversampling modes, 0/50/100% Mix and -24/-12/-6/0/+6 dB, with Auto Gain enabled. Output scales correctly after compensation and dry/wet mixing. A live gain change settles smoothly without overshoot.
- Existing ASan/UBSan feature regressions pass: 36 rate/block/mode dry-path cases, alias reduction probe, state restoration, meter response, channel isolation, and live/in-place operation.
- The host test loads the built dylib and checks all seven user controls are advertised as automatable; all four normalized Oversampling selections display the correct 1x/2x/4x/8x values. Nine rate/block combinations retain 30 Hz meter notifications, with a longest measured gap of 42.67 ms, and decay to silence.
- UI checks verify that each native Oversampling button has a direct binding and no later widget covers it, the native vertical Output fader and its dB readout share parameter 0, neither OUT meter is covered by the fader, and all 127 Mix frames remain opaque and unclipped.

The 0.2.2 Auto Gain measurements are preserved in autogain-tests.log: 54 RMS comparisons, with worst tone/noise/drum error 0.0014/0.0502/0.4486 dB. That processing is unchanged in 0.2.3. Auto Gain intentionally removes the saturation's added loudness; the LEVEL fader adjusts the final level.

Actual 0.2.3 touch behavior and hardware CPU still require an MPC test. The preview is generated from the layout and assets, not captured on the MPC.

## Build and install

Run from this directory using the MPC Plugin SDK's Python environment:

    python -B build_skin.py --sdk /absolute/path/to/mpc-plugin-builder-sdk
    python -B /absolute/path/to/mpc-plugin-builder-sdk/tools/build.py plugins/Fatstack
    python -B /absolute/path/to/mpc-plugin-builder-sdk/tools/package.py plugins/Fatstack --out dist

The package is dist/fatstack-0.2.3-mpc.zip. Copy its complete plugin folder into VST2 Plugins on the chosen drive. Requires MPC OS 3.10.1+ with Enable Enhancements and External Plugin Support enabled. Save the project before restarting the MPC app, then open External Plugins → FATSTACK. Device installation/restart require the user's agreement.

MPC Sample: effect/Knob FX, firmware 1.4.0+ with Dev Enhancements (Beta) and Custom Plug-In Support, installed through microSD SD Card Access. Knobs: Fatness/Color/Gain; SHIFT: Output/AutoGain/Mix. The touchscreen skin is for the other supported MPC models.

See BUILD-REPORT.md, BUILD-SNAPSHOT.json, and tests/ for results, provenance, and test sources.
