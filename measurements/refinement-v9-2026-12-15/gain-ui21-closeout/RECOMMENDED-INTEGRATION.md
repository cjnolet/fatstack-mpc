# Recommended replacement for mpc-skin/INTEGRATION.md

## Local MPC 0.2.21 integration

This local source combines raw DSP 0.2.9 (info version 209) with the current
17-parameter MPC wrapper 0.2.21 (info version 221). Gain now spans −36 to
+36 dB and passes its normalized value directly to the core during reset
and processing. Output remains −24 to +12 dB after Auto Gain/Mix.

The approved main-control order is Gain/Fatness/Color; Q-Links 13–16 map to
Gain/Fatness/Color/Output, indices 3/1/2/0. Parameter IDs/order and CnFs identity
are unchanged. The MPC Sample Knob FX mapping remains Fatness/Color/Gain with
SHIFT Output/Auto Gain/Mix. The approved layout is preserved from commit
07839e23e3720a9cfef8b4f24d22d90377c93a11. Defaults remain 4x oversampling,
Auto Gain Off, Mix 100%, with 32-frame latency and Output-preserving factory
programs. The shared Gain helper is copied byte-for-byte by sync_core.py.

The wrapper's bounded MPCP v2 observer recognizes exact old 48 dB Gain mappings
(fused or unfused) only when neither new 72 dB mapping matches. After successful
SDK loading it restores the saved plain Gain through the shared inverse before
UI refresh. The last duplicate Gain record controls eligibility; malformed
observer input adds no repair and preserves existing SDK partial-load behavior.
V1 loading is unchanged. Tested old v1/v2 values remain within 2e−5 dB; all
13,336 sampled new-v2 normalized words are retained exactly. The raw SDK
prototype's loader limitation remains documented separately. External normalized
automation rescales with the wider range, so old projects are not promised
sample-identical recall.

Native/ARM32/ARM64 builds and the validator pass (0 errors/warnings). Canonical
wrapper parity has zero error over 2,293,095 samples with only the known wrapper
delay accounted for. Native/sanitized feature, state, preset, meter, popup and
negative-control suites pass. The established UI-aware SDK host passes all
19 checks; generic-host live-meter state failures reproduce on UI20 and remain
preserved. These are local implementation checks; reference sonic identity and
hardware performance are not established by this integration.

The verified local archive is fatstack-0.2.21-mpc.zip, SHA256
5914e1447ed1f32d1872678c65f731e8c2c84ab0b376821e05d68532226b5eee.
All 39 members match the tested build and package documentation. No UI21
installation, restart, catalog publication or hardware validation occurred.
Requires MPC OS 3.10.1+ with Enable Enhancements and External Plugin Support.

Evidence: ../measurements/refinement-v9-2026-12-15/gain-ui21/REPORT.md,
PROMOTION-PATHS.json, CHECKPOINT-MANIFEST.json and PACKAGE-VERIFIED.json.
Retain the older UI20 integration and installed-device records as history.

## Minimal updates elsewhere

- README.md, docs/BUILD.md and mpc-skin/README.md: call this local MPC 0.2.21
  with raw 0.2.9; preserve separate H2 desktop wording and pending hardware status.
- docs/USER_GUIDE.md: change Gain to wet-path input Gain −36…+36 dB; state the
  Gain/Fatness/Color visual and Q-Link order, stable IDs and normalized-automation
  limitation. Keep Output −24…+12 and all defaults unchanged.
- mpc-skin/CORE-SHARING.md: update raw209/generated-core hashes, helper copying
  and normalized Gain forwarding. Its three DSP text transformations remain
  class/constructor rename, entry suppression and internal rate cap only.
- mpc-skin/UI-LAYOUT.md: update main order and Q-Links; caption tiles preserve
  original pixels, all 28 other skin PNGs are unchanged, and preview −5 dB uses
  31/72. Preserve legacy section provenance.
- mpc-skin/INTEGRATION.json: move the previous current_local_integration object
  intact into historical_local_integrations, then use the suggested replacement
  object. Leave historical top-level installed/device fields unchanged. Do not
  attribute uncommitted sources to the old raw208 commit; exact source hashes
  identify the new code until an appropriate source commit is recorded.
