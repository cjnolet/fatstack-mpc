# FATSTACK

Stereo saturation, compression, and tone shaping for MPC hardware and macOS VST3. Manufacturer: Corey Nolet. FATSTACK is an independently developed response model and is not affiliated with Dada Life. Its adapted public fastapprox routines use the BSD-3-Clause license; see [third-party notices](plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt).

Version 0.2.2 refines the response model identified from locally rendered reference audio, including linear-threshold dynamics, measured float gain math, and separate Fatness/Gain smoothing. It includes measured high-pass and Color EQ responses, drive, linked peak compression, makeup gain, soft limiting, and control/startup behavior. **It is not an exact or certified perceptual match to Sausage Fattener.** See the [sample-accuracy work](measurements/sample-accuracy-2026-12-14/README.md), including remaining waveform and startup differences.

The four parameter IDs, order, ranges, plugin UID, and seven preset names remain compatible. Color 0 is now the neutral EQ setting; the Init preset and default Color have changed from 50 to 0. Saved projects retain their explicit parameter values and will use the revised DSP.

## Build and use

- [MPC build and installation](docs/BUILD.md)
- [macOS VST3 build and offline host](desktop/README.md)
- [Measured DSP architecture and validation limits](docs/MODEL-V2.md)
- [Reference measurement workflow](docs/COMPARISON.md)

Local versioned builds are saved under `dist/0.2.2/` (with the frozen `dist/0.2.0/` and `dist/0.2.1/` checkpoints retained). Generated audio and binaries remain local; source, probe definitions, metrics, and reports can be versioned.

MPC hardware requires MPC OS **3.10.1 or later**, with **Enable Enhancements** and **External Plugin Support** enabled under Preferences > Enhancements (Beta). Copy the complete `Corey Nolet - VST - FATSTACK` package folder into `VST2 Plugins` on the selected drive, save your project, and restart the MPC app to rescan. Effects also support MPC Sample Knob FX on firmware **1.4.0+**, installed through its microSD card in SD Card Access mode with MIDI Config > Dev Enhancements (Beta) > Custom Plug-In Support enabled.

No firmware modification is needed. The new version has been cross-compiled and tested in local hosts; installation and real-device audio checks are separate from those tests.
