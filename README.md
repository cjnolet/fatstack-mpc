# FATSTACK

Experimental original stereo saturation effect for MPC XL and Live III, targeting MPC OS 3.10.1. Not affiliated with Dada Life. No claim of sonic equivalence. Manufacturer: Corey Nolet (provisional).

Use the automated native build below; see the build guide for prerequisites and installation.

## User documentation
- [User guide: controls, sound, oversampling and CPU usage](docs/USER_GUIDE.md)

## Developer documentation
- [Build, installation and on-device limitations](docs/BUILD.md)
- [Sausage Fattener reference comparison](docs/COMPARISON.md)
- [Premium skin integration](plugins/Fatstack/SKIN.md)

## Desktop VST3
See [desktop build instructions](desktop/README.md) for the JUCE target and automated Pedalboard comparison. Both targets share `plugins/Fatstack/src/FatstackDSP.h`. Desktop compilation and runtime validation remain pending.

## Start here
- [Native MPC build and installation](docs/BUILD.md): XL / Live III, OS 3.10.1, USB and network deployment.
- [Desktop VST3 build](desktop/README.md): JUCE/CMake, macOS/Windows/Linux prerequisites.
- [End-to-end comparison and tuning](docs/COMPARISON.md): Pedalboard hosting, test probes, parameter sweeps, WAV reports and coefficient fitting.
- [Skin setup](plugins/Fatstack/SKIN.md): premium artwork integration.

Status: source prototype; compilation, licensed reference testing and hardware validation remain pending. Optimized coefficients are not automatically applied. No installable release is verified.

## Automated native build with final skin
From the FATSTACK repository root, clone the official MPC SDK alongside the repository, upload the full approved mockup to `plugins/Fatstack/assets/final-approved.png`, then run:
```sh
python3 -m pip install Pillow
python3 tools/build_mpc.py --sdk ../mpc-plugin-builder-sdk
```
The wrapper stages a fresh project in the SDK at `plugins/Fatstack-build`, generates the custom skin, checks required assets, builds, validates and runs the host simulator. It stops on errors and never installs on hardware. Output is under `plugins/Fatstack-build/build` in the SDK. Move the previous staging directory aside before rerunning. Use `--artwork /path/to/full.png` to override the source, or `--basic-skin` to explicitly build without premium artwork. The wrapper is not yet runtime-tested.
