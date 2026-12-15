# Local 0.2.12 integration findings

PASS: the complete 8ba65f2 meter/clip wrapper is combined with frozen canonical raw DSP 0.2.6 at 77c791b. The production wrapper changes only version 211 to 212. All 24 assets and all 15 parameters remain unchanged. Raw DSP, helper, notice and artwork generator were not edited during this integration.

All six core checks and all 17 host checks pass. Canonical/wrapper parity is exact over 2,293,095 samples after the known 32-frame delay in neutral wrapper mode. Native and identically sanitized idle hosts each pass 54 recoveries and 11,624,580 exact same-core audio samples. ASan/UBSan, presets, 70 Output-preserving selections, clipping thresholds/hold, AGC, legacy state and meter-aware host checks pass. Native, ARM32 and ARM64 builds pass with zero validator errors/warnings. Independent source/test-contract review passes.

Historical 0.2.10/core205 remains the recovery negative control. A separately frozen non-recovery b043ecc wrapper with generated core206 is the positive exact-audio control. Both non-recovery controls fail recovery as intended; candidate206 versus historical205 fails exact audio as expected. The test runner adds paired optional audio-baseline arguments without weakening assertions or tolerances. This baseline split is the only test-design adjustment.

Verified package: `mpc-skin/dist/fatstack-0.2.12-mpc.zip`, 11,826,948 bytes, 31 entries, SHA-256 `990f18b63321a94e00b661b7cd274fbfa5f785a7d1ce4d477a893ff87e3c0521`. All prior recorded ZIP hashes are preserved. Full provenance is in RESULTS.json; immutable source snapshots and independent review are included as text/source evidence.

No installation or MPC restart occurred. The historical installed baseline remains 0.2.8. Local tests establish documented FATSTACK core/wrapper parity and host contracts; exact commercial-reference equality, enhanced-mode equivalence and physical-MPC behavior are not established. The parent conversation owns the original repository merge/check-in and ongoing reference research.
