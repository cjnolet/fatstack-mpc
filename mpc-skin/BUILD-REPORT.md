# FATSTACK 0.2.14 common-core integration

This local build keeps the approved FreqHeads UI13 wrapper/assets from immutable `0469c9d`. The wrapper changes only info version 213→214; package metadata is 0.2.14. `sync_core.py` generates the self-contained adapter from frozen raw DSP 0.2.7, SHA-256 `ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`; generated core SHA-256 is `3185f2963684f0766f33304c10800187b3cf838667b2c3bc3b79cce0e3baffe5`. Explicit operation order/local plain mapping preserve current-setting targets without a history lookup.

All 15 parameter IDs/order/defaults, 32-frame latency, preset/Output behavior, idle recovery and clipping logic remain intact. All 16 approved skin files, artwork, previews, generator and tracked test assertions are unchanged. Output remains −24…+12 dB, meters −60…+6 dBFS, with 27px unnumbered meter-aligned fader guides and no additional OUTPUT title.

- `integration-v0214/core-checks/results.json`: all six checks pass, including 2,293,095 exact canonical/wrapper sample comparisons after the known 32-frame delay, 84 Output cases through +12 dB, 42 clipping cases and 54 Auto Gain cases; ASan/UBSan are active.
- `integration-v0214/plugin-hosts/results.json`: all 17 checks pass. Native and identically instrumented sanitizer hosts each pass 54 recovery episodes and 11,624,580 exact same-core/same-range audio samples. All 84 Output-preserving preset selections/reselections, legacy chunks and the 19-check meter-aware simulator pass. The tracked old Output+12 non-recovery wrapper is copied verbatim with new207 headers as the positive audio control; historical 0.2.10/core205 remains a negative recovery control. No assertions or tolerances changed.
- Native, ARM32 and ARM64 SDK builds pass validation with zero errors/warnings. All four release archives pass CRC and exact packaged UI/ELF/four-notice checks. SDK archive `dist/fatstack-0.2.14-mpc.zip` has SHA-256 `5411b7e9883eb960bb635020bd495c0480fbb9cee7da43d0ac3eccf23268b8b0` (21,977,784 bytes). Ten pre-existing archives retain their hashes, including exact 0.2.13 SDK `074710b69ad1235d272f342bde221821835a267cf0b0575a9055d3f1758da81a`.
- Both local OpenMPC CPU archives pass portable/catalog checks with five disclosed warnings: the retained 127-frame knob, meter and fader strips exceed the suggested 16384px height. All four MIT/original/SDK/tool/BSD notices ship unchanged. No catalog or remote publication was performed.

The integration is local only. No MPC installation/restart occurred; hardware UI/touch/CPU/long-idle confirmation remains pending. Internal FATSTACK parity does not establish commercial-reference identity or universal architecture equality. Initial precheck/command-timeout/verifier-assumption records are retained alongside the complete passing results. Previous historical records follow.

# FATSTACK 0.2.13 validation — FreqHeads reference skin

The latest supplied FreqHeads artwork supersedes the separate silver-knob layout. Original header/brand pixels are retained; generated clean plate and transparent dark-metal face are combined with native live controls. See UI-LAYOUT.md and artwork-input/freqheads/PROVENANCE.json for the original and built-in imagegen prompts. The preview is an offline native-asset composition, not an MPC screenshot; supported live Roboto Bold values can differ slightly from the local Arial Bold preview.

The user requested −60…+6 dBFS meters with peak-only upper red cells, then removed the additional OUTPUT heading and fader number labels. Unlabeled fader guide marks align with OUT meter rows at exactly 27px intervals. The user explicitly retained −24…+12 dB Output gain. Meter peak hold is 750ms; lower cells retain green/yellow. All 15 IDs/order, defaults, presets/Output semantics, 32-frame latency, idle recovery and canonical raw206 source are retained.

Final checks are under integration-v0213/freqheads-final:

