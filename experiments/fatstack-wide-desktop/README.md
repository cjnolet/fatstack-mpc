# Fatstack Wide Experimental — desktop coexistence prototype

This standalone VST3 prototype matches the reference's measured ±36dB Gain range. It uses a separate plugin identity, so existing Fatstack projects remain attached to the original ±24dB plugin. It does not migrate existing automation or replace the MPC plugin. Four owned parameter IDs/order are preserved within the new identity; the VST3 host also exposes JUCE Bypass and Program.

The source mirrors the compiled and tested round4/20 project. Original main, core generation, presets and default build are unchanged. This is a local development prototype; it is not an installed plugin or a released update. Human listening results are not yet collected, so inaudibility is unverified.

Build standalone from this folder using CMake3.22+, JUCE8.0.12 and the MPC SDK source checkout:

```sh
cmake -S desktop -B build -DJUCE_DIR=/path/to/JUCE -DMPC_SDK_DIR=/path/to/mpc-plugin-builder-sdk -DCMAKE_BUILD_TYPE=Release
cmake --build build --target FATSTACK_VST3 WideStateCheck --parallel 3
./build/WideStateCheck_artefacts/Release/WideStateCheck
```

The tested macOS CLT environment additionally set `CPLUS_INCLUDE_PATH=/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1`. The build never copies the plugin into a system plugin directory. JUCE may apply a local ad-hoc signature automatically; no release certificate or notarization is used.

New bundle ID: `com.coreynolet.fatstack.wide.experimental`; plugin code `CnFw`; product `Fatstack Wide Experimental`. Tagged `FATSTACK_WIDE_EXPERIMENTAL` schemaVersion1 state is required. Compiled processor state roundtrip and rejection of legacy/untagged/wrong-version states passed; an external DAW project save/restore was not tested.

Validation used187 known native records and8 genuinely fresh recordings rendered through the actual new VST3 and licensed reference. Expanded endpoints show substantial improvement because the original plugin cannot reach±36dB. Fresh actual-wrapper heuristic proxy loss drops7.91155→0.03419 with no screen guard failures. Only3/8 fresh complete recordings meet1e-6FS peak error; hot automation and existing Color differences remain. Numerical proxy results do not prove inaudibility. Full raw scores, every failure, frozen sources, build commands and blind listening material are in the accompanying perceptual-round4 study.
