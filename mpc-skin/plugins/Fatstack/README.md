# FATSTACK 0.2.6

Stereo saturation and peak compression for MPC hardware.

This local integration combines the 0.2.5 preset/control refresh with the measured root 0.2.3 DSP, including separate float Fatness/Gain smoothing and the Color-controlled limiter knee. The self-contained core is generated from the canonical root source with recorded hashes. Public fastapprox routines use the BSD-3-Clause license; see Content/THIRD_PARTY_NOTICES.txt.

Factory presets: Init, House Bass, Drum Bus, Supersaw, Festival Drop, Warm Vocals and Master Glue. Selecting a preset now publishes all seven parameter values and refreshes the cached host controls. Saved-state loading does the same. Every non-Init program produces different audio on the test probe; hardware preset refresh still requires confirmation.

Auto Gain defaults to Off for new instances and factory presets. Existing saved projects retain their setting. Turn it on to compare processed audio against bypass at matched average RMS.

LEVEL spans -24 to +10 dB, after Auto Gain/Mix, with labelled ticks and 0 dB highlighted. Drag vertically; default 0 dB. Hot signals can clip with positive trim. Oversampling: 1x/2x/4x/8x, default 4x. Mix defaults to 100% wet. Four meters notify at 30 Hz.

The skin files are unchanged from working 0.2.4, which the user confirmed on hardware. UID, parameter IDs/order, factory program order and 32-sample latency remain stable. Local build, host, state, audio and ASan/UBSan checks pass.

Requires MPC OS 3.10.1+, Enable Enhancements and External Plugin Support. Put the complete folder in VST2 Plugins on the selected drive. Save and restart the MPC app to rescan; open External Plugins → FATSTACK.

MPC Sample: Knob FX on firmware 1.4.0+, via microSD SD Card Access with Dev Enhancements (Beta)/Custom Plug-In Support. Knobs: Fatness/Color/Gain; SHIFT: Output/AutoGain/Mix.
