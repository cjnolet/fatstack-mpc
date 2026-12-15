# Approved separate-control layout

The user approved `artwork-input/layout-approved-v1.png` on December 15, 2026: “Yes—use this layout and separation.” It guides the live controls; it is not a static replacement for them.

The runtime clean plate is `artwork-input/background-controls-cleared-v2.png`. It completes the curved sausage and continuous woven purple/black artwork where the old baked knobs used to be. `build_skin.py` copies it to `plugins/Fatstack/skins/artwork-background.png`, then creates independent silver knob faces, plain captions/readouts and an Output film strip. There are no exterior knob rings, circular backplates, shared panels, or backing behind the Output heading/readout. The existing Mix/footer controls remain in place.

Each main knob uses 236×236 native film-strip frames. The Output target is 182×284 pixels, separate from the Gain target and OUT meters. Its seven tick rows are exactly 42 pixels apart; the thumb uses piecewise interpolation so +10, +6, 0, −6, −12, −18 and −24 dB each align with the corresponding mark. Output's audio parameter remains linear in dB from −24 to +10 dB. Header/readout bounds span the OUT meter panel's overall top/bottom (133–484).

Factory program selection preserves parameter 0 (Output) without even a temporary write. The local loader follows the SDK's program loader for parameters 1 onward and publishes all seven controls afterward. Project/chunk loads use the SDK unchanged and restore their saved Output. The factory vectors' former level cuts are removed. UID, eleven parameter IDs/order, factory order, Mix, Off Auto Gain default, meter notifications and 32-frame latency remain stable.

The 0.2.7 UI checkpoint passed native compilation, all seven distinct-audio/preset states, 70 Output-preserving factory/reselection changes, saved-state restoration, invalid-load checks and transparent-asset/equal-tick layout checks. It is a source checkpoint pending integration with the canonical-core 0.2.6 changes, not a deployed release. The combined package must rerun all core, feature, host, sanitizer and ARM build checks. Installed 0.2.5 was user-confirmed working; the new layout still needs hardware confirmation.
