# FATSTACK 0.2.11 — initial public preview

Stereo saturation and peak compression for MPC standalone hardware, with the FATSTACK skin, Fatness/Color/Gain controls, 1x/2x/4x/8x oversampling, Auto Gain, dry/wet Mix, and -24 to +10 dB Output trim.

This preview adds meter recovery after extended silence and independent red clipping bars at 0 dBFS, held for 750 ms. Factory presets preserve the current Output trim; saved projects restore their saved trim. Auto Gain defaults Off. The measured DSP model remains an approximation; no exact reference-plugin match is claimed.

## Download and install

Requires **MPC OS 3.10.1 or later**, Enable Enhancements and External Plugin Support.

- **Recommended for manual installation:** `FATSTACK-0.2.11-mpc-sdk.zip`, containing both ARM32 and ARM64 builds. Unzip it and copy the complete `Corey Nolet - VST - FATSTACK` folder into `VST2 Plugins` on your selected drive. Save your project, restart the MPC app to rescan, and choose External Plugins → FATSTACK.
- `FATSTACK-0.2.11-mpc-armv7.zip` and `FATSTACK-0.2.11-mpc-aarch64.zip` are the corresponding per-CPU OpenMPC catalog packages. Their standard installer scripts are supplied for catalog tooling; manual folder installation above requires no system modifications.

## Validation and known limitations

The binaries and all 24 skin files are byte-identical to the tested 0.2.11 build. This release adds MIT licensing, retained BSD-3-Clause notices, and current OpenMPC manifests/installers. The OpenMPC catalog checks pass for both CPU packages. Akai SDK validation of the universal folder reports 0 errors and 0 warnings.

The catalog checker reports five filmstrip-height warnings per CPU package: the two knob strips (29,972 px), normal/red meter strips (33,909 px), and Output strip (36,068 px) exceed its recommended 16,384 px height. These graphics are retained from the tested layout; Gen1 rendering is unconfirmed.

Native/ARM builds, ASan/UBSan tests, canonical-core parity, 54 simulated idle/resume recoveries, clipping threshold/hold tests, state/preset compatibility and meter tests passed. The exact 0.2.11 build was copied to an MPC XL and its file sizes/version verified, but the new idle recovery and clipping display still await user confirmation. Gen1/Force/Sample hardware and MPC CPU use have not been measured. This release is a **prerelease**, not a hardware-verified catalog entry. The linked UI image is a generated native-layer preview, not a device capture.

## License

Original FATSTACK code is MIT-licensed. The packages include `Content/LICENSE.txt` and the existing BSD-3-Clause math-helper notice in `Content/THIRD_PARTY_NOTICES.txt`. No firmware, ROMs, samples, proprietary plugin binaries, or Akai stock skin assets are bundled.

## SHA-256

```
4c1e66926e7cb7d16b408e22aab92897ecb0c6e140b9904f8e2220c9af1f6c08  FATSTACK-0.2.11-mpc-armv7.zip
cf0181cbf4f816a6e8f6ab954184231352e1574dd010a0cb8f6382b06a8e39da  FATSTACK-0.2.11-mpc-aarch64.zip
a933937945ea648c8ff7186bc81d2b852405d5e5eee1b923f7df592529468141  FATSTACK-0.2.11-mpc-sdk.zip
```
