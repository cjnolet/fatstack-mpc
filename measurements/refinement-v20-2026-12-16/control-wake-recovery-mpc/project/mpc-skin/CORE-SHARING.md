# Shared raw 0.2.9 core for local MPC 0.2.21

Canonical source is `../plugins/Fatstack/src/Fatstack.cpp`, SHA256 `094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`. Relative to accepted raw 0.2.8 it changes Gain range to −36…+36 dB and version only. The separately validated H2 desktop adapter preserves float Gain targets with FloatGainMapping; its source is not the range-only adapter contained in the historical UI21 assembly.

`sync_core.py` materializes the self-contained `plugins/Fatstack/src/FatstackCore.h`, math helper, FloatGainMapping, third-party notices and `CORE-SYNC.json`. Processor adaptations remain the class/constructor rename to FatstackCore, suppression of the raw entry point and internal rate cap from 384 kHz to 3.072 MHz for 8x oversampling. FloatGainMapping is copied byte for byte, SHA256 `04ab6e7f012c8677919fbc17dac1b23def030954ed98313dda9c5cd18d37a54c`. No per-setting table, fitted audio gain or sample correction is added.

The wrapper exposes 17 stable parameters, defaults to 4x, reports 32-frame latency and adds oversampling, Auto Gain, aligned Mix, Output and peak meters. It forwards normalized Gain during reset and processing. A local bounded observer repairs recognized old-range MPCP v2 Gain values before UI refresh; global SDK loading remains unchanged.

These features change audio relative to the raw four-control processor. Internal parity uses 1x, Auto Gain Off, Mix 100%, Output 0 dB and accounts for the known 32-frame delay. Full raw reference accuracy scores remain unaligned and retain startup/tails. Neither internal parity nor the raw Gain cohort establishes whole-plugin sonic identity.

Two contained diagnostic controls in the UI21 evidence use this generated raw209 header: pre-popup-new-core for popup audio checks and meter-wake-current-new-core for recovery negative controls. Historical binaries remain separate state/negative controls. Native/ARM builds and local integration checks pass; no installed artifact is changed. See [the source integration report](../measurements/refinement-v9-2026-12-15/gain-ui21/REPORT.md).
