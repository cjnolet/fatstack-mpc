# Building FATSTACK
Target: MPC XL and Live III, MPC OS 3.10.1, AArch64.
## Desktop cross-build (supported)
Install Git, Python 3 and a C++ toolchain. The SDK uses Zig by default and can bootstrap it. See https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/building.md .
```sh
git clone https://github.com/cjnolet/fatstack-mpc.git
git clone https://github.com/inmusic-software/mpc-plugin-builder-sdk.git
cd fatstack-mpc
python3 -m pip install Pillow
python3 tools/build_mpc.py --sdk ../mpc-plugin-builder-sdk
```
Record the SDK commit for reproducibility. On Linux run:
```sh
.sdk-tools/host_sim plugins/Fatstack-build/build/native/fatstack.so test --seconds 3 --wav /tmp/fatstack.wav
```
On macOS use fatstack.dylib instead. Fix all FAIL results before deployment. To build a desktop VST2 for reference measurements, run python3 tools/build.py plugins/Fatstack-build --target desktop from the SDK root.
## Install and test on MPC itself
Copy the entire generated folder plugins/Fatstack-build/build/Corey Nolet - VST - FATSTACK into VST2 Plugins at the root of a USB/SD drive. Enable Preferences > Enhancements (Beta) > Enable Enhancements and External Plugin Support. Open an insert effect slot and select External Plugins. Test all parameters, presets, Q-Links, save/reload, CPU and audio. To deploy from a computer using official developer mode, use python3 tools/mpc_remote.py <MPC-IP> doctor and then python3 tools/mpc_remote.py <MPC-IP> add plugins/Fatstack-build. See SDK docs/install-and-test.md for developer mode setup.
## Compiling directly on the MPC
The SDK does not document a supported on-device compilation workflow. The firmware is not a general-purpose development distribution; compiler, headers, Python and build dependencies cannot be assumed. Do not root, remount or modify firmware. Build on a computer (or ARM64 Linux development machine) and install the resulting binary on the MPC. The SDK's ARM64 target is aarch64-linux-gnu.2.31, cortex_a55. On-device native compilation is unverified and not supported by this project.
## Premium skin
See [final skin instructions](../plugins/Fatstack/SKIN.md). Before copying the project to the SDK, upload the full approved PNG to plugins/Fatstack/assets/final-approved.png and run the custom generator from the repository root:
```sh
python3 -m pip install Pillow
python3 plugins/Fatstack/make_custom_skin.py plugins/Fatstack/assets/final-approved.png ../mpc-plugin-builder-sdk
```
The generated skins/ directory overrides the generic UI. No build or hardware test has yet been confirmed.

## Desktop VST3 for automated comparison
From the FATSTACK repository root (not the MPC SDK root), run:
```sh
cmake -S . -B build-desktop -DCMAKE_BUILD_TYPE=Release
cmake --build build-desktop --config Release --target Fatstack_VST3
```
See [desktop prerequisites and output paths](../desktop/README.md) and [rendering and tuning](COMPARISON.md). The SDK desktop VST2 target above cannot be hosted by Pedalboard; use the JUCE VST3 target instead. Both adapters share FatstackDSP.h. Neither build has been verified yet.

## Automated native build with final skin
From the FATSTACK repository root, clone the official MPC SDK alongside the repository, upload the full approved mockup to `plugins/Fatstack/assets/final-approved.png`, then run:
```sh
python3 -m pip install Pillow
python3 tools/build_mpc.py --sdk ../mpc-plugin-builder-sdk
```
The wrapper stages a fresh project in the SDK at `plugins/Fatstack-build`, generates the custom skin, checks required assets, builds, validates and runs the host simulator. It stops on errors and never installs on hardware. Output is under `plugins/Fatstack-build/build` in the SDK. Move the previous staging directory aside before rerunning. Use `--artwork /path/to/full.png` to override the source, or `--basic-skin` to explicitly build without premium artwork. The wrapper is not yet runtime-tested.

## Control validation
On MPC verify touch drag, Q-Link and double-tap for Fatness, Color and Gain at minimum/midpoint/maximum; check Mix at 0/50/100, Auto Gain off/on, and Oversampling 1x/2x/4x. Feed silence and independent left/right tones at -60/-30/-12/0 dBFS; verify meter channel identity, peak decay and hold, and output response to gain. Check preset/state restoration and CPU. The SDK Meter widget is less tested; host refresh and actual visual behavior are unverified. Oversampling changes reset filter history and may produce a transient; change while stopped until tested. For reference matching use 4x, Mix 100%, Auto Gain off and Output 0 dB. The Python tuning model represents those defaults only. No hardware test has been performed for these changes.
