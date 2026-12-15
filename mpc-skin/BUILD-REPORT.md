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
