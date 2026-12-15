# FATSTACK

Stereo saturation, compression, and tone shaping for MPC hardware and macOS VST3. Manufacturer: Corey Nolet. FATSTACK is independently written and is not affiliated with Dada Life.

Version 0.2.0 replaces the initial approximation with a response model identified from locally rendered reference audio. It includes measured high-pass and Color EQ responses, drive, linked peak compression, makeup gain, soft limiting, and control/startup behavior. **It is not an exact or certified perceptual match to Sausage Fattener.** See the [latest measurements](measurements/model-v2-2026-12-14/README.md), including remaining waveform and startup differences.

The four parameter IDs, order, ranges, plugin UID, and seven preset names remain compatible. Color 0 is now the neutral EQ setting; the Init preset and default Color have changed from 50 to 0. Saved projects retain their explicit parameter values and will use the revised DSP.

## MPC skin build 0.2.3

The [self-contained MPC skin variant](mpc-skin/README.md) includes the approved artwork, a visible Output fader beside the OUT meters, directly bound oversampling buttons, 30 Hz meter notifications, corrected Mix graphics, and smoother Auto Gain. Its source, regression tests, and measured results are checked in under `mpc-skin/`. Build that directory to reproduce the 0.2.3 MPC package. The root project continues to document the 0.2.0 measured core and desktop VST3.

## Build and use

- [MPC build and installation](docs/BUILD.md)
- [macOS VST3 build and offline host](desktop/README.md)
- [Measured DSP architecture and validation limits](docs/MODEL-V2.md)
- [Reference measurement workflow](docs/COMPARISON.md)

Local versioned builds are saved under `dist/0.2.0/`. Generated audio and binaries remain local; source, probe definitions, metrics, and reports can be versioned.

MPC hardware requires MPC OS **3.10.1 or later**, with **Enable Enhancements** and **External Plugin Support** enabled under Preferences > Enhancements (Beta). Copy the complete `Corey Nolet - VST - FATSTACK` package folder into `VST2 Plugins` on the selected drive, save your project, and restart the MPC app to rescan. Effects also support MPC Sample Knob FX on firmware **1.4.0+**, installed through its microSD card in SD Card Access mode with MIDI Config > Dev Enhancements (Beta) > Custom Plug-In Support enabled.

No firmware modification is needed. The new version has been cross-compiled and tested in local hosts; installation and real-device audio checks are separate from those tests.
