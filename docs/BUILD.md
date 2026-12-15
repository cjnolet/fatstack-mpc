# Building Fatstack
Target: MPC XL and Live III, MPC OS 3.10.1, AArch64.
## Desktop cross-build (supported)
Install Git, Python 3 and a C++ toolchain. The SDK uses Zig by default and can bootstrap it. See https://github.com/inmusic-software/mpc-plugin-builder-sdk/blob/main/docs/building.md .
```sh
git clone https://github.com/cjnolet/fatstack-mpc.git
git clone https://github.com/inmusic-software/mpc-plugin-builder-sdk.git
cd mpc-plugin-builder-sdk
git rev-parse HEAD
cp -R ../fatstack-mpc/mpc-skin/plugins/Fatstack plugins/
python3 tools/build.py plugins/Fatstack
python3 tools/validate.py plugins/Fatstack
```
Record the SDK commit for reproducibility. On Linux run:
```sh
.sdk-tools/host_sim plugins/Fatstack/build/native/fatstack.so test --seconds 3 --wav /tmp/fatstack.wav
```
On macOS use fatstack.dylib instead. Fix all FAIL results before deployment. To build a desktop VST2 for reference measurements, run python3 tools/build.py plugins/Fatstack --target desktop.
## Install and test on MPC itself
Copy the entire generated folder plugins/Fatstack/build/FreqHeads - VST - Fatstack into VST2 Plugins at the root of a USB/SD drive. Enable Preferences > Enhancements (Beta) > Enable Enhancements and External Plugin Support. Open an insert effect slot and select External Plugins. Test all parameters, presets, Q-Links, save/reload, CPU and audio. To deploy from a computer using official developer mode, use python3 tools/mpc_remote.py <MPC-IP> doctor and then python3 tools/mpc_remote.py <MPC-IP> add plugins/Fatstack. See SDK docs/install-and-test.md for developer mode setup.
## Compiling directly on the MPC
The SDK does not document a supported on-device compilation workflow. The firmware is not a general-purpose development distribution; compiler, headers, Python and build dependencies cannot be assumed. Do not root, remount or modify firmware. Build on a computer (or ARM64 Linux development machine) and install the resulting binary on the MPC. The SDK's ARM64 target is aarch64-linux-gnu.2.31, cortex_a55. On-device native compilation is unverified and not supported by this project.
## Release skin

The released 0.2.19 project is `mpc-skin/plugins/Fatstack`, with 17 parameters and the FreqHeads artwork. The root `plugins/Fatstack` project is the four-control DSP reference and is not the MPC skin release. See [the MPC README](../mpc-skin/README.md) and [OpenMPC release checks](openmpc/README.md). Both ARM architectures are built locally; hardware feedback for 0.2.18 was collected on an MPC XL. The exact 0.2.19 metadata rename and Gen1 hardware remain untested on-device.
