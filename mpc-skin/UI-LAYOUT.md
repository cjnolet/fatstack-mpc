# Local 0.2.21 layout

The approved main order is Gain left (x206, parameter3), Fatness middle (x470, parameter1), Color right (x729, parameter2). Screen Q-Links13–16 map to3/1/2/0: Gain/Fatness/Color/Output. Parameter IDs/order and MPC Sample Knob FX mappings remain unchanged. Gain now spans −36…+36dB; the preview's −5dB value uses31/72.

The nine-file donor is committed as07839e23e3720a9cfef8b4f24d22d90377c93a11. Its layout is applied minimally to current UI20, preserving the newer wrapper and raw209 core. Caption tiles move exactly; pixels outside those three regions and the other28 runtime PNGs match UI20. The four previews use illustrative values, including Auto GainOn; the actual default staysOff.

Native/ARM builds and local skin/integration tests pass. UI21 was subsequently installed with a user-approved restart; all37 device file hashes verify, while hardware UI/audio feedback remains pending. See [deployment record](integration-v0221/deployment.json). No binary release was published. See [current integration](INTEGRATION.md) and [layout audit](../measurements/refinement-v9-2026-12-15/gain-ui21/LAYOUT-AUDIT.json). All sections below retain historical layout/version provenance; their positions and Q-Links describe their original release.

# Local 0.2.20 integration

The 0.2.19 TUI, all29 PNG assets,17 IDs and popup worker are copied unchanged, except the wrapper/package version is0.2.20. The generated audio core is refreshed from accepted raw0.2.8. Local integration checks pass; separate hardware testing remains pending. The sections below are historical interface provenance; their older core/version/validation statements describe those releases.

# Fatstack 0.2.19 release

The display name and MPC tab caption use Fatstack. Artwork assets remain identical to the hardware-confirmed 0.2.18 design; the uppercase wordmark is part of that artwork. All 17 parameter IDs and the CnFs UID are preserved.

# Combined 0.2.18 build

The 0.2.17 popup repair below is included with the user-approved FreqHeads manufacturer metadata. UID and all 17 parameter indices remain unchanged. Source and builds are isolated from the concurrent branding task.

# Popup dismissal repair in 0.2.17

The 0.2.16 geometry and artwork below are retained. A 20 ms worker poll publishes queued popup flags and requests one display update per close batch, without requiring `effIdle` or audio rendering. MIX closes about 400 ms after edits settle, measured with `steady_clock` on the worker. Preset/chunk operations pause/join the worker before loading, publish complete controls, clear redundant close notices and restart it; `effClose` joins before SDK destruction. Meter recovery stays on its original host-idle path.

Four transparent 184×44 selected-row Buttons are placed above the four Oversampling choices. Each binds to Parameter 15, buttonId 0/group size 2; `IndexedEnabling/<index>/4/Parameter 4` enables only the current row's close target. Its underlying radio button remains visible. Other rows receive real Oversampling selections normally. This handles a firmware behavior the old setter-driven tests missed: tapping an already-selected radio row sends no value-change event. Neither popup has an X.

The new test host supplies no idle callbacks and can ignore Automate for visibility until UpdateDisplay arrives. The old 0.2.16 binary fails this control; elapsed-time MIX and threaded lifecycle tests cover the repair. All existing PNGs and 17 parameter IDs/order are retained. The sole added PNG is entirely transparent.

# Mix popup and automatic dismissal in 0.2.16

MIX's unchanged value pill now opens a 420×200 popup at (810,322), with a live percentage and a 372×44 horizontal filmstrip slider from dry 0% to wet 100%. It binds to the existing Mix parameter 6. A single non-automatable UI flag is appended at index 16; all 16 existing IDs/indices are preserved. Main artwork and the 15 original non-TUI assets remain byte-identical to approved 0.2.13. The two popup flags exclude each other. Both popups have no close-X control, as requested. Oversampling closes on selection/reselection; The original 0.2.16 implementation closed Mix after its value settled for eight UI idle ticks (superseded by 0.2.17), staying open during continuous edits. Tapping outside cancels; no new gain, mixing or DSP math is introduced. Reset/state/preset loads close both popups. Tests cover continuous drag, unchanged selections, dismissal timing, legacy chunks, mutual exclusion and exact audio equality.

# Menu correction in 0.2.15

The approved main FreqHeads skin below is preserved. Oversampling now opens a drawn popup at (320,262), size 204×260, above its field. Four 184×44 captioned radio Buttons use the real parameter 4; a transparent field button opens non-automatable appended UI flag 15. The conditional full-tab modal is last in z-order and uses `IndexedEnabling/1/2/Parameter 15`. A dim full-tab Button underneath the panel sets that flag to 0. Choice captions are baked into Buttons, avoiding both blank native menus and labels swallowing taps. The selected row highlights yellow. The original 15 parameter indices remain stable; only the popup-state flag is appended.

The plugin clears popup state on choice/reselection, preset or chunk load, and reset, publishing dismissal from UI idle. Closed popup hides all its full-tab touch targets. Tests cover default visibility, exact bindings, all four distinct captions, uncovered row targets, cancellation, host-state lifecycle and unchanged audio. `oversampling-popup-preview.png` shows the drawn popup; the normal preview and approved artwork assets are unchanged.

# Approved FreqHeads layout (0.2.13 baseline)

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
