# FATSTACK 0.2.3

Stereo saturation and peak compression for MPC hardware.

Drag LEVEL beside the OUT meters to adjust final output from -24 to +6 dB. The yellow track mark indicates 0 dB. The readout shows the current output trim. LEVEL acts after Auto Gain and Mix, and saves as the existing Output parameter.

Tap 1x/2x/4x/8x to select Oversampling. This build makes Oversampling editable/automatable and uses directly bound native buttons with self-contained captions. Higher modes use more CPU. Default 4x.

Fatness and Color shape saturation and tone; Gain sets input drive. Auto Gain matches average input RMS, with a one-second measurement, and removes added volume boost. Default on. Mix blends latency-aligned dry/wet audio, default 100% wet. Four peak meters publish host updates at 30 Hz.

UID, parameter IDs/order, preset mappings and 32-sample latency are retained. All local build, simulator, DSP and UI checks pass. The new Output touch behavior and Oversampling buttons require hardware confirmation.

Requires MPC OS 3.10.1+, Enable Enhancements and External Plugin Support. Copy the plugin folder into VST2 Plugins on your chosen drive. Save your project, restart the MPC app to rescan, and find FATSTACK under External Plugins.

MPC Sample: effect/Knob FX, firmware 1.4.0+ with Dev Enhancements (Beta) and Custom Plug-In Support; install via microSD SD Card Access. Knobs: Fatness/Color/Gain; SHIFT: Output/AutoGain/Mix.
