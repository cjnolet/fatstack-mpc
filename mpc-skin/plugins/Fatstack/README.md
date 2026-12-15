# FATSTACK 0.2.2

Stereo saturation and peak compression for MPC hardware, with the approved FATSTACK artwork.

- Fatness and Color control saturation and tone; Gain controls input drive.
- Oversampling: tap 1x, 2x, 4x, or 8x. Higher settings use more CPU. Default 4x.
- Auto Gain matches the input's average RMS level and smooths its measurement over one second. It removes the added volume boost, so it sounds quieter than Auto Gain off. Default on.
- Mix blends latency-aligned dry/wet audio. Default 100% wet.
- Output trims final level after Auto Gain and Mix.
- Four input/output peak meters publish updates at 30 Hz.

This fixes stale meter updates, the Mix slider's ghost image/clipped thumb, and the empty oversampling menu in 0.2.1. UID and parameter IDs/order are unchanged. Reported latency is 32 host samples.

Requires MPC OS 3.10.1+, Enable Enhancements and External Plugin Support. Copy the enclosed plugin folder into VST2 Plugins on the selected drive. Save your project and restart the MPC app to rescan; FATSTACK appears under External Plugins.

MPC Sample: effect/Knob FX only, firmware 1.4.0+ with Dev Enhancements (Beta) and Custom Plug-In Support; install through microSD SD Card Access. Knobs: Fatness/Color/Gain; SHIFT: Output/AutoGain/Mix.

Desktop validation passes; the 0.2.2 screen/touch behavior and CPU still require hardware validation. Auto Gain measurements are RMS comparisons; perceived loudness varies with the recording. Oversampling and Auto Gain alter the plain core's response.
