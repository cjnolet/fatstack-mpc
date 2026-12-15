# Desktop VST3
Install CMake 3.22+, Git and a C++17 compiler (Xcode command line tools on macOS, Visual Studio C++ on Windows). Linux also requires JUCE development dependencies (ALSA, X11, freetype, fontconfig, GL). See JUCE documentation. From repo root:
```sh
cmake -S . -B build-desktop -DCMAKE_BUILD_TYPE=Release
cmake --build build-desktop --config Release --target Fatstack_VST3
```
Find FATSTACK.vst3 under build-desktop/Fatstack_artefacts/Release/VST3. On macOS use matching Python/plugin architecture. For a universal macOS build configure with -DCMAKE_OSX_ARCHITECTURES="arm64;x86_64".
```sh
python3 -m pip install -r tools/requirements.txt
python3 tools/compare.py generate measurements/input
python3 tools/compare.py plugins "/path/to/Sausage Fattener.vst3" "build-desktop/Fatstack_artefacts/Release/VST3/FATSTACK.vst3" --list
```
After verifying parameter names and units, repeat with --confirm-gain-db instead of --list. The desktop target uses a generic editor and the same DSP header as MPC; it does not use the MPC skin or factory presets. JUCE 8.0.6 is fetched at configure time; review its AGPL/commercial licensing requirements before distributing binaries or source. No license choice is made here. Build and runtime testing are pending.

For the complete parameter discovery, smoke test, full sweep, reference-only rendering, WAV comparison and numerical tuning workflow, see [Comparison and tuning](../docs/COMPARISON.md). For native ARM64 installation and on-device limitations see [MPC build guide](../docs/BUILD.md). Run commands from the repository root. Do not distribute the JUCE build until licensing is resolved.

## Native MPC build
The desktop VST3 does not use MPC skin assets. For the native plugin, see [MPC build guide](../docs/BUILD.md) and run `python3 tools/build_mpc.py --sdk ../mpc-plugin-builder-sdk` from the repository root after supplying the final artwork and installing Pillow.
