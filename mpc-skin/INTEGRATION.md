# Local 0.2.20 source integration

Root checkpoint: 4d2bcb2, accepted raw0.2.8. Interface checkpoint:3ae67c0, released UI0.2.19. Source was assembled in a new staging directory without Git metadata. Raw processor/manifest/desktop adapter/CMake files match the frozen unity-candidate snapshot exactly. Only the MPC wrapper and its manifest reserve local0.2.20.

The imported interface retains17 parameter IDs/order, defaults4x/Auto Gain Off/Mix100%, Output-preserving factory programs,32-frame latency, meters and threaded popup lifecycle. UI assets remain exact UI19 bytes. The canonical core generator is copied unchanged from root and materializes the new raw208 header/helper/notices.

Source changes beyond version/doc reconciliation are limited to a menu-test API extension: a separate same-new-core audio baseline is optional, while actual legacy0.2.13/15/16 binaries remain state/negative controls. No audio/control algorithm is changed by that test separation.

Before native output, review the parent's CONTAINMENT-SNAPSHOT.json and COMMANDS.md. Core sync/parity/features, skin, normal/sanitized legacy/preset/meter/no-idle popup and SDK native/ARM checks pass. The preserved test-fixture failures and additive fixes are documented in the parent REPORT.md. New evidence belongs outside this project in the local integration directory. No old release checksums or publication claims are imported as new results. No deployment or publication is part of this task.

The first historical meter-wrapper/Clang control was not like-for-like; its failure is retained. The passing control uses the current wrapper with only idle recovery disabled and the same SDK native compiler as production. A separate preserved macOS ASan failure was localized by LLDB to stale global descriptors after instrumented DSO unload/reuse. The full ASan menu fixture now keeps DSO mappings until process exit, with global checks enabled, every effect closed and worker joined. Native library-unload coverage remains unchanged. Production source and approved assets never changed during these fixture fixes.

Committed evidence: [complete integration report](../measurements/refinement-v8-2026-12-15/ui20-integration/REPORT.md), [source manifest](../measurements/refinement-v8-2026-12-15/ui20-integration/MANIFEST.json), and [current integration metadata](INTEGRATION.json). The parent/staging references above describe the preserved assembly process.
