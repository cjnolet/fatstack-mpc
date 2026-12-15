# FATSTACK

The MPC standalone release is built from [mpc-skin/plugins/Fatstack](mpc-skin/plugins/Fatstack), with the approved skin, oversampling, Mix, Auto Gain and Output trim. See [the MPC README](mpc-skin/README.md) for controls, validation and limitations. Original FATSTACK code is [MIT-licensed](LICENSE); bundled third-party notices remain in [Content/THIRD_PARTY_NOTICES.txt](mpc-skin/plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt).

Stereo saturation, compression, and tone shaping for MPC hardware and macOS VST3. Manufacturer: Corey Nolet. FATSTACK is an independently developed response model and is not affiliated with Dada Life. Its adapted public fastapprox routines use the BSD-3-Clause license; see [third-party notices](plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt).

Version 0.2.6 reconstructs both measured high-pass stages with float state, explicit FMA arithmetic and independent startup clocks at 44.1/48/96 kHz. It retains separate activity timers, measured control/gain math, linked peak compression, Color EQ and soft limiting. **It is not sample accurate or a certified perceptual match to Sausage Fattener.** The [latest validation](measurements/refinement-v6-2026-12-15/README.md) reports 72.7% lower mean raw RMS on 168 fresh main audio recordings and 94.8% lower error on 81 existing full-spectrum warm recordings, alongside remaining failures and per-case/per-rate regressions. All comparisons retain complete raw output without alignment or gain fitting.

The four parameter IDs, order, ranges, plugin UID, and seven preset names remain compatible. Color 0 is now the neutral EQ setting; the Init preset and default Color have changed from 50 to 0. Saved projects retain their explicit parameter values and will use the revised DSP.

## MPC skin build 0.2.13

The [MPC skin variant](mpc-skin/README.md) combines canonical raw DSP 0.2.6 with the supplied FreqHeads design, live dark-metal knobs/rings, Oversampling tap menu, Auto Gain toggle, numeric Mix, −24…+12 dB Output and −60…+6 dBFS meters. Only the clipping region turns red. Existing idle recovery and Output-preserving factory presets remain intact. All fifteen parameter IDs/order are retained. [Core sharing](mpc-skin/CORE-SHARING.md) and [integration evidence](mpc-skin/INTEGRATION.md) document exact canonical parity and the oversampling rate adaptation. This is not proof of identity with another commercial plugin.

![FATSTACK skin preview](mpc-skin/skin-preview.png)

The image is a generated build-time preview; live readout font metrics can differ slightly on hardware. Version 0.2.13 is locally validated only. Installed 0.2.11 remains the device baseline while device operations are paused for the user's OS update. Initial OpenMPC registration uses the user-approved MIT license and a prerelease; no hardware/CPU claim is made for this skin.

## Build and use

- [MPC build and installation](docs/BUILD.md)
- [macOS VST3 build and offline host](desktop/README.md)
- [Measured DSP architecture and validation limits](docs/MODEL-V2.md)
- [Reference measurement workflow](docs/COMPARISON.md)

Local versioned raw builds are saved under `dist/0.2.6/`; earlier frozen checkpoints are retained. Generated audio and binaries remain local; source, probe definitions, metrics, and reports can be versioned.

MPC hardware requires MPC OS **3.10.1 or later**, with **Enable Enhancements** and **External Plugin Support** enabled under Preferences > Enhancements (Beta). Copy the complete `Corey Nolet - VST - FATSTACK` package folder into `VST2 Plugins` on the selected drive, save your project, and restart the MPC app to rescan. Effects also support MPC Sample Knob FX on firmware **1.4.0+**, installed through its microSD card in SD Card Access mode with MIDI Config > Dev Enhancements (Beta) > Custom Plug-In Support enabled.

No firmware modification is needed. The new version has been cross-compiled and tested in local hosts; installation and real-device audio checks are separate from those tests.

The other chat's layout and preset-Output changes are merged. Source reconciliation does not authorize another device installation.
