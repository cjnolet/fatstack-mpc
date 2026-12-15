# FATSTACK 0.2.14

Stereo harmonic fattener with the supplied FreqHeads skin: live Fatness, Color and Gain knobs/rings, stereo meters, Output fader, Oversampling menu, Auto Gain and Mix.

- Output: −24…+12 dB, default 0; unnumbered marks align with the adjacent OUT meter; no extra fader heading. Factory presets preserve Output; saved states restore their saved dB value.
- Oversampling: tap the value for 1×/2×/4×/8×; default 4×.
- Auto Gain: Off by default; matches bypass RMS rather than the louder processed level.
- Mix: drag the numeric pill horizontally or use Q-Link/adjustment overlay; default 100% wet.
- Meters: −60…+6 dBFS, 30 Hz. Only zero/positive cells turn red when clipping; 750 ms peak hold. Idle/wake recovery is retained.
- Original identity, 15 parameter IDs/order, factory programs and 32-frame latency remain stable.

Canonical raw core: 0.2.7. Native and both ARM builds, sanitizer/core/feature/preset/state/meter/skin checks pass. This FreqHeads skin, the idle repair and MPC CPU still need hardware validation. The preview is generated offline. Exact internal FATSTACK core parity is not proof of an exact match with a commercial plugin.

Requires MPC OS 3.10.1+, Enable Enhancements and External Plugin Support. Copy the complete plugin folder to VST2 Plugins on a drive, save the project, then restart the MPC app. Effect also runs as MPC Sample Knob FX on firmware 1.4.0+, with Dev Enhancements (Beta) and Custom Plug-In Support, installed through microSD SD Card Access. The Sample uses Fatness/Color/Gain; SHIFT Output/AutoGain/Mix and does not display this skin.

MIT licensed. Full original, SDK/tooling MIT and BSD fastapprox notices ship in Content. Source: https://github.com/cjnolet/fatstack-mpc
