# FATSTACK 0.2.14 — FreqHeads skin

This MPC build follows the user-supplied FreqHeads design: the original FATSTACK header, sausage mascot and logo; purple/black textured panel; dark brushed-metal knobs with live white pointers and purple/gold rings; green/yellow stereo meters; Output fader; and bottom Oversampling, Auto Gain and numeric Mix pills. The controls and values are live. `skin-preview.png` is a build-time preview, not a hardware screenshot. Live values use the MPC's supported Roboto Bold font; preview values use the available local Arial Bold approximation. `UI-LAYOUT.md` and `artwork-input/freqheads/PROVENANCE.json` document geometry, original artwork and built-in imagegen prompts.

Output spans −24 to +12 dB after Mix and Auto Gain and defaults to 0 dB. Following the user's latest correction, there is no extra OUTPUT heading or numbered fader scale. Unlabeled marks on both sides align with the OUT meter rows alongside the rail, exactly 27 pixels apart. They are visual guides; the value pill shows actual Output gain. The user explicitly confirmed keeping −24…+12 dB gain while matching only the meter's marks. Factory preset selection preserves current Output, including reselecting Init. Saved chunks restore saved Output in dB across the range expansion; normalized host automation follows the new range.

Factory programs: Init, House Bass, Drum Bus, Supersaw, Festival Drop, Warm Vocals and Master Glue. Program/state loading publishes all seven user controls before refreshing the display. Auto Gain defaults Off; saved states retain their setting. Oversampling defaults to 4×; tapping its value opens a native menu with 1×, 2×, 4× and 8×. It also accepts hardware Enter. Mix defaults to 100% wet and can be dragged horizontally in its value pill, adjusted with Q-Link, or double-tapped for its adjustment overlay.

Four stereo peak meters publish at 30 Hz over −60…+6 dBFS. Actual samples with magnitude at least 1 trigger the corresponding channel's clipping indication. Only the zero/positive upper cells turn red, up to the measured overload height; lower cells keep their green/yellow colors. A 750 ms peak hold makes brief overloads visible, then permits a smaller continuing overload to replace the peak. Output detection follows Mix, Auto Gain and Output trim. If audio callbacks stop, idle service clears the monitor outputs and keeps the host timer registered; on resumed audio it requests one UI-thread refresh and republishes values. The long-idle repair still needs extended hardware confirmation. See `METER-RECOVERY.md`.

UID CnFs, manufacturer Corey Nolet, name FATSTACK, all 15 parameter IDs/order, seven factory-program names/order, Q-Link mapping, and 32-frame latency remain stable. The original eleven parameters retain their indices; non-automatable clip flags are indices 11–14. FreqHeads is the supplied skin branding; plugin identity remains stable so existing projects find the skin.

The core is canonical raw DSP 0.2.7, source SHA-256 `ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`. It makes operation order and plain-parameter mapping explicit while preserving validated ARM audio. `sync_core.py --check` verifies generated core/helper/notices. `CORE-SHARING.md` documents the class/entry-point/internal-rate adaptations. Oversampling, Auto Gain, Mix and Output intentionally change the response; exact parity with the canonical FATSTACK core does not establish identity with another commercial plugin.

## Build and validation

From this directory, using the MPC SDK Python environment:

    python -B sync_core.py --check
    python -B build_skin.py --sdk /absolute/path/to/mpc-plugin-builder-sdk
    python -B /absolute/path/to/mpc-plugin-builder-sdk/tools/build.py plugins/Fatstack
    python -B tests/run_core_checks.py --sdk /absolute/path/to/mpc-plugin-builder-sdk \
      --output /fresh/evidence/directory --tests core_sync core_parity features meter_clipping autogain skin
    python -B /absolute/path/to/mpc-plugin-builder-sdk/tools/package.py plugins/Fatstack --out dist

`integration-v0214/`, `BUILD-REPORT.md` and `BUILD-SNAPSHOT.json` record the final design's checks. Native/ARM32/ARM64 builds and SDK validation pass. Sanitizer/core parity checks retain 2,293,095 samples with maximum error zero against canonical FATSTACK at 1×, Auto Gain Off and Mix 100 after 32 frames. Feature checks include 84 Output cases through +12 dB and smooth live trim. Preset tests cover 84 Output-preserving selections/reselections at six levels. Native and sanitized recovery hosts each pass 54 recoveries and compare 11,624,580 same-core/same-range audio samples exactly. Historical binaries remain explicit negative controls. Skin checks cover required handles, uncovered targets, native frame sizes, live menu choices, animated rings/pointers, meter clipping heights, meter-aligned unnumbered Output marks, absent title/captions and exact original header pixels.

## Installation and hardware status

Package: `dist/fatstack-0.2.14-mpc.zip`, with both ARM architectures, complete skin and notices. Requires MPC OS 3.10.1 or later, Enable Enhancements and External Plugin Support. Copy the complete `Corey Nolet - VST - FATSTACK` folder into `VST2 Plugins` on the selected drive, save the project, and restart the MPC app to rescan. Load External Plugins → FATSTACK.

Version 0.2.11 was installed with approval and the app restarted. The user then paused device operations for an OS update. This 0.2.14 integration has not been installed or tested on hardware. Local checks do not establish MPC touch rendering or CPU. OpenMPC registration uses an initial prerelease with no Verified claim.

MPC Sample: effect/Knob FX on firmware 1.4.0+, with Dev Enhancements (Beta) and Custom Plug-In Support; install through microSD SD Card Access. Knobs: Fatness/Color/Gain; SHIFT: Output/AutoGain/Mix. The Sample does not display this skin.

## License

Original FATSTACK code is MIT licensed (`../LICENSE`, packaged `Content/LICENSE.txt`). The BSD-3-Clause fastapprox notice remains in `Content/THIRD_PARTY_NOTICES.txt`. Packaged MIT notices also retain the inMusic SDK and OpenMPC installer/tool authors' attribution.
