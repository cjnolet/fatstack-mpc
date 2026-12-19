# Fatstack 1.1

Make your leads bigger, your bass hit harder, and your drums demand attention. Fatstack adds body, punch, and attitude to put your sound front and center.

Fatstack adds weight, warmth, and punch to drums, bass, synths, and full mixes through saturation and peak compression. Shape the tone with Fatness and Color, blend the effect with Mix, and manage levels with Auto Gain, a dedicated output fader, and stereo peak meters. Oversampling helps keep higher frequencies clean as you push the effect harder.

- Output: −24…+12 dB, default 0; unnumbered marks align with the adjacent OUT meter; no extra fader heading. Factory presets preserve Output; saved states restore their saved dB value.
- Oversampling: tap the value for a labeled popup containing 1×/2×/4×/8×; default 1×. The selected row is highlighted; picking any row, including that same row, closes the list. Tap outside to cancel.
- Auto Gain: Off by default; matches bypass RMS rather than the louder processed level.
- Mix: tap its value for a large horizontal slider with a live percentage; default 100% wet. It stays open during edits and closes about 400 ms after the last change, independently of host idle callbacks.
- Meters: −60…+6 dBFS, 30 Hz. Only zero/positive cells turn red when clipping; 750 ms peak hold. Idle/wake recovery is retained.
- Original identity, all 15 existing parameter IDs/order, factory programs and 32-frame latency remain stable. The Oversampling popup flag remains at 15; one non-automatable UI-only Mix popup flag is appended at index 16. Neither popup has a close-X control.

The published 1.0.0 release packages the validated main DSP with the corrected Gain mapping and 1× defaults. Native and both ARM builds, sanitizer, state, meter and popup checks cover the release. The user verified that exact 1.0.0 build on MPC XL (Gen2), OS 3.11.0.12, on December 18, 2026: UI, 1× defaults, audio/controls, presets, popups, Q-Links and save/reload passed. Gen1 is unverified. Internal parity does not establish identity with a commercial plugin.

Requires MPC OS 3.10.1+, Enable Enhancements and External Plugin Support. Copy the complete plugin folder to VST2 Plugins on a drive, save the project, then restart the MPC app. Effect also runs as MPC Sample Knob FX on firmware 1.4.0+, with Dev Enhancements (Beta) and Custom Plug-In Support, installed through microSD SD Card Access. The Sample uses Fatness/Color/Gain; SHIFT Output/AutoGain/Mix and does not display this skin.

MIT licensed. Full original, SDK/tooling MIT and BSD fastapprox notices ship in Content. Source: https://github.com/cjnolet/fatstack-mpc

All seven factory presets select 1×. Saved projects retain their saved oversampling mode. Native animation filmstrips use 65 frames to stay below the OpenMPC texture-size limit.

Version 1.1 improves Color, Gain, sleep/wake and host lifecycle behavior. The 285 native and 81 Mac VST3 recording panels are sample-exact; a 384 kHz reference-NaN case remains a mismatch. Panels overlap and universal identity is not claimed. See the version-specific release notes and tested.json records in the source repository.
