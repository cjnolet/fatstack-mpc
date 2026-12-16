# Local UI21 Gain integration

The private MPC 0.2.21 candidate builds for native, ARM32 and ARM64 and passes
the local integration and dedicated Gain-state checks. It combines current
UI20 with the approved Gain/Fatness/Color layout, raw209's −36…+36 dB range,
direct normalized Gain forwarding and a local legacy MPCP v2 Gain repair.
No installation, restart, publication, Git mutation or reference render occurs
in this work. These checks establish implementation/state behavior, not sonic
identity with the reference or hardware validation.

## Source and layout containment

Canonical DSP remains byte-identical to the frozen range-only raw209 source:
`094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`.
FloatGainMapping is byte-identical to the separately reviewed helper:
`04ab6e7f012c8677919fbc17dac1b23def030954ed98313dda9c5cd18d37a54c`.
sync_core.py copies it into the self-contained wrapper and hashes it alongside
the generated core/math/notices. No DSP process arithmetic is changed.

The nine approved staged layout files are read only from the Gain-left
checkout. All nine original input hashes remain unchanged. Only those layout
files are overlaid onto current UI20; no older wrapper/core is imported.
After the frozen tests, root committed those same nine donor bytes as
`07839e23e3720a9cfef8b4f24d22d90377c93a11` on `codex/ui-gain-left`.
DONOR-COMMIT-PROVENANCE.json confirms exact committed/input bytes and a clean
donor checkout. The pretest assembly freeze retains its original earlier HEAD.
The preview's −5 dB Gain position changes from 19/48 to 31/72.
LAYOUT-AUDIT.json verifies every original caption pixel, the complete untouched
background outside three caption tiles, and exact original header/branding.
TUI/Q-Links match the approved side layout exactly. All other 28 skin PNGs are
byte-identical to UI20. The main controls and Q-Links 13–16 read
Gain/Fatness/Color/Output, with all 17 parameter IDs/order unchanged.

The wrapper forwards normalized Gain during both reset and processing. The
state observer reads bounded little-endian MPCP v2 records, recognizes saved
Gain only when it exactly matches an old 48 dB FMA/unfused mapping and neither
new 72 dB mapping, then applies the shared inverse after successful SDK loading
and before the existing UI refresh. Later duplicate Gain records cancel an
earlier repair, including invalid/nonfinite records. Invalid or incomplete
observer parses add no repair; SDK acceptance/partial-application behavior is
preserved. V1 keeps the existing plain-value path. No global SDK change occurs.

## Validation

- Native/ARM32/ARM64 builds pass. The SDK validator reports 0 errors and
  0 warnings; permanent CnFs identity and MPC Sample mappings are retained.
- Canonical/wrapper parity passes 2,293,095 sample checks at five rates,
  mono/stereo, variable blocks, resets, in-place/separate buffers, ±36 dB and
  off-grid normalized Gain neighbors. Maximum difference is exactly zero,
  accounting only for the known 32-frame wrapper delay in this internal test.
- ASan/UBSan feature, Auto Gain, clipping and skin checks pass. Native and
  sanitized preset/cached-UI, meter recovery, complete popup lifecycle,
  historical-state loading and independent negative controls pass.
- The existing meter-aware SDK host passes 19 checks with 0 warnings/failures.
  It checks all seven persistent controls. Its narrowly named exemptions are
  the eight non-automatable monitor outputs and two transient popup controls.
- Dedicated state checks pass natively and under
  ASan/UBSan/float-cast-overflow: 101,238 checks each; 541 actual UI20→UI21 v1
  states, 541 v2 states, 13,336 sampled new-v2 normalized words retained exactly,
  and 45 malformed/adversarial cases including duplicate IDs and UI-refresh
  ordering. Native maximum old plain-Gain error is 2.86102295e-6 dB for v1 and
  1.90734863e-6 dB for v2; sanitizer maxima are 4.76837158e-6/3.81469727e-6 dB.
  All remain below the declared 2e-5 dB gate. Separate explicit unfused-only
  controls are recorded as a supplement to the frozen primary suite.
  That supplement passes another 3,788 checks per native/sanitized run:
  541 constructed old-unfused v2 states, with 538 old-only repairs and three
  old/new overlaps correctly retained.

SOURCE-FROZEN-BEFORE.json precedes builds/audio. ASSEMBLY.json and
CONTINUATION-FROZEN-BEFORE.json pin inputs and the unchanged continuation.
RESULTS.json, core-checks/, plugin-hosts/, menu-checks/ and state-tests/ retain
complete results, source hashes, commands and negative controls.

## Preserved failures and limits

The unmodified generic SDK host fails four meter-value equalities after it
renders following state load. The same four failures reproduce on unchanged
UI20. FAILURE.json and both logs are retained; no product change or numerical
tolerance relaxation addresses that generic-host assumption. The established
meter-aware host and dedicated state tests retain persistent-control checks.
The first dedicated-host compile timed out before test execution; that attempt
is preserved separately from the successful run.

The earlier raw209 prototype's near-zero SDK v2 migration failure remains in
the separate gain-state-checks study. Its global SDK loader is untouched.
The UI21 localized repair passes the same declared dB threshold on the tested
valid old states. Corrupted states retain existing SDK behavior and are not
promised repaired. External normalized automation rescales with the expanded
range. State compatibility is bounded float accuracy, not sample-identical
recall of all old projects.

The prototype project's desktop adapter is a range-only source copy. Root owns
the separately validated H2 desktop adapter; promotion must preserve it rather
than copy this contained prototype desktop directory over it. Other inherited
UI20 documentation retains its historical checkpoint wording; CANDIDATE-UI21.md
states this candidate's changes and scope. Build directories, libraries,
executables, caches and host WAVs remain local.

## Local package

The local SDK ZIP is `packages/fatstack-0.2.21-mpc.zip`, SHA256
`5914e1447ed1f32d1872678c65f731e8c2c84ab0b376821e05d68532226b5eee`.
All 39 members are byte-verified against the validated build, SDK install
instructions and a current UI21 package-only README. A read-only build view
allows the historical frozen project documentation to remain intact. No
runtime/source bytes are altered to package it. PACKAGE-FROZEN-BEFORE.json
and PACKAGE-VERIFIED.json retain the command, members, hashes and limitations.