- meter-aligned-checks: canonical sync/parity, features, 42 clipping cases, 54 Auto Gain cases and skin checks pass with ASan/UBSan. Parity is 2,293,095 samples/max0 against canonical FATSTACK after 32 frames; it does not prove exactness against the commercial reference. 84 Output cases reach +12 dB.
- plugin-hosts: native and instrumented hosts each pass 54 idle recoveries and 11,624,580 exact same-core/same-range audio samples; 84 preset/reselection operations preserve Output, legacy chunks keep saved dB, meter cadence remains 30Hz. Deliberately failing historical controls remain recorded.
- build-final.log: native/ARM32/ARM64 build and SDK validation, zero errors/warnings. Later UI changes do not change the tested native binary hash.
- catalog-check-armv7.txt and catalog-check-aarch64.txt: portable catalog packages pass with five warnings each because the retained 127-frame knob/meter/fader filmstrips exceed the suggested 16384px height. These warnings are disclosed, not suppressed.
- RESULTS.json and verify_release.py audit source/test hashes, exact packaged skin/binaries/notices, versions and archive digests. Earlier 0.2.13 drafts under integration-v0213 and earlier logs are superseded; final hashes apply only to the final package.

No hardware operation occurred. Installed 0.2.11 remains the baseline while the MPC updates its OS. The new design, touch/menu behavior, idle recovery and CPU still need real-device confirmation. OpenMPC uses an initial prerelease under MIT, with no Verified or exact commercial-reference claim. Visual fidelity is close rather than pixel-identical: knob/ring lighting, LED density and fader finish are native approximations; requested scale differences are intentional.

# FATSTACK 0.2.12 common-core integration

The complete meter/clip wrapper from `8ba65f246ad91f9b2479c506a96156f98ced3aca` now uses canonical raw DSP 0.2.6 at root checkpoint `77c791b`. Canonical source SHA-256 is `c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167`; generated core SHA-256 is `7f22d850643119147db289adc8eeef4f5602421f89d7e5c564e39fe8907fabc9`. Production wrapper changes only `info.version = 211` to `212`. All 24 approved skin assets, 15 parameter IDs/order, NeedIdle/effIdle recovery, Output-preserving factory loader, Auto Gain Off default, 4x default, Mix 100 and 32-frame latency remain intact.

- `integration-v0212/core-checks/results.json`: all six checks pass, including 2,293,095 canonical/wrapper samples with maximum error zero after the known 32-frame delay; 8x finite output through 3.072 MHz; 72 Output cases; 36 dry/rate/block/mode cases; 30 clipping cases; 54 AGC comparisons; ASan/UBSan. Worst tone/noise/drum AGC RMS errors are 0.00156309 / 0.0504826 / 0.447578 dB.
- `integration-v0212/compiled-host-checks/results.json`: all 17 checks pass. Native and identically sanitized idle hosts each retain 54 recovery episodes and 11,624,580 exact same-core audio samples. Tests retain one UI-thread display refresh per wake, no audio-thread refresh, stopped clip cleanup, 70 Output-preserving selections/reselections, legacy state, preset/meter hosts and the 19-pass meter-aware simulator with no warnings/failures.
- Historical 0.2.10/core205 remains the expected recovery-failure control. It cannot be the positive exact-audio control after the deliberate core206 update. A separately frozen b043ecc non-recovery wrapper with core206 supplies the same-core exact-audio comparison, using matching native or sanitizer/FP options. Both old wrappers still fail the intended recovery assertion; candidate206 versus historical205 fails the exact-audio assertion as expected. No assertion or tolerance was weakened. The test runner alone adds the separately identified audio-baseline arguments.
- `integration-v0212/sdk-build/`: native, ARM32 and ARM64 builds pass; validator reports zero errors and warnings. Independent source/test-contract review passes. All 24 assets match 8ba byte-for-byte; helper, notice and artwork generator are unchanged.
- `integration-v0212/RESULTS.json` and `BUILD-SNAPSHOT.json` record provenance, source/artifact hashes and verified ZIP contents. Package `dist/fatstack-0.2.12-mpc.zip` is 11,826,948 bytes with 31 entries; SHA-256 `990f18b63321a94e00b661b7cd274fbfa5f785a7d1ce4d477a893ff87e3c0521`. Existing 0.2.6/0.2.8/0.2.9/0.2.10 archives and the copied historical 0.2.11 archive retain their recorded hashes.

