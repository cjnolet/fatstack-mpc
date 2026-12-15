# FATSTACK 0.2.6 — synchronized measured core

This update addresses the report that selecting factory presets did not move the controls. It also makes Auto Gain default to Off for new instances and all seven factory presets, as requested.

## Preset loading

The shared SDK's program loader changes its internal parameter values without notifying a host that caches screen values. A new local dispatcher adapter delegates normal VST behavior to the unchanged SDK, then publishes all seven user controls and requests a display refresh after a valid program selection or successful saved-state load. Invalid selections/chunks produce no false refresh. Reselecting the current preset resets edited values too. The audio process() and frozen DSP core are unchanged.

Factory programs remain in their original order: Init, House Bass, Drum Bus, Supersaw, Festival Drop, Warm Vocals, Master Glue. Each non-Init program produces distinct audio in the test probe. Existing projects retain their saved Auto Gain setting; the new default applies to new instances and selecting factory presets.

## Existing controls

LEVEL beside OUT meters spans -24 to +10 dB after Auto Gain/Mix, default 0 dB, with seven labelled ticks and highlighted unity. Oversampling has direct 1x/2x/4x/8x buttons, default 4x. Mix defaults to 100% wet. Four meters notify the host at 30 Hz. All 22 skin files are byte-identical to the user-confirmed working 0.2.4 package. The preview now shows Auto Gain Off.

The eleven parameter IDs/order, UID CnFs, preset order and 32-sample latency are retained. This local build combines the 0.2.5 wrapper/preset refresh with the canonical root 0.2.3 measured DSP, including separate float Fatness/Gain smoothing and the Color-controlled limiter knee. The generated core, helper, and BSD notice are verified by [sync_core.py](sync_core.py) and [CORE-SYNC.json](CORE-SYNC.json). The only core adaptation is its class/entry point and the internal rate cap needed for 8x oversampling. See [CORE-SHARING.md](CORE-SHARING.md) and INTEGRATION.md. This package has not been installed on the MPC.

## Validation

The synchronized core passes 2,293,095 canonical/wrapper sample checks with maximum error zero in 1x/Auto Gain off/100% Mix mode, after the declared 32-frame wrapper delay. Mono/stereo, five rates, variable blocks, off-grid controls, resets, and in-place/out-of-place operation are covered. The feature, full 54-case Auto Gain, and skin checks were rerun with ASan/UBSan where applicable; final source fingerprints and logs are in integration-v026/final-checks/. Enhanced modes intentionally change the reference response; these checks do not establish a sample-accurate match against Sausage Fattener.

- The cached-host test fails against the actual compiled 0.2.4 library: preset selection publishes no screen controls. It passes against 0.2.5 for all seven program states, distinct audio, same-program reset, saved-state refresh and invalid-load handling.
- Both that host and the plugin are also built with ASan/UBSan; the complete program/state/lifecycle test passes under sanitizers.
- Native/ARM32/ARM64 builds; SDK validator 0 errors, 0 warnings. Meter-aware SDK simulator: 19 passed, 0 warnings, 0 failures (only four volatile-meter state exclusions).
- Existing sanitizer feature tests pass: 72 Output gain cases through +10 dB; smooth live output; 36 rate/block/mode dry cases; state, aliasing, meters, stereo isolation and in-place operation.
- Actual previous-version state chunks preserve output dB and a saved Auto Gain On setting despite the new Off default. All seven factory presets start Off.
- Nine built-plugin rate/block cases retain 30 Hz meter notifications, four oversampling choices and seven editable user controls.
- Structural/layout checks pass, and skin-match-0.2.4.json records identical skin files. The user confirmed 0.2.4 renders and both LEVEL/Oversampling work. The 0.2.5 preset refresh still needs a hardware check.

## Build/install

From this directory, use the MPC Plugin SDK's Python environment:

    python -B sync_core.py
    python -B sync_core.py --check
    python -B build_skin.py --sdk /absolute/path/to/mpc-plugin-builder-sdk
    python -B /absolute/path/to/mpc-plugin-builder-sdk/tools/build.py plugins/Fatstack
    python -B /absolute/path/to/mpc-plugin-builder-sdk/tools/package.py plugins/Fatstack --out dist

Package: dist/fatstack-0.2.6-mpc.zip. Requires MPC OS 3.10.1+, Enable Enhancements and External Plugin Support. Install the complete folder under VST2 Plugins on the chosen drive, save the project and restart the MPC app to rescan. FATSTACK appears under External Plugins. Device writes/restarts require agreement.

MPC Sample: effect/Knob FX, firmware 1.4.0+ with Dev Enhancements (Beta) and Custom Plug-In Support, installed through microSD SD Card Access. Knobs: Fatness/Color/Gain; SHIFT: Output/AutoGain/Mix.

See BUILD-REPORT.md, BUILD-SNAPSHOT.json and tests/ for source/provenance/results. Native rendering probes do not establish hardware CPU or perceptual identity with another plugin.
