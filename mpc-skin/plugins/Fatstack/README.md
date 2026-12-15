# FATSTACK 0.2.4

Stereo saturation and peak compression for MPC hardware.

LEVEL beside the OUT meters adjusts final output from -24 to +10 dB, after Auto Gain and Mix. Drag vertically. The scale labels +10/+6/0/-6/-12/-18/-24 dB; 0 is highlighted, with the current value below. Default 0 dB. +10 dB can clip a hot signal. Existing saved state chunks preserve their dB setting; normalized Output automation uses the expanded range.

Oversampling: directly bound 1x/2x/4x/8x touch buttons, default 4x. Fatness and Color shape saturation/tone; Gain sets input drive. Auto Gain matches average input RMS and removes the added loudness boost, default on. Mix is latency-aligned dry/wet, default 100%. Four peak meters notify the host at 30 Hz.

This repairs the malformed skin component associated with the completely blank 0.2.3 editor. The Output fader uses the existing film-strip control format. Local build, simulator, sanitizer, old-state and structural checks pass; 0.2.4 still requires hardware rendering/touch confirmation.

Requires MPC OS 3.10.1+, Enable Enhancements and External Plugin Support. Copy the complete plugin folder into VST2 Plugins on the selected drive. Save the project, restart the MPC app to rescan, and open External Plugins → FATSTACK.

MPC Sample: effect/Knob FX, firmware 1.4.0+ with Dev Enhancements (Beta) and Custom Plug-In Support; install via microSD SD Card Access. Knobs: Fatness/Color/Gain; SHIFT: Output/AutoGain/Mix.
