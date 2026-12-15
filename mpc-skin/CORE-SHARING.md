# Canonical core synchronization

The skin's `FatstackCore.h` is generated from the root measured processor by `sync_core.py`. The generator changes only the class/constructor name, suppresses its entry point, and raises the internal processing-rate cap from 384 kHz to 3.072 MHz for the wrapper's 8x engine. Its measured DSP equations and operation order remain intact. The helper header and complete BSD-3-Clause notice are copied verbatim.

From the repository root, using the SDK's Python environment:

```sh
python mpc-skin/sync_core.py
python mpc-skin/sync_core.py --check
python mpc-skin/tests/run_core_checks.py --sdk /absolute/path/to/mpc-plugin-builder-sdk \
  --output /fresh/evidence/directory --tests core_sync core_parity features autogain skin
```

`--check` writes nothing and rejects stale generated code, helper/license changes, or a changed canonical-source fingerprint. `CORE-SYNC.json` records source and generated-file hashes. Future changes belong in the canonical root processor; regenerate the self-contained skin sources and rerun checks before building either package. Generating/checking needs the complete repository; the resulting skin plugin project itself needs no root source at compile or runtime.

`core_parity.cpp` links the unmodified canonical processor through a separate translation unit. At 1x, Auto Gain off, 100% Mix, and plain Output 0 dB, it compares the wrapper sample by sample with the canonical output after the wrapper's declared 32-frame latency. It covers mono/stereo, five sample rates, variable block sizes, off-grid Fatness/Color/Gain changes, reset, and in-place/out-of-place use. High-rate 8x finite-output checks also exercise the expanded internal-rate range. The existing feature suite separately verifies the skin's +10 dB Output trim after Auto Gain/Mix; normalized Output positions are deliberately not shared with the four-control adapter's different range.

This integration preserves the skin's eleven parameter IDs/order, oversampling engines, Auto Gain, Mix, outer Output range, 32-frame latency, approved assets, and meter notifications. The wrapper/preset/UI owner maintains those files independently. New source sharing does not establish a sample-accurate reference match in enhanced modes: oversampling, Auto Gain, and dry/wet mixing intentionally alter the signal path. The internal-rate adaptation does not retime the detector or otherwise change the wrapper's existing physical-time policy.

The initial verification snapshot uses committed skin repair `006ff5e` (package 0.2.4) and canonical raw DSP 0.2.2. Later wrapper/preset updates must rerun these checks with their own source fingerprints before an integrated package is released. No device installation or restart is part of this workflow.

The final local 0.2.6 integration uses the wrapper/preset fixes from `52eb658` and canonical root DSP 0.2.3, SHA-256 `c9f234b0e621c664c11dc7223240d03d2006b8fa0e8242e31ed413c0544c5201`. The wrapper's custom program/state dispatcher remains intact, Auto Gain defaults Off, and the approved skin files remain unchanged. `integration-v026/final-checks/results.json` records the rerun source fingerprints. The legacy Auto Gain test now explicitly enables its `on` instance so its comparison remains meaningful with the new Off default.

The combined 0.2.8 UI integration merges 0d08173 with UI checkpoint 93a7b1b, retaining its generated core/helper/notices and generator unchanged. integration-v028/core-checks/ and plugin-hosts/ record full reruns against the Output-preserving factory loader and approved separate-control assets. That snapshot uses the c9f234b0 source. Its later authorized installation is recorded in integration-v028/deployment.json.

The local 0.2.9 update regenerates the common core from root DSP 0.2.4, SHA-256 `8de1be7ed587027b1a3bdaaaf58b375cc8b8641b9a28ba2f8c24ce0529b8c056`. The 25c14e9/0.2.8 production wrapper changes only its version to 209; all UI files and Output-preserving preset behavior remain intact. Full parity, feature, AGC, preset, meter, sanitizer and skin checks are recorded under integration-v029/. The 0.2.8 archive is preserved, and 0.2.9 was not deployed.

The local 0.2.10 update regenerates the core from frozen root DSP 0.2.5, SHA-256 `6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee`, including measured stage idle behavior. Its wrapper changes only version 209 to 210. All 23 approved assets and preset/Output behavior remain unchanged. Full checks under integration-v0210/ retain exact canonical/wrapper parity over 2,293,095 samples after the known 32-frame delay. Both older archives are preserved; 0.2.10 was not deployed. The original canonical source was not modified during this integration.

The local 0.2.12 integration regenerates the core from frozen root DSP 0.2.6 at `77c791b`, SHA-256 `c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167`. Generated core SHA-256 is `7f22d850643119147db289adc8eeef4f5602421f89d7e5c564e39fe8907fabc9`; helper, notice and generator remain unchanged. The complete 8ba65f2 meter/clip wrapper changes only version 211 to 212, retaining all 15 parameters and 24 approved assets. `integration-v0212/` retains exact canonical parity over 2,293,095 samples, full core/host/sanitizer/build/package checks and a separate same-core audio control for meter recovery. The historical core205 binary remains a recovery negative control, rather than the positive audio control for core206. No canonical root source, original Git index or device was modified by this integration; 0.2.12 was not deployed.

The local 0.2.14 integration preserves the immutable UI13 wrapper from `0469c9d` with only info version 213→214, and regenerates the core from raw DSP 0.2.7, SHA-256 `ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`. Generated core SHA-256 is `3185f2963684f0766f33304c10800187b3cf838667b2c3bc3b79cce0e3baffe5`. All 15 IDs, approved FreqHeads assets, Output −24…+12 dB, meters −60…+6 dBFS and 27px unnumbered guide rows are retained. Current-setting Color targets remain deterministic; no history lookup is introduced. The old Output+12 non-recovery wrapper with the same new core supplies the positive audio control, while historical 0.2.10 remains the recovery negative control. `integration-v0214/` records the complete rerun.
