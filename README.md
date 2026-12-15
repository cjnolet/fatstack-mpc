# Fatstack

Make your leads bigger, your bass hit harder, and your drums demand attention. Fatstack adds body, punch, and attitude to put your sound front and center.

Fatstack by FreqHeads adds weight, warmth and punch through stereo saturation and peak compression. Shape tone with Fatness and Color, blend with Mix, and manage level with Auto Gain, Output and stereo peak meters. Original code is MIT licensed; third-party notices are retained.

## Local MPC 0.2.20 integration

This isolated source combines the accepted raw 0.2.8 processor with the complete 0.2.19 MPC interface and popup lifecycle. All 17 parameter IDs/order, CnFs UID, default 4x oversampling, Auto Gain Off, Mix 100%, 32-frame latency and Output-preserving factory programs are retained. Raw and desktop source files are exact copies of committed checkpoint 4d2bcb2; the MPC wrapper alone uses local version 0.2.20.

Native/ARM builds and local integration checks pass; the local SDK archive is byte-verified; no local 0.2.20 plugin has been installed or published. The 0.2.18 skin/popup behavior was previously confirmed on MPC XL / OS 3.11.0.12. That hardware result does not validate this new core/interface combination or measure CPU.

![Fatstack interface](mpc-skin/skin-preview.png)

The image is the unchanged offline UI19 asset composition, not a capture of this integration on hardware.

- [MPC controls and local status](mpc-skin/README.md)
- [User guide](docs/USER_GUIDE.md)
- [Build instructions](docs/BUILD.md)
- [Core sharing](mpc-skin/CORE-SHARING.md)
- [Reference matching policy](docs/REFERENCE-MATCHING-POLICY.md)

The raw 0.2.8 checkpoint improves numerical precision; broad Color/automation differences remain. Research history is retained in the parent repository. This branch carries no binary release or catalog publication.

Engineering evidence: [accepted raw0.2.8 validation](measurements/refinement-v8-2026-12-15/UNITY-PROMOTION.md), [Color startup study](measurements/refinement-v8-2026-12-15/high-color-silent-first/REPORT.md), and [UI/core integration](measurements/refinement-v8-2026-12-15/ui20-integration/REPORT.md).
