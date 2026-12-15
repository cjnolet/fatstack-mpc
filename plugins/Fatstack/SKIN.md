# Final FATSTACK premium skin

Use the last approved full mockup (dark brushed-metal knobs, yellow segmented rings, no Power button or leading divider). Upload it to **assets/final-approved.png** relative to this project. Do not use reference-content.png or an earlier mockup as generator input.

From the repository root, with the official MPC SDK cloned alongside:
```sh
python3 -m pip install Pillow
python3 plugins/Fatstack/make_custom_skin.py plugins/Fatstack/assets/final-approved.png ../mpc-plugin-builder-sdk
```

The generator writes skins/TUI.json, Q-Links.json, background.png, knob0.png through knob2.png, meter.png, meter_off.png, meter_on.png, auto_on.png, auto_off.png and mix.png. The SDK copies skins/ instead of using ui.json. Commit generated assets if desired; keep the approved source image for reproducibility.

For normal builds use the automated wrapper below instead of manually copying the project. See [BUILD.md](../../docs/BUILD.md). Validate the generated skin and binary before installing. Restart the MPC after replacing the installed plugin folder.

Parameter indices: Output 0, Fatness 1, Color 2, Gain 3, Mix 4, Auto Gain 5, input L/R 6/7, output L/R 8/9. Oversampling is parameter 10, selectable 1x/2x/4x (default 4x). The native host owns bypass and navigation. Output trim is on a separate tab. Meter refresh and touch behavior require hardware verification; generated knob art is reconstructed, not pixel-identical. The desktop VST3 uses a generic editor with Mix and Auto Gain. The final artwork upload, generator execution, compilation and visual/hardware verification are pending. Older skin generators are fallback only.

## Automated native build with final skin
From the FATSTACK repository root, clone the official MPC SDK alongside the repository, upload the full approved mockup to `plugins/Fatstack/assets/final-approved.png`, then run:
```sh
python3 -m pip install Pillow
python3 tools/build_mpc.py --sdk ../mpc-plugin-builder-sdk
```
The wrapper stages a fresh project in the SDK at `plugins/Fatstack-build`, generates the custom skin, checks required assets, builds, validates and runs the host simulator. It stops on errors and never installs on hardware. Output is under `plugins/Fatstack-build/build` in the SDK. Move the previous staging directory aside before rerunning. Use `--artwork /path/to/full.png` to override the source, or `--basic-skin` to explicitly build without premium artwork. The wrapper is not yet runtime-tested.

## Control validation
On MPC verify touch drag, Q-Link and double-tap for Fatness, Color and Gain at minimum/midpoint/maximum; check Mix at 0/50/100, Auto Gain off/on, and Oversampling 1x/2x/4x. Feed silence and independent left/right tones at -60/-30/-12/0 dBFS; verify meter channel identity, peak decay and hold, and output response to gain. Check preset/state restoration and CPU. The SDK Meter widget is less tested; host refresh and actual visual behavior are unverified. Oversampling changes reset filter history and may produce a transient; change while stopped until tested. For reference matching use 4x, Mix 100%, Auto Gain off and Output 0 dB. The Python tuning model represents those defaults only. No hardware test has been performed for these changes.
