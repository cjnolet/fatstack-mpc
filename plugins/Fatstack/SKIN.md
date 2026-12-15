# Final FATSTACK premium skin

Use the last approved full mockup (dark brushed-metal knobs, yellow segmented rings, no Power button or leading divider). Upload it to **assets/final-approved.png** relative to this project. Do not use reference-content.png or an earlier mockup as generator input.

From the repository root, with the official MPC SDK cloned alongside:
```sh
python3 -m pip install Pillow
python3 plugins/Fatstack/make_custom_skin.py plugins/Fatstack/assets/final-approved.png ../mpc-plugin-builder-sdk
```

The generator writes skins/TUI.json, Q-Links.json, background.png, knob0.png through knob2.png, meter.png, auto_on.png, auto_off.png and mix.png. The SDK copies skins/ instead of using ui.json. Commit generated assets if desired; keep the approved source image for reproducibility.

Copy the project to the SDK checkout and rebuild following [BUILD.md](../../docs/BUILD.md). Validate the generated skin and binary before installing. Restart the MPC after replacing the installed plugin folder.

Parameter indices: Output 0, Fatness 1, Color 2, Gain 3, Mix 4, Auto Gain 5, input L/R 6/7, output L/R 8/9. Oversampling is fixed 4x, not selectable. The native host owns bypass and navigation. Output trim is on a separate tab. Meter refresh and touch behavior require hardware verification; generated knob art is reconstructed, not pixel-identical. The desktop VST3 uses a generic editor with Mix and Auto Gain. The final artwork upload, generator execution, compilation and visual/hardware verification are pending. Older skin generators are fallback only.
