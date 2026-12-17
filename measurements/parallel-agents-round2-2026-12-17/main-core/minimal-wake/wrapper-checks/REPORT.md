# Current-main MPC wrapper checks

All six unchanged current-main wrapper tests pass under AddressSanitizer and UndefinedBehaviorSanitizer. A separate 12-condition long-idle panel also matches the raw core word for word after accounting for the wrapper's declared 32-frame delay.

The private project copies 76 tracked source, test, UI and asset files from current main. Its original synchronization check passed before candidate substitution. After replacing only the raw processor with frozen candidate `bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd`, the unchanged `mpc-skin/sync_core.py` generated and checked its header and manifest.

Exactly three files differ from main: the raw source, generated `FatstackCore.h`, and `CORE-SYNC.json`. Wrapper source, UI, assets, metadata, identities, all 17 parameters, version 0.2.19 and the default 1x mode remain unchanged.

Generated core SHA256: `f3655dfe32dfcbfc1e411bf343805e6d0ef25ddc1b0c9b51ca91bab70e4e6c01`.

CORE-SYNC SHA256: `21e6b382520ff21611121998f9de89aecf7a2d219b1ad4b4f90a6e07fc22d582`.

## Existing tests

| Unchanged test | Result |
| --- | --- |
| core_sync | Pass: rejects generated source, helper, license and manifest drift |
| core_parity | Pass: 10 mono/stereo cases at 44.1/48/96/192/384 kHz; variable blocks, off-grid steps, resets and in-place processing; 2,293,095 sample checks with maximum error zero |
| features | Pass: oversampling, Mix, Output, persistent controls, state, latency and live changes |
| autogain | Pass: all 54 bypass comparisons under original tone, noise and drum guards |
| skin | Pass: original UI, asset, Q-Link and overlay checks |
| meter_clipping | Pass: 42 signed, adjacent-float, stereo and rate boundary cases, plus hold, expiry, reset and Output clipping |

The existing 8x tests at 96/192/384 kHz also retain finite output. `results/results.json` reports `PASS` and `source_changed_during_checks: false`.

No test source or assertion changed. `SDKROOT` supplies the standard macOS headers. `ASAN_OPTIONS=detect_leaks=0` disables unsupported macOS LeakSanitizer; AddressSanitizer and UndefinedBehaviorSanitizer remain active. No test failed and no guard was relaxed.

## Long-idle parity

Twelve separately frozen conditions combine 44.1/48/96 kHz, blocks 31/128, and Fatness 77 control changes one or 65 frames before excitation. Each input starts with `rate + 65` literal zero frames. Gain and Color remain zero; Output is 0 dB, oversampling 1x, Auto Gain Off and Mix 100%.

Each complete wrapper output is compared with the raw output delayed by its declared 32 frames, including the expected zero first 32 wrapper frames. This is internal core parity; no reference audio is aligned or fitted. The final 32 raw frames have no delayed counterpart before the wrapper recording ends and remain retained in full.

All 12 cases pass ASan/UBSan with maximum error zero and no different Float32 words. All complete inputs, raw outputs and wrapper outputs are retained as `.f32` files with hashes in `LONG-IDLE-RESULTS.json`.

The separate NumPy audit reloads all 36 arrays, verifies their hashes, recomputes all 1,883,328 paired sample comparisons, and checks every frozen project source hash. It reproduces exact equality. Run `audit_long_idle.py` to repeat that audit.

## Scope

This establishes native wrapper/core integration and functional behavior for the stated conditions. It does not establish MPC hardware execution or real-time callback deadlines. No package was installed and no shared source changed. Root separately owns actual JUCE builds, fresh reference validation and any product integration.