Version 0.2.12 was built locally only. No installation or restart occurred; the recorded device baseline remains 0.2.8. Exact wrapper/canonical parity applies to 1x, Auto Gain Off, Mix 100 and neutral Output after latency alignment. It does not establish exact commercial-reference equality, enhanced-mode equivalence or physical-MPC behavior. Historical records below are preserved.

# FATSTACK 0.2.11 validation

Meter wake-recovery candidate plus per-channel clipping colors, based on reconciled b043ecc/raw DSP 0.2.5. Core/helper/notices/generator unchanged. Installed hardware baseline is still 0.2.8; no new install or restart has occurred.

- build-0.2.11.log: native/ARM32/ARM64 and SDK validator, zero errors/warnings; compiled version 211, 15 parameters (original eleven retained, four non-automatable clip flags appended).
- core-checks/results.json: sanitizer core drift/parity/features/clip/AGC/skin pass. Canonical parity retains 2,293,095 samples/max error zero at 1×, Auto Gain Off and Mix 100 after 32 frames. This compares FATSTACK implementations, not the commercial reference.
- final-monitor-checks/results.json: current monitor tests, including stopped-processing clip cleanup, pass with ASan/UBSan. Thirty signed/adjacent-float/stereo/rate cases verify exact 0 dBFS threshold, 750 ms hold/expiry/reset and post-Output-trim detection. All current TUI bindings, 42px Output marks, native filmstrip sizes and transparent control artwork pass.
- final-plugin-hosts/results.json: native and instrumented host/plugin pass 54 simulated long-silence/stopped-processing/resume recoveries across nine rate/block settings. Exactly one UI-thread display refresh per wake; no refresh on the audio thread or during uninterrupted playback. Both SDK-native and identically instrumented old/new builds compare 11,624,580 audio samples exactly against frozen 0.2.10.
- The frozen 0.2.10 binary fails the new recovery assertion as expected. The host test models a stale subscription; actual MPC firmware behavior has not been traced. See METER-RECOVERY.md for this limitation.
- Existing meter-aware SDK simulator: 19 passed, zero warnings/failures, only eight explicitly named non-automatable monitor outputs excluded from persistent-state equality. All seven user controls remain checked.
- Existing factory/state suite: seven distinct program states/audio, cached UI refresh, 70 Output-preserving selections/reselections, saved Output restoration and invalid-load handling. Actual 0.2.3 chunks retain Output and saved Auto Gain On. Nine 30 Hz meter cases retain existing behavior.
- skin-and-parameter-compatibility.json: 22 existing non-TUI assets unchanged. Only TUI.json changes; meter-clip.png adds the conditional red bars. clipping-preview.png illustrates two independently clipping channels; it is not a device capture.
- The first sanitizer audio comparison used mismatched release/instrumented FP build options and failed exact equality. Its log/report are retained under plugin-hosts/. The corrected like-for-like build passes under final-plugin-hosts/. Production sources are identical in both runs.

Auto Gain's 54-case sweep remains valid from core-checks/: no production source changes followed it. Later changes add test assertions/compiler-matched sanitizer baselines only. All successful suite reports carry the same production-wrapper source hash. Real-device extended-idle recovery and clipping colors remain pending.

# FATSTACK 0.2.10 common-core update

The approved 0.2.9 wrapper and all 23 approved skin files are retained. Production wrapper code changes only version 209 to 210. The common core is regenerated from raw DSP 0.2.5, source `6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee`, including measured per-stage idle behavior. The helper and complete BSD notice remain unchanged.

