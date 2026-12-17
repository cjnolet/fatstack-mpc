# Fatstack macOS VST3

This VST3 wraps `plugins/Fatstack/src/Fatstack.cpp` directly. The MPC DSP, parameter IDs/order, and seven factory presets are shared. The desktop editor provides standard controls; the MPC touch skin remains specific to MPC hardware.

Dependencies: JUCE 8.0.12 (commit `29396c22c93392d6738e021b83196283d6e4d850`), MPC Plugin SDK (commit `c2a720c87dd68cec2d95fe0382099f9b279c3707`), CMake >= 3.22, Ninja, and Apple's command-line tools. JUCE is available under AGPLv3 or a commercial JUCE licence; see JUCE's `LICENSE.md`. The shared DSP also adapts BSD-3-Clause fastapprox math, with the complete notice packaged under VST3 `Contents/Resources/Content/THIRD_PARTY_NOTICES.txt` and MPC `Content/THIRD_PARTY_NOTICES.txt`. The desktop wrapper does not change the MPC build or its dependencies.

From the repository root, with CMake and Ninja on PATH:

```sh
cmake -S desktop -B build-mac -G Ninja \
  -DJUCE_DIR=/absolute/path/to/JUCE \
  -DMPC_SDK_DIR=/absolute/path/to/mpc-plugin-builder-sdk \
  -DCMAKE_BUILD_TYPE=Release \
  '-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64' \
  -DCMAKE_OSX_DEPLOYMENT_TARGET=11.0
cmake --build build-mac --target FATSTACK_VST3 -j 6
codesign --force --deep --sign - build-mac/FATSTACK_artefacts/Release/VST3/Fatstack.vst3
codesign --verify --deep --strict build-mac/FATSTACK_artefacts/Release/VST3/Fatstack.vst3
cmake --build build-mac --target FatstackValidate -j 6
build-mac/FatstackValidate_artefacts/Release/FatstackValidate \
  "$PWD/build-mac/FATSTACK_artefacts/Release/VST3/Fatstack.vst3"
```

On this Mac, the command-line tools do not locate the SDK's C++ standard headers automatically. Set this before configuring/building if you see `'algorithm' file not found`:

```sh
export CPLUS_INCLUDE_PATH=/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1
```

The final signing step follows JUCE's metadata generation so that `moduleinfo.json` is included in the signature. This is a local ad-hoc signature.

The earlier 0.2.7 update gives the JUCE linear ranges an explicit fused normalized-to-plain conversion and preserves the existing inverse/SDK round trip and factory values. The core also names its fused operations explicitly. This preserves ARM output and removes the measured Intel contraction differences without requiring an FMA-only CPU target or changing state format. A remaining known legacy sample differs by 3.725e-9 FS because of platform double math; the new 93-condition suite matches bitwise. See the [validation report](../measurements/refinement-v7-2026-12-15/README.md) and [static-control contract](../docs/STATIC-CONTROLS.md).

Raw0.2.8 improves scalar audio rounding and preserves the exact Color identity subspace. Its [fresh actual-plugin validation](../measurements/refinement-v8-2026-12-15/UNITY-PROMOTION.md) passes all nine declared gates, with three bit-exact quiet reference controls and 35,693,880 matching native/Apple Silicon/Intel sample values. Broader Color/automation differences remain. The [current matching policy](../docs/REFERENCE-MATCHING-POLICY.md) supersedes the historical static-control requirement linked above. Product name/vendor are Fatstack/FreqHeads; VST3 class IDs and the FATSTACK XML state tag remain compatible.

Raw 0.2.9 corrects Gain from −24…+24 to −36…+36 dB. FloatGainMapping supplies a stateless inverse of the explicit float FMA mapping so JUCE's plain/normalized conversion preserves representable Gain targets. Exhaustive parameter-only testing covers all 1,065,353,217 normalized float words in [0,1]. All 41 tested new saved Gain values recall exactly through five actual VST3 reloads; old208→new values differ by at most 1.90735e−6 dB. Existing normalized automation rescales with the expanded range, even when saved plain state migrates successfully.

The [fresh Gain confirmation](../measurements/refinement-v9-2026-12-15/gain-inverse-confirmation/REPORT.md) passes all nine frozen encoding gates, with 42/42 exact held windows and 41/42 complete recordings within 1e−6 FS. The 44.1 kHz/+36 dB startup failure and broad Color/dynamics errors remain. Apple Silicon, Intel and native predictions match bit for bit over 56,624,372 sample values per role in that cohort. Reused actual automation checks retain the four hot-reference failures and confirm no regression; they are not new independent validation.

The signed universal local 0.2.9 bundle was copied byte for byte from the validated H2 artifact and verified again with strict codesign. No installation was performed. To install after deciding to use this local candidate, copy `Fatstack.vst3` into `~/Library/Audio/Plug-Ins/VST3/`, then rescan plugins in your DAW. The build does not install automatically.

## Offline comparison host

`cmake --build build-mac --target FatstackRender -j 6` builds the offline VST3 host. It supports `--plugin /absolute/Plugin.vst3 --list`, or `--input /absolute/input --output /absolute/output --plan /absolute/plan.json` for fresh-instance rendering. Plan parameter values are normalized (0..1), keyed by stable ID or displayed name. Optional `--sample-rate` (8000..192000, default 44100) and `--block-size` (1..8192, default 128) control processing; every input must match the selected rate. Output is float32 stereo with exact input boundaries and no normalization or latency compensation. Reports preserve control values, plugin identity, rate, block size, and reported latency. A case may also contain ordered `events` with zero-based integer `frame` and normalized `parameters` objects. The host applies events immediately before that sample by splitting processing blocks at event boundaries. This is a host-block scheduling test, rather than a VST3 intra-block parameter-queue test. Warmup cycles retain initial controls and do not replay events.

See `measurements/equivalence-2026-12-14/README.md` for the broader comparison suite and its results.
