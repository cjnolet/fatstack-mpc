# Fatstack 0.2.21 — local MPC candidate

Fatstack by FreqHeads is a stereo saturation and peak-compression effect.
The main controls run Gain, Fatness, Color from left to right. Gain ranges
from −36 to +36 dB; Fatness and Color range from 0 to 100%.

Use Mix to blend processed and dry audio. Oversampling offers 1x/2x/4x/8x and
defaults to 4x; Auto Gain defaults Off, Mix to 100% and Output to 0 dB.
Output ranges from −24 to +12 dB after Auto Gain/Mix; factory selection
preserves your Output trim. Positive Output can exceed full scale.
The wrapper reports 32 frames of latency.

Tap Oversampling to select a factor; selecting or reselecting closes its
popup. Tap Mix to open its slider; it closes about 400 ms after edits stop.
Tapping outside cancels. Q-Links 13–16 follow Gain/Fatness/Color/Output.
All 17 parameter IDs/order and the CnFs plugin identity remain stable.

This local candidate includes a targeted old-Gain saved-state migration.
Old saved dB values restore within the tested float tolerance; external
normalized Gain automation changes meaning with the expanded range.
Save a separate copy when testing old projects.

Native/ARM builds, local audio parity, persistent controls, meters, popups
and native/sanitized state tests pass. This version has not been tested
on MPC hardware, installed or published. Local checks do not establish
sample identity with another plugin or measure MPC CPU performance.

Requires MPC OS 3.10.1 or later with Enable Enhancements and External Plugin
Support enabled. See INSTALL.txt. The folder is `FreqHeads - VST - Fatstack`.
As an effect it also supports MPC Sample Knob FX on firmware 1.4.0 or later
with Dev Enhancements/Custom Plug-In Support, installed through its microSD
card using SD Card Access mode. Its Knob FX mapping remains the existing
Fatness/Color/Gain and SHIFT Output/Auto Gain/Mix mapping.

Original code is MIT licensed. Adapted public fastapprox math is BSD-3-Clause;
full attribution and license accompany Content/THIRD_PARTY_NOTICES.txt.
The UI uses the supplied FreqHeads artwork. Repository:
https://github.com/cjnolet/fatstack-mpc
