# FATSTACK premium skin

The custom layout generator is make_custom_skin.py. It uses the original approved 1648 x 928 mockup PNG, not the cropped background from the earlier skin. From the FATSTACK repository root:

```sh
python3 -m pip install Pillow
python3 plugins/Fatstack/make_custom_skin.py /path/to/original-mockup.png /path/to/mpc-plugin-builder-sdk
```

This creates plugins/Fatstack/skins/{TUI.json,Q-Links.json,background.png,knob.png}. Copy the updated project into the SDK checkout and follow ../../docs/BUILD.md. The SDK copies the custom skins directory instead of generating its generic UI. Rebuild, validate, and restart the MPC after replacing the installed plugin folder.

The original PNG must be supplied locally. The generator source is committed; generated assets are not yet confirmed in the repository. The generator and hardware layout have not been validated. The three knobs and Output bind existing parameters; live meters, Power, Auto Gain and Mix are not implemented. Exact visual fidelity is not yet verified.

The older make_skin.py and ui.premium.json are fallback layout sources, not the approved full custom layout.
