# FATSTACK 0.2.12 — measured core with meter recovery and clipping indicators

The user-approved layout keeps the completed sausage and woven purple/black artwork visible between three smaller, isolated silver knobs and a larger separate Output fader. There are no knob backplates, connecting panels or backing behind OUTPUT and the numeric readouts. Mix stays in its existing position. See skin-preview.png, UI-LAYOUT.md and ARTWORK-PROMPTS.md for the native-layer preview, geometry and artwork provenance.

Output spans −24 to +10 dB after Auto Gain/Mix, defaults to 0 dB, and has seven labelled marks exactly 42 pixels apart. The thumb aligns with each labelled value, including unity. Factory preset selection now preserves the user's current Output trim, including reselecting Init. Loading a saved project/chunk still restores its saved Output. This replaces the former fixed factory-preset level cuts.

Factory programs remain Init, House Bass, Drum Bus, Supersaw, Festival Drop, Warm Vocals and Master Glue. Program/state loading publishes all seven user controls before requesting display refresh. Auto Gain defaults Off for new instances and factory programs; saved states retain their saved setting. Oversampling offers direct 1×/2×/4×/8× buttons, default 4×. Mix defaults to 100% wet. Four peak meters and their four clipping flags publish to the host at 30 Hz. The original eleven parameter IDs/order, UID CnFs, factory order, Q-Link mapping and 32-frame latency are stable. Four non-automatable clip flags are appended at indices 11–14.

This local update uses canonical root DSP 0.2.6 (source SHA-256 c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167), including both independently identified high-pass stages and their own wake timing, with the 0.2.11 meter recovery, clipping monitors, controls and all 24 approved skin assets retained. sync_core.py --check verifies the generated self-contained core, math helper and notices. CORE-SHARING.md documents the only core adaptations: class rename, entry-point suppression and the internal-rate limit needed for 8×. Oversampling, Auto Gain and Mix intentionally affect the response; these tests do not establish an exact match with another commercial plugin.

The host idle timer now remains registered through silent or suspended processing. On new audio after a long idle, the plugin requests one display refresh on the host UI/idle thread and republishes the meter values. It does not rebuild the page on normal meter ticks, start a worker thread, or call display refresh from the audio callback. This is a candidate fix for the reported MPC meter freeze; actual long-idle recovery still needs hardware confirmation.

Input and Output meters turn red independently per channel when actual float samples reach or exceed 0 dBFS (absolute value 1). A 750 ms hold makes short overloads visible. Output detection follows Mix, Auto Gain and the Output trim; internal saturation alone is not treated as digital clipping. Red lit bars track the same meter height; the normal orange/yellow meter and all other artwork remain intact. If processing stops entirely, the idle callback clears a lingering clip indication after about one second. See METER-RECOVERY.md for the host-model assumptions and regression coverage.

## Build and validation

Use the MPC Plugin SDK Python environment from this directory:

    python -B sync_core.py --check
    python -B build_skin.py --sdk /absolute/path/to/mpc-plugin-builder-sdk
    python -B /absolute/path/to/mpc-plugin-builder-sdk/tools/build.py plugins/Fatstack
    python -B tests/run_core_checks.py --sdk /absolute/path/to/mpc-plugin-builder-sdk \
      --output /fresh/evidence/directory --tests core_sync core_parity features meter_clipping autogain skin
    python -B /absolute/path/to/mpc-plugin-builder-sdk/tools/package.py plugins/Fatstack --out dist

BUILD-REPORT.md, BUILD-SNAPSHOT.json and integration-v0212/ record this build's validation. The preset-host suite tests 70 Output-preserving factory/reselection operations at five levels and saved-state restoration, plus distinct program audio and cached-screen refresh. Asset checks cover every knob frame's transparency, native bounds/touch targets and equal-spaced Output marks. Core parity and feature tests exercise the reconciled processor separately from the UI. Exact meter-recovery audio comparisons use the old non-recovery wrapper rebuilt with this same core; the historical 0.2.10 binary remains a negative recovery control.

## Installation and hardware status

Package: dist/fatstack-0.2.12-mpc.zip, containing both ARM architectures, the complete skin and notices. Prior archives remain frozen. Requires MPC OS 3.10.1+, Enable Enhancements and External Plugin Support. Copy the complete plugin folder to VST2 Plugins on the chosen drive, save the project, then restart the MPC app to rescan. Open External Plugins → FATSTACK.

The previous 0.2.5 build was user-confirmed working. Following explicit approval, 0.2.8 was installed on Samsung USB, all 28 copied file sizes verified, its installed version checked, and the MPC app restarted successfully. The new layout's hardware feedback remains pending; see integration-v028/deployment.json. Native tests do not measure MPC CPU or confirm touch-screen rendering.

Version 0.2.12 has been built and verified locally only. No installation or MPC restart was performed for this core update.

MPC Sample: effect/Knob FX on firmware 1.4.0+ with Dev Enhancements (Beta) and Custom Plug-In Support, installed through microSD SD Card Access. Knobs: Fatness/Color/Gain; SHIFT: Output/AutoGain/Mix. The Sample does not display this skin.
