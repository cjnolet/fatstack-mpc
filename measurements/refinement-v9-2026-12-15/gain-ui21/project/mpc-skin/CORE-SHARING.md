# Shared raw 0.2.8 core for local MPC 0.2.20

Canonical source is `../plugins/Fatstack/src/Fatstack.cpp`, SHA256 `3f53c1836f6db809ad06b54a6d879a044a6ec0235cca815382773bee091ae3e1`. The root source and desktop adapters are copied exactly from accepted committed checkpoint 4d2bcb2 and its frozen unity-candidate source snapshot.

The unchanged root `sync_core.py` materializes the self-contained `plugins/Fatstack/src/FatstackCore.h`, math helper, third-party notices and `CORE-SYNC.json`. Its only processor adaptations rename Fatstack/class constructor to FatstackCore, suppress the raw entry point, and raise the internal processing-rate cap from 384 kHz to 3.072 MHz for 8x oversampling. The generated core retains Fatstack/FreqHeads metadata. Never replace it with UI19's historical raw206 header.

The wrapper exposes 17 stable parameters, defaults to 4x, reports32-frame latency and adds real oversampling, Auto Gain, aligned Mix, Output and peak meters. These features change audio relative to the raw four-control processor. Core parity uses1x, Auto Gain Off, Mix100% and explicitly accounts for the wrapper's32-frame latency only in that internal check. Full raw reference accuracy comparisons remain unaligned.

Two contained diagnostic controls use this same generated raw208 header: pre-popup-new-core preserves the old15-parameter UI for popup-audio checks; meter-wake-current-new-core preserves the historical meter-wake bug for negative recovery controls. Historical0.2.3/4/10/13/15/16 binaries remain independent legacy state and negative controls. They do not establish current DSP audio parity.

Native/ARM builds and local integration checks pass. No installed/device artifact is changed.