- integration-v0210/core-checks/: source-drift rejection; exact canonical/wrapper parity (2,293,095 samples, max 0 after the known 32-frame delay); high-rate 8x through 3.072 MHz; 72 Output trim cases, 36 dry/rate/block/mode cases; state, aliasing, stereo isolation, live changes and in-place processing; 54 Auto Gain comparisons. ASan/UBSan passed. Worst tone/noise/drum AGC RMS error: 0.00156309 / 0.0504826 / 0.447578 dB.
- integration-v0210/compiled-host-checks/: 19 meter-aware simulator checks with no warnings/failures; seven distinct program states/audio; 70 factory/reselection operations preserving current Output at five levels; state/UI refresh, invalid-load handling, old saved Output/Auto Gain values, and nine meter host cases. The actual plugin and preset host pass ASan/UBSan together. Preserved 0.2.4 remains the expected preset-refresh negative control.
- integration-v0210/sdk-build/: native/ARM32/ARM64 compilation; package validator 0 errors/0 warnings. All 30 ZIP entries, versions, architecture hashes, full notices and approved UI files were checked. The convenience dist folder now exactly matches the built folder; one obsolete artwork file absent from the approved assets and previous ZIP is preserved in evidence.
- integration-v0210/RESULTS.json and BUILD-SNAPSHOT.json record source/artifact/UI hashes. The frozen 0.2.9 and 0.2.8 ZIPs retain their hashes. The 0.2.10 ZIP is `6d6ee9f0e2b76d30d39fddb1c9046da71830dbb04bafeb41f3e43d4690a05891`.

The 0.2.10 package was built locally only. No installation or MPC restart was performed. Exact canonical/core parity in 1x / AGC off / Mix 100% does not establish exact reference-plugin equality or physical-device validation. The canonical root source remained frozen throughout this integration.

Earlier build records follow.

# FATSTACK 0.2.9 common-core update

The 25c14e9/0.2.8 wrapper and every approved skin file are retained. Production wrapper code changes only version 208 to 209. The common core is regenerated from raw DSP 0.2.4, source `8de1be7ed587027b1a3bdaaaf58b375cc8b8641b9a28ba2f8c24ce0529b8c056`; the helper and BSD notice remain unchanged.

- integration-v029/core-checks/: source-drift checks; exact canonical/wrapper parity (2,293,095 samples, max 0 after the known 32-frame delay); high-rate 8x through 3.072 MHz; 72 Output trim cases, 36 dry/rate/block/mode cases; state, aliasing, channel isolation, live changes and in-place processing; 54 Auto Gain comparisons. ASan/UBSan passed. Worst tone/noise/drum AGC RMS error: 0.00156309 / 0.0504826 / 0.447578 dB.
- integration-v029/compiled-host-checks/: 19 meter-aware simulator checks with no warnings/failures; seven distinct program states/audio; 70 factory/reselection operations preserving current Output at five levels; state/UI refresh; invalid-load handling; old saved Output/Auto Gain values retained; nine meter host cases. The actual plugin and preset host pass ASan/UBSan together. The preserved old 0.2.4 preset-refresh failure remains a negative control.
- integration-v029/sdk-build/: native/ARM32/ARM64 compilation and package validator 0 errors/0 warnings. Archive versions, architectures and full notice were verified.
- integration-v029/RESULTS.json and BUILD-SNAPSHOT.json hold source/artifact/UI hashes. PRESERVED-v028.json verifies the frozen 0.2.8 ZIP; it was not overwritten.

The 0.2.9 package was built locally only. This work did not install anything or restart the MPC. Parity with the common core in 1x / AGC off / Mix 100% is distinct from exact reference-plugin equality or physical-device validation.

Earlier build records follow.

# FATSTACK 0.2.8 validation

Combined local build of approved UI checkpoint 93a7b1b and common-core update 0d08173. Version-only merge conflicts resolve to 0.2.8/208. The canonical root DSP and generated core/helper/notices/sync generator remain unchanged from 0d08173.

