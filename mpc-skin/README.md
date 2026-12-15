# FATSTACK 0.2.4 — skin repair and calibrated Output fader

This update repairs the blank editor reported on MPC after 0.2.3 and adds the requested +10 dB maximum and labelled Output scale.

## Controls and repair

- Drag LEVEL beside the OUT meters for -24 to +10 dB output trim, after Auto Gain and Mix. The default is 0 dB. Labels mark +10, +6, 0, -6, -12, -18 and -24 dB, with 0 highlighted. The fader is wider, and the current dB value appears below it.
- A new empty background component in 0.2.3 omitted the required custom-component handle field. The MPC received that exact file and then displayed a blank editor. The malformed component is removed. A regular PNG covers the static oversampling background instead.
- Output now uses the same film-strip Knob format as the working main knobs/Mix, with vertical dragging, replacing the newly introduced native TrackAndThumb entry.
- Oversampling retains the directly bound, focusable 1x/2x/4x/8x buttons and editable/automatable metadata introduced in 0.2.3. Captions are baked into the buttons so there is no separate caption widget above a touch target.

The approved artwork, frozen DSP core, UID CnFs, eleven parameter IDs/order, seven persistent controls, 32-sample latency and 30 Hz meter notifications are retained. The Output range is extended; saved 0.2.3 state chunks preserve their plain dB setting. Recorded host automation using normalized Output values follows the expanded range.

## Validation

- Native/ARM32/ARM64 builds; validator 0 errors, 0 warnings.
- Meter-aware SDK simulator: 19 passed, 0 warnings, 0 failures. Only four volatile meter outputs are excluded from persistent-state equality.
- ASan/UBSan: 72 stereo Output trim combinations across all modes and 0/50/100% Mix, with Auto Gain, from -24 through +10 dB; smooth live changes. The existing 36 rate/block/mode dry-path, aliasing, state, meter, channel-isolation and in-place regressions pass.
- Actual compiled v0.2.3 chunks at -24/-12/0/+6 dB retain their dB setting when loaded in v0.2.4.
- Nine built-plugin host cases: all seven user controls editable/automatable, all four oversampling choices map correctly, four meter notifications at 30 Hz, silence release; maximum measured notification gap 42.67 ms.
- A new strict custom-component check catches missing Data handles, including a rejected fixture representing the 0.2.3 omission. Layout/image tests cover all 127 Mix frames, uncovered button hit targets, fader frame opacity/bounds/orientation, seven tick captions, and parameter-0 fader/readout binding.

0.2.3 passed the previous local validator and still failed on the actual MPC. These checks therefore do not establish that 0.2.4 renders or responds correctly on hardware. Hardware confirmation is pending. The preview is generated from the assets/layout.

## Build/install

From this directory, using the MPC Plugin SDK Python environment:

    python -B build_skin.py --sdk /absolute/path/to/mpc-plugin-builder-sdk
    python -B /absolute/path/to/mpc-plugin-builder-sdk/tools/build.py plugins/Fatstack
    python -B /absolute/path/to/mpc-plugin-builder-sdk/tools/package.py plugins/Fatstack --out dist

The package is dist/fatstack-0.2.4-mpc.zip. Install its complete folder in the chosen drive's VST2 Plugins directory. Requires MPC OS 3.10.1+ with Enable Enhancements and External Plugin Support enabled. Save the project and restart the MPC app to rescan; open External Plugins → FATSTACK. Device writes and restarts require the user's agreement.

MPC Sample: effect/Knob FX, firmware 1.4.0+ with Dev Enhancements (Beta) and Custom Plug-In Support, installed through microSD SD Card Access. Knobs: Fatness/Color/Gain; SHIFT: Output/AutoGain/Mix.

## Reconciliation with the tuning conversation

Both histories are merged in commit 52d67c9. The root project contains DSP checkpoint b33e6d4 (version 0.2.1). This skin variant preserves its frozen 0.2.0-derived core and adds oversampling/Auto Gain/Mix/meters; its version number describes a separate source line. No source from the newer root DSP was overwritten. See INTEGRATION.md and INTEGRATION.json.

Previous Auto Gain test results in autogain-tests.log are retained for the unchanged compensation algorithm. See BUILD-REPORT.md, BUILD-SNAPSHOT.json, blank-screen-0.2.3-diagnostic.json and tests/ for provenance and validation.
