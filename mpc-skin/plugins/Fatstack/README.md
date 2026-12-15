# Fatstack 0.2.19

Make your leads bigger, your bass hit harder, and your drums demand attention. Fatstack adds body, punch, and attitude to put your sound front and center.

Fatstack adds weight, warmth, and punch to drums, bass, synths, and full mixes through saturation and peak compression. Shape the tone with Fatness and Color, blend the effect with Mix, and manage levels with Auto Gain, a dedicated output fader, and stereo peak meters. Oversampling helps keep higher frequencies clean as you push the effect harder.

- Output: −24…+12 dB, default 0; unnumbered marks align with the adjacent OUT meter; no extra fader heading. Factory presets preserve Output; saved states restore their saved dB value.
- Oversampling: tap the value for a labeled popup containing 1×/2×/4×/8×; default 4×. The selected row is highlighted; picking any row, including that same row, closes the list. Tap outside to cancel.
- Auto Gain: Off by default; matches bypass RMS rather than the louder processed level.
- Mix: tap its value for a large horizontal slider with a live percentage; default 100% wet. It stays open during edits and closes about 400 ms after the last change, independently of host idle callbacks.
- Meters: −60…+6 dBFS, 30 Hz. Only zero/positive cells turn red when clipping; 750 ms peak hold. Idle/wake recovery is retained.
- Original identity, all 15 existing parameter IDs/order, factory programs and 32-frame latency remain stable. The Oversampling popup flag remains at 15; one non-automatable UI-only Mix popup flag is appended at index 16. Neither popup has a close-X control.

Canonical raw core: 0.2.6. Version 0.2.18 popup behavior was confirmed on an MPC XL running OS 3.11.0.12 on December 15, 2026. This 0.2.19 build changes the display name to Fatstack and the tab caption to match; exact-version hardware testing is pending. Native/both ARM builds and simulator, sanitizer, saved-state, meter and popup checks cover the release. CPU and Gen1 hardware remain unmeasured. Internal core parity is not proof of identity with a commercial plugin.

Requires MPC OS 3.10.1+, Enable Enhancements and External Plugin Support. Copy the complete plugin folder to VST2 Plugins on a drive, save the project, then restart the MPC app. Effect also runs as MPC Sample Knob FX on firmware 1.4.0+, with Dev Enhancements (Beta) and Custom Plug-In Support, installed through microSD SD Card Access. The Sample uses Fatness/Color/Gain; SHIFT Output/AutoGain/Mix and does not display this skin.

MIT licensed. Full original, SDK/tooling MIT and BSD fastapprox notices ship in Content. Source: https://github.com/cjnolet/fatstack-mpc
