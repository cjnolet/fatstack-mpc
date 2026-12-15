# Local Fatstack 0.2.20 integration: validated and packaged

The local MPC 0.2.20 build combines accepted raw DSP 0.2.8 with the complete UI19 interface. Native, ARM32, ARM64, canonical parity, features, Auto Gain, clipping, legacy-state, meter and full native/sanitized popup checks pass. No device installation, upload, catalog publication or Git mutation was performed by this integration.

The SDK archive is `packages/fatstack-0.2.20-mpc.zip`, 22,045,528 bytes, SHA256 `e13d4c98c90fbfb8b51f018644f1f6e754524a88022862156f5f15bceae4559d`. Every archived runtime file, both ARM binaries, all 29 PNGs, TUI/Q-Links, metadata, MIT/BSD notices and install/player documentation were byte-verified. SDK validation reports **0 errors, 0 warnings**. `PACKAGE-VERIFIED.json` retains all entries/hashes.

## Source containment and compatibility

Source was assembled only under `project/`, from committed root 4d2bcb2 and UI19 3ae67c0. The four root raw/desktop versioned files remain exact frozen unity-candidate bytes. Root later advanced to 3f1fe19 with research evidence only; parent owns promotion/Git on that branch.

The MPC wrapper differs from UI19 production source only by version219→220. Its manifest reserves local0.2.20; the generated core is refreshed from raw208 using the unchanged newest root generator. The header retains Fatstack/FreqHeads metadata, class/entry adaptations and the 3.072 MHz oversampling cap. Root DSP, desktop arithmetic, helper and license notices are preserved. All 29 UI PNGs and TUI/Q-Links remain exact UI19 bytes.

All 17 IDs/order, CnFs UID, seven factory programs, Output-preserving program changes, default4x oversampling, Auto Gain Off, Mix100%,32-frame latency, -24..+12 dB Output, meters/clipping and the complete popup worker lifecycle remain. Source-level core parity checks verify IDs; the actual native dump verifies name/vendor/version,17 parameters and displayed defaults (`SDK-PARAMETERS.json`).

`CONTAINMENT-SNAPSHOT.json` and additive freezes precede their builds/tests. Production code/assets never changed after the original lock. Two test fixtures were corrected additively; all original sources, commands, failures and debugger logs remain. Status documentation was updated only after checks passed. `PROMOTION-PATHS.json` distinguishes exact UI imports, current-root files to preserve and documentation merges.

## Verification

- 2,293,095 canonical/wrapper samples agree exactly after the declared internal32-frame delay; mono/stereo,44.1/48/96/192/384kHz, variable blocks, off-grid changes, resets and in-place processing pass.
- 8x internal rates through3.072MHz,84 Output cases,36 aligned dry-path cases,54 Auto Gain comparisons and42 signed/adjacent-float/stereo clipping cases pass.
- Native and sanitized meter hosts each pass54 idle/stopped/resume recoveries and **11,624,580 exact same-core audio samples**. Preset/legacy-state hosts and all intended negative controls pass.
- Native and sanitized full menu suites each pass both no-idle cache modes, choices/reselections, Mix drag/400ms settling, mutual exclusion, reopen/state/program/multiple-instance tests, worker joins, actual legacy0.2.13/15/16 compatibility and **379,696 exact same-core audio samples** over24 cases.
- The meter-aware SDK simulator passes its full checks; the eight named monitor outputs and two transient popup flags are exempted from persistent-control roundtrip, while all seven user controls retain their checks.

These are internal FATSTACK integration checks. They do not establish reference-plugin identity, MPC CPU, new hardware touch behavior or Gen1 performance. Exact0.2.20 has not been installed. Historical0.2.18 interface confirmation remains separate.

## Preserved fixture failures and fixes

The initial meter audio control combined an old11-parameter/0dB-meter wrapper and Clang contraction flags with a new core, while production used the SDK build. It failed exact audio equality. The passing control copies the current wrapper and disables only idle meter recovery; both audio controls use the same SDK native build path. Sanitizer pairs use identical compiler flags. The original control and failed result remain unchanged; no equality tolerance was relaxed.

The initial sanitized menu host and its visibility-aligned retry aborted while entering actual legacy0.2.15. Persistent flushed diagnostics showed all current popup/lifecycle and same-core audio checks had already passed. LLDB's caller trace locates ASan's fault in `GetGlobalsForAddress` at an unmapped global descriptor while `wrap___bzero` intercepts the newly loaded historical Tables constructor. Instrumented legacy13/audio DSOs had been unloaded. Visibility alone did not resolve it.

The final fixture retains DSO mappings until process exit **only under ASan**, preventing stale sanitizer descriptors/shadow ranges from being reused by later historical images. Every effect still closes and joins workers; native builds keep the original `dlclose` coverage. Global ASan checks remain fully enabled; `report_globals=0` was not used. The complete suite, including all actual legacy-library loading, passed after this fixture-lifetime fix. It is not a reduced test or production change. LLDB launch failures and all failed attempts remain retained.

The original repository's eight unstaged files remain byte-identical to the initial audit: nine selective Corey Nolet→FreqHeads line substitutions, with unrelated author/credit text preserved. No ownership is inferred; UI19 notes explicitly describe isolation from the concurrent branding task. `ORIGINAL-BRANDING-CHECK.json` records hashes. The original files were not staged, reset or written.

## Handoff

Copy only the exact promotion list after parent audit. Source/evidence manifests exclude binaries, ZIPs, audio, arrays, debug bundles, caches and symlinks; approved pre-test PNG assets are included. The local ZIP and compiled binaries remain represented by their hashes. No additional build/repeat or deployment is needed for this handoff. Future reference matching remains separate research; broad sample identity has not been achieved.
