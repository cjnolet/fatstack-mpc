# FATSTACK premium skin

The custom layout generator is make_custom_skin.py. It uses the original approved 1648 x 928 mockup PNG, not the cropped background from the earlier skin. From the FATSTACK repository root:

```sh
python3 -m pip install Pillow
python3 plugins/Fatstack/make_custom_skin.py /path/to/original-mockup.png /path/to/mpc-plugin-builder-sdk
```

This creates plugins/Fatstack/skins/{TUI.json,Q-Links.json,background.png,knob.png}. Copy the updated project into the SDK checkout and follow ../../docs/BUILD.md. The SDK copies the custom skins directory instead of generating its generic UI. Rebuild, validate, and restart the MPC after replacing the installed plugin folder.

The original PNG must be supplied locally. The generator source is committed; generated assets are not yet confirmed in the repository. The generator and hardware layout have not been validated. The three knobs and Output bind existing parameters; live meters, Power, Auto Gain and Mix are not implemented. Exact visual fidelity is not yet verified.

The older make_skin.py and ui.premium.json are fallback layout sources, not the approved full custom layout.

## Revised approved design (MPC OS 3.10.1)
The latest approved reference supersedes the first mockup. Save it as assets/mpc3101-approved.png. The reference is 1534 x 960; the native MPC content region is 1280 x 628, with host header at y=0..109 and footer starting at y=738. Never bake host chrome into the plugin. Preserve the graffiti logo, mascot, textured purple/black artwork, three silver brushed-metal knobs with segmented amber arcs, yellow readouts, side stereo meters and bottom utility strip. The revised generator must use the new reference geometry, not the original 1648 x 928 crop coordinates. Meter and utility controls must have real DSP bindings before being displayed as functional. The existing generator does not yet implement this revision; do not claim visual parity until a device screenshot has been compared with the approved reference.

## Final approved reference
The final approved reference is the 1568 x 981 mockup with black brushed-metal knobs, amber segmented rings and no Power button or leading divider in the bottom strip. Save the exact image as assets/final-approved.png. It supersedes all earlier mockups. Host chrome is not part of the skin. Preserve the original central artwork and control geometry; replace static knob positions, readouts and meters with live widgets. Bottom strip contains only Oversampling, Auto Gain and Mix. The existing generator is not yet compatible with this reference; do not use its old crop geometry. Final implementation and device validation remain pending.
