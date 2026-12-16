# Building raw 0.2.9 and local MPC 0.2.21

The root `plugins/Fatstack` and `desktop` directories contain raw 0.2.9 and its Gain-precision adapter. The MPC project is `mpc-skin/plugins/Fatstack`, version 0.2.21. Build and package the latter for MPC hardware. See [desktop instructions](../desktop/README.md) for the universal macOS VST3.

```sh
python3 mpc-skin/sync_core.py --check
python3 mpc-skin/tests/run_core_checks.py --sdk "$MPC_SDK" --output ../core-checks
python3 "$MPC_SDK/tools/build.py" mpc-skin/plugins/Fatstack
python3 "$MPC_SDK/tools/validate.py" mpc-skin/plugins/Fatstack
```

The generator also copies the shared FloatGainMapping header and hashes it in CORE-SYNC.json. The raw processor is changed only in Gain range/version relative to raw 0.2.8; the desktop adapter avoids loss of decoded float Gain targets. The MPC wrapper forwards normalized Gain and locally observes recognized legacy MPCP v2 Gain records. The shared SDK is unchanged.

Native/ARM32/ARM64 builds and validator pass with zero errors/warnings. Core parity, features, Auto Gain, clipping, legacy state, presets, meters and native/sanitized popup checks pass. The unmodified generic SDK host fails four volatile-meter state equalities, also reproduced on UI20; the existing meter-aware host checks all seven persistent controls successfully. Retain this failure and the independent negative controls.

The [UI21 report](../measurements/refinement-v9-2026-12-15/gain-ui21/REPORT.md) retains commands, source locks, native/sanitized hosts and dedicated Gain-state checks. These tests include actual UI20 states and an unfused-mapping supplement. Legacy binaries remain independent state/negative controls, not current-core audio oracles. Build outputs, licensed reference binaries and raw WAVs stay local; tracked manifests retain their hashes. Frozen reports can contain absolute staging paths.

The verified local SDK archive is `fatstack-0.2.21-mpc.zip`, SHA256 `5914e1447ed1f32d1872678c65f731e8c2c84ab0b376821e05d68532226b5eee`. Its 39 members match the validated build and package-only documentation. The archive is local, not a binary release. The SDK folder name is `FreqHeads - VST - Fatstack`; MPC OS 3.10.1+ and Enable Enhancements/External Plugin Support are required. No installation, restart or catalog publication is part of this checkpoint.
