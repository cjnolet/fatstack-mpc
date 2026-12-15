# FATSTACK 0.2.11

Stereo saturation and peak compression for MPC hardware, with separate silver controls over the completed sausage artwork. The larger Output fader has equally spaced marks and no surrounding panel. Mix remains in the footer.

Output: −24 to +10 dB after Auto Gain/Mix, default 0 dB. Factory preset changes preserve your Output trim; saved projects restore their saved trim. Positive trim can exceed full scale. Fatness controls saturation/compression, Color changes tone, and Gain changes the level into the processor. Oversampling: 1×/2×/4×/8×, default 4×. Mix: 0–100%, default fully wet. Auto Gain defaults Off; switch it on to compare average RMS against bypass. Saved projects retain their saved Auto Gain setting. Four meters update at 30 Hz. Lit bars turn red independently when an input or final output channel reaches/exceeds 0 dBFS, held for 750 ms. Lower Output if the output meters turn red. A host-idle recovery callback refreshes the skin once when audio resumes after prolonged silence; the new idle fix still needs hardware confirmation.

Factory programs: Init, House Bass, Drum Bus, Supersaw, Festival Drop, Warm Vocals and Master Glue. All seven controls refresh after selecting a program or loading saved state. The original eleven parameter IDs/order, UID, factory order, Q-Link mapping and 32-frame latency are retained; four non-automatable clipping flags are appended.

The shared measured processor is synchronized with canonical DSP 0.2.5, including its measured stage idle behavior. This update retains the approved layout, controls and Output-preserving preset behavior. The wrapper adds oversampling, RMS Auto Gain, aligned Mix and Output trim. Its math helper's BSD-3-Clause notice is included in Content/THIRD_PARTY_NOTICES.txt. These models are approximations and do not promise exact reference-plugin identity.

Requires MPC OS 3.10.1+, Enable Enhancements and External Plugin Support. Install the complete folder under VST2 Plugins on the selected drive. Save and restart the MPC app to rescan; choose External Plugins → FATSTACK. The new skin/core combination still needs hardware confirmation; native tests do not measure MPC CPU.

MPC Sample: Knob FX on firmware 1.4.0+, via microSD SD Card Access with Dev Enhancements (Beta)/Custom Plug-In Support. Knobs: Fatness/Color/Gain; SHIFT: Output/AutoGain/Mix. MPC Sample does not display skins.

## License

Original FATSTACK code is licensed under MIT (see the repository LICENSE and packaged Content/LICENSE.txt). The BSD-3-Clause math-helper attribution and license remain in Content/THIRD_PARTY_NOTICES.txt.
