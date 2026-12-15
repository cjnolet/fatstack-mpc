# Fatstack

The MPC standalone release is built from [mpc-skin/plugins/Fatstack](mpc-skin/plugins/Fatstack), with the approved skin, oversampling, Mix, Auto Gain and Output trim. See [the MPC README](mpc-skin/README.md) for controls, validation and limitations. Original FATSTACK code is [MIT-licensed](LICENSE); bundled third-party notices remain in [Content/THIRD_PARTY_NOTICES.txt](mpc-skin/plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt).

Stereo saturation, compression, and tone shaping for MPC hardware and macOS VST3. Manufacturer: FreqHeads. FATSTACK is an independently developed response model and is not affiliated with Dada Life. Its adapted public fastapprox routines use the BSD-3-Clause license; see [third-party notices](plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt).

Raw DSP 0.2.8 improves the measured audio-operation order and avoids numerical residue in the exact Color identity subspace. The [validation checkpoint](measurements/refinement-v8-2026-12-15/UNITY-PROMOTION.md) records all nine fresh gates passing, including exact ARM/Intel/native agreement and three bit-exact quiet reference controls. **Fatstack is not sample accurate or a verified perceptual match to Sausage Fattener across arbitrary audio and settings.** Significant Color/automation differences remain; every measured regression is retained.

The [current matching policy](docs/REFERENCE-MATCHING-POLICY.md) follows the user's direction to reproduce all measured reference behavior, including supported startup/history effects. Earlier static-control documents describe historical requirements and remain as evidence. Primary reference scores retain complete raw recordings without alignment, gain fitting or trimming.

The four parameter IDs, order, ranges, plugin UID, and seven preset names remain compatible. Color 0 is now the neutral EQ setting; the Init preset and default Color have changed from 50 to 0. Saved projects retain their explicit parameter values and will use the revised DSP.

## Local MPC skin build 0.2.14

The [MPC skin variant](mpc-skin/README.md) combines canonical raw DSP 0.2.7 with the other chat's committed 0.2.13 FreqHeads design, live dark-metal knobs/rings, Oversampling tap menu, Auto Gain toggle, numeric Mix, −24…+12 dB Output and −60…+6 dBFS meters. Only the clipping region turns red. Existing idle recovery and Output-preserving factory presets remain intact. All fifteen parameter IDs/order are retained. [Core sharing](mpc-skin/CORE-SHARING.md) and [integration evidence](mpc-skin/INTEGRATION.md) document canonical parity and the oversampling rate adaptation. Use 1x, Auto Gain Off and 100% Mix for core comparisons, with the wrapper's declared delay accounted for only in internal parity tests.

![FATSTACK skin preview](mpc-skin/skin-preview.png)

The image is a generated build-time preview; live readout font metrics can differ slightly on hardware. Version 0.2.14 is a local core update; 0.2.13 remains separately frozen for the other chat's OpenMPC submission. Installed 0.2.11 remains the reported device baseline while device operations are paused for the OS update. The approved MIT license and third-party notices are preserved. No installation, restart or hardware/CPU claim follows from this reconciliation.

## Build and use

- [MPC build and installation](docs/BUILD.md)
- [macOS VST3 build and offline host](desktop/README.md)
- [Measured DSP architecture and validation limits](docs/MODEL-V2.md)
- [Reference measurement workflow](docs/COMPARISON.md)

Local versioned raw builds are saved under `dist/0.2.7/` and the private `measurements/refinement-v8-2026-12-15/unity-candidate/` build; earlier frozen checkpoints are retained. Generated audio and binaries remain local; source, probe definitions, metrics, and reports can be versioned.

MPC hardware requires MPC OS **3.10.1 or later**, with **Enable Enhancements** and **External Plugin Support** enabled under Preferences > Enhancements (Beta). Copy the complete `Corey Nolet - VST - FATSTACK` package folder into `VST2 Plugins` on the selected drive, save your project, and restart the MPC app to rescan. Effects also support MPC Sample Knob FX on firmware **1.4.0+**, installed through its microSD card in SD Card Access mode with MIDI Config > Dev Enhancements (Beta) > Custom Plug-In Support enabled.

No firmware modification is needed. The new version has been cross-compiled and tested in local hosts; installation and real-device audio checks are separate from those tests.

The existing local enhanced wrapper still uses raw 0.2.7 pending reconciliation with the latest published UI. No device installation or restart is authorized from this work stream.