- build-0.2.8.log: native + ARM32 + ARM64 build; SDK validator 0 errors, 0 warnings.
- integration-v028/core-checks/results.json: core synchronization/drift rejection; 2,293,095 wrapper/canonical parity samples with max error 0 after the known 32-frame delay; 8× high internal-rate finite-output cases; ASan/UBSan.
- Same core checks: 72 stereo Output cases from −24 through +10 dB, smooth live Output adjustment, 36 aligned dry-path cases, state/aliasing/meters/stereo/in-place/live-control regressions.
- Auto Gain: 54 bypass RMS comparisons; worst tone/noise/drum error 0.00156306 / 0.0504822 / 0.447578 dB. Off remains the default.
- integration-v028/plugin-hosts/results.json: native and sanitizer-instrumented built-plugin/preset-host tests pass. All seven programs refresh cached controls, produce distinct audio, preserve Output during 70 selections/reselections at five levels, and saved chunks restore saved Output.
- Actual 0.2.4 binary remains the negative control for missing preset notifications. output-preservation-negative-control.json rebuilds committed 0.2.5 and confirms it fails the new Output-preservation assertion as expected.
- Meter-aware SDK host: 19 passed, 0 warnings, 0 failures; only four volatile meters excluded from persistent-state equality. Nine cached-host cases retain 30 Hz notifications (maximum gap 42.6667 ms), responsive meters, silence release and editable controls. Actual 0.2.3 chunks preserve Output and saved Auto Gain On.
- UI regression: every native knob frame is transparent outside the silver face, and captions/readouts/OUTPUT have no backing. The larger Output target and all four Oversampling buttons remain uncovered. All seven Output marks are exactly 42px apart; thumb alignment is verified at each labelled dB level. Mix's 127 endpoint-safe frames and footer placement are retained.

The native-layer skin-preview.png implements the approved layout; see UI-LAYOUT.md and ARTWORK-PROMPTS.md. The latest hardware-confirmed version remains 0.2.5. No 0.2.8 installation/restart has occurred. New rendering/touch behavior and hardware CPU remain pending. Core parity is against the canonical FATSTACK processor, not proof of exact identity with the reference commercial plugin.

# FATSTACK 0.2.6 local combined-core validation

- Canonical root DSP 0.2.3 source SHA-256: `c9f234b0e621c664c11dc7223240d03d2006b8fa0e8242e31ed413c0544c5201`. Wrapper/preset source: `52eb658`, with only its package version changed to 206.
- `integration-v026/final-checks/`: core drift rejection; 2,293,095 sample parity checks with maximum error zero after the declared 32-frame delay; 72 Output trim cases through +10 dB; 36 dry/rate/block/mode cases; state, meters, stereo isolation, aliasing, mode changes and in-place processing. ASan/UBSan passed. High-rate 8x checks reach 3.072 MHz internally.
- The existing 54-case Auto Gain comparison explicitly enables its `on` instance now that factory defaults are Off. Worst tone/noise/drum RMS error: 0.00156306 / 0.0504822 / 0.447578 dB. The tested 4x third-harmonic alias reduction is 102.567 dB; that result applies to the named 19 kHz probe, not every signal.
- `integration-v026/built-host-checks-final/`: 19 meter-aware host checks with no warnings/failures; seven presets with cached-screen refresh, distinct audio, same-program reset, chunk refresh, and rejected-state handling; nine cached-meter host cases and four real old-state chunks preserving Output dB and a saved Auto Gain On setting. The expected preset-refresh failure is reproduced against the preserved 0.2.4 binary. The current plugin and preset host also pass ASan/UBSan together.
- `integration-v026/sdk-build/`: native, ARM32 and ARM64 builds; package validator 0 errors/0 warnings; package/ZIP versions and complete BSD notice verified. `BUILD-SNAPSHOT.json` and `CORE-SYNC.json` hold final hashes. All 22 approved skin files match `52eb658`.

This package was built locally and was not installed or restarted on the MPC. Exact canonical/wrapper parity in the documented neutral wrapper mode does not establish identity with Sausage Fattener or with enhanced modes. Physical MPC audio/CPU and the combined build's preset behavior remain separate hardware checks.

The sections below preserve earlier build records.

# FATSTACK 0.2.5 validation

- preset-baseline-0.2.4.log: reproduced missing screen notifications using the actual compiled previous build.
- preset-host-0.2.5.log: seven unique program states and names, distinct audio, all seven controls refreshed before display update, same-preset reset, saved-state UI refresh, invalid loads ignored.
- preset-asan-0.2.5.log: the preset host and loaded plugin both instrumented with ASan/UBSan; same suite passes.
- build-0.2.5.log: native/ARM32/ARM64; 0 errors, 0 warnings.
- host-sim-0.2.5.log: 19 passed, 0 warnings, 0 failures, same four volatile-meter state exclusions.
- feature-tests-0.2.5.log: sanitizer feature regressions, including 72 output-level cases and 36 dry-path cases, pass.
- control-host-0.2.5.log: prior chunks retain output dB and saved Auto Gain On; nine 30 Hz meter cases pass.
- skin-tests-0.2.5.log and skin-match-0.2.4.json: structure/layout valid; all 22 skin files match hardware-confirmed 0.2.4 byte-for-byte.

