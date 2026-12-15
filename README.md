# FATSTACK

Experimental original stereo saturation effect for MPC XL and Live III, targeting MPC OS 3.10.1. Not affiliated with Dada Life. No claim of sonic equivalence. Manufacturer: Corey Nolet (provisional).

Clone the [Akai SDK](https://github.com/inmusic-software/mpc-plugin-builder-sdk), copy `plugins/Fatstack` into its `plugins/` directory, then run `python tools/build.py plugins/Fatstack` from the SDK root. Run the SDK host simulator before installing. Copy the resulting plugin folder into `VST2 Plugins` on your drive and enable External Plugin Support in Preferences > Enhancements (Beta). Initial source is not compiled or hardware tested. Custom art and reference matching remain pending.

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
