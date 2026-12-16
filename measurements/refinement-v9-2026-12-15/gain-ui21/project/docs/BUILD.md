# Building the local Fatstack 0.2.20 integration

The root `plugins/Fatstack` and `desktop` directories are exact accepted raw 0.2.8 source. The MPC interface project is `mpc-skin/plugins/Fatstack`, local version 0.2.20. Build and package the latter for MPC hardware.

From this staging project, first run the unchanged core generator and its check:

```sh
python3 mpc-skin/sync_core.py --check
python3 mpc-skin/tests/run_core_checks.py --sdk "$MPC_SDK" --output ../core-checks
python3 "$MPC_SDK/tools/build.py" mpc-skin/plugins/Fatstack
python3 "$MPC_SDK/tools/validate.py" mpc-skin/plugins/Fatstack
```

The parent integration command sheet also builds contained same-new-core baselines and runs native/sanitized preset, meter and no-idle popup hosts. Legacy binaries remain separate state/negative controls; old raw206 audio is not the same-core UI audio oracle. Keep every negative control and source hash.

Native/ARM builds, canonical parity, features, Auto Gain, clipping, legacy-state, meter and native/sanitized popup checks pass. The local SDK archive is verified separately before considering deployment. The SDK folder name is `FreqHeads - VST - Fatstack`; requires MPC OS 3.10.1+ and Enable Enhancements/External Plugin Support. No device operation or publication is authorized by this source preparation. Retain all original frozen release artifacts separately.