0.2.5 preset selection on MPC remains pending confirmation. Shared SDK and frozen FatstackCore.h are unchanged. The dispatcher adapter operates only after program/chunk loads on the host lifecycle thread; no callback work was added to audio process().

# FATSTACK 0.2.4 validation

- build-0.2.4.log: native + ARM32 + ARM64; 0 validator errors/warnings.
- host-sim-0.2.4.log: 19 passed, 0 warnings, 0 failures, with four volatile-meter state exclusions.
- feature-tests-0.2.4.log: ASan/UBSan, 72 Output trim cases including +10 dB and live smoothing, plus existing DSP regressions.
- control-host-0.2.4.log: four actual previous-version chunks preserve output dB; nine rate/block cases with all seven user controls editable, all four oversampling selections and 30 Hz meter notifications.
- skin-tests-0.2.4.log: strict required custom handles, rejected malformed fixture, 127 clean Mix frames, direct button targets, opaque Output film strips with correct bounds/upward orientation and all seven level captions.
- blank-screen-0.2.3-diagnostic.json: exported MPC TUI matches the shipped 0.2.3 file byte-for-byte; its empty plate component lacked componentData.data.handleName. That component is removed in 0.2.4.

These are local checks. The 0.2.3 blank screen is an actual hardware failure that the earlier validator missed. 0.2.4 screen/touch confirmation remains pending. The source histories were reconciled in 52d67c9 while preserving root DSP checkpoint b33e6d4 separately.

# FATSTACK 0.2.3 validation

- build-0.2.3.log: native/ARM32/ARM64, validator 0 errors and 0 warnings.
- host-sim-0.2.3.log: 19 passed, 0 warnings, 0 failures (same four volatile-meter state exclusions).
- feature-tests-0.2.3.log: ASan/UBSan; 60 Output trim combinations plus a smooth live adjustment, 36 dry-path/rate/block/mode cases, state, aliasing, meters and in-place processing pass.
- control-host-0.2.3.log: built-plugin load; all seven user controls automatable, four Oversampling selections correct, nine rate/block cases at 30 Hz, four meter signals and silence release pass.
- skin-tests-0.2.3.log: four direct/focusable/uncovered button targets, correct Output fader/readout binding, no covered OUT meters, 127 clean Mix frames.

The frozen core and audio process() are unchanged from 0.2.2; changes to C++ are version 203 and editable/automatable Oversampling metadata. Actual 0.2.3 MPC touch behavior, display rendering, and hardware CPU remain pending.

## Previous 0.2.2 measurements retained for provenance

# FATSTACK 0.2.2 validation

- fix-build.log: native + ARM32 + ARM64; validator 0 errors, 0 warnings.
- fix-host-sim.log: 19 passed, 0 warnings, 0 failures; only four volatile meters excluded from persistent-state equality.
- meter-notifications.log: 9 cached-host cases, 30 Hz, maximum gap 42.6667 ms.
- feature-tests.log: ASan/UBSan feature regressions pass.
- autogain-tests.log: ASan/UBSan, 54 bypass RMS comparisons pass; worst tone/noise/drum error 0.001386 / 0.050166 / 0.448514 dB.
- autogain-025s-diagnostic.log: original measurement-window diagnostic, including the +1.503 dB drum result that motivated the slower measurement.
- tests/skin_regressions.py: all 127 Mix frames opaque and unclipped; four labelled oversampling buttons and correct parameter bindings.

The saturation core is byte-identical to the frozen 0.2.1 source snapshot. The new wrapper changes only its version, meter host notifications, and Auto Gain measurement time. Actual MPC meter refresh, screen/touch operation, and CPU are pending hardware validation.

The native feature/Auto Gain test executables were built with Apple clang++, -O2 -fsanitize=address,undefined -fno-omit-frame-pointer, the SDK framework include path, and the CommandLineTools MacOSX SDK's libc++ headers. The notification host loads the actual built dylib. Shared SDK files are unchanged.
