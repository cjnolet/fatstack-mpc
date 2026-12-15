# FreqHeads reference layout, 0.2.13

The latest user request replaces the earlier separate silver-control layout with `artwork-input/freqheads/user-reference.png` (1774×887). The panel is adapted to the MPC's 1280×628 tab. The original top 270 pixels are sliced into the generated clean plate before scaling, preserving the supplied header, mascot and FreqHeads branding. The clean plate retains static labels and pill housings; no moving pointers, fixed numeric values, LED bars or fader thumb remain baked into the runtime artwork.

`build_skin.py` generates native live controls over this plate:

| Control | Bounds (x y w h) | Binding |
| --- | --- | --- |
| Fatness group | 206 185 244 310 | Parameter 1 |
| Color group | 470 185 244 310 | Parameter 2 |
| Gain group | 729 185 244 310 | Parameter 3 |
| Input L/R | 90/129 244 24 226 | Parameters 7/8 |
| Output L/R | 1058/1093 244 24 226 | Parameters 9/10 |
| Output fader | 1130 218 148 230 | Parameter 0 |
| Oversampling value/menu | 326 535 184 59 | Parameter 4 |
| Auto Gain toggle | 783 542 85 44 | Parameter 5 |
| Mix value/drag | 1062 540 161 49 | Parameter 6 |

Knob frames are 244×244, with a transparent isolated dark brushed-metal face, supersampled native LED arc and moving white needle. Readouts use live supported Roboto Bold labels. The build-time preview uses local Arial Bold for value text as an approximation; static headings are from the reference. Every control has a native-sized target; all seven root user controls have hardware focus and bindings. Labels do not consume touches. Component containers are transparent, revealing the reference's own pill shells/background. The new design intentionally includes illuminated rings and pill housings, as pictured.

Oversampling uses a native MenuOverlay and explicit replacement strings, avoiding the empty VST ComboBox. A tap or hardware Enter opens all four choices. Auto Gain is an uncovered native Button with distinct off/on assets. Mix is a horizontally draggable numeric pill with live value/Q-Link/overlay support, matching the reference instead of adding a visible rail.

The separate OUTPUT heading and numbered fader captions are removed as requested. Unlabeled guide marks appear on both sides of the rail at global y=248, 275, 302, 329, 356, 383, 410 and 437: the same rows as the adjacent OUT meter, exactly 27px apart. The meter's −60 floor row is below the rail beside the readout, so it has no fader mark. The readout keeps its rounded reference pill at y451. Output gain remains linear from −24 to +12 dB; these visual guides are not a second gain scale. The user explicitly confirmed this on December 15. The native 38px thumb travels 192px and remains unclipped at both endpoints.

Meters show −60…+6 dBFS, with nine scale labels and 32 LED rows. The visual scale uses evenly spaced labelled intervals; the normalized host values remain linear in dB. Only the zero/positive cells turn red during per-channel clip hold. Different red heights distinguish 0, +1.5, +3 and +6 dB peaks. Lower cells retain green/yellow colors.

Q-Link row 13–16 remains Fatness/Color/Gain/Output; row 9–12 remains Oversampling/Auto Gain/Mix/unused. All 15 parameter IDs/order and factory Output-preservation semantics are retained. See `integration-v0213/freqheads-final` for tests. The new design is locally validated and not yet hardware confirmed; device operations remain paused for the OS update.
