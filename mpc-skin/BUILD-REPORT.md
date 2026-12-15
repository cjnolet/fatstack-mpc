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
