# Gain correction: raw0.2.9 and local MPC0.2.21

The accepted change corrects Gain from −24…+24 to −36…+36 dB and preserves decoded float Gain targets through the desktop parameter interface. The measured range was wrong at equal normalized positions. The raw DSP process arithmetic remains unchanged from raw0.2.8; its only edits are range and version. A shared stateless float inverse replaces the lossy Gain inverse in the desktop adapter. It searches the ordinary inverse and adjacent float neighbors, with no per-setting table, fitted gain or output correction. The original processor identity, parameter IDs/order, VST3 class IDs and FATSTACK XML tag remain intact.

The user requested all measured reference behavior, including supported startup/history effects. No new static-control restriction is imposed. Reference work remains black-box audio/parameter interaction. Primary scores retain complete raw stereo files, including silence, wake, automation and tails, with no normalization, alignment, fitted gain or trimming. Local audio/binary hashes are retained in manifests; licensed reference binaries and rendered audio are not committed.

## Accepted evidence and limits

| Study | Result and scope |
| --- | --- |
| [Range-only audit](gain-audit/REPORT.md) | Original64 actual outputs: worst raw error0.793934→0.0000736713FS; all10 static anchors exact. Original promotion remains **FAIL6/7** because frozen within-output periodic/full-half guards fail identically in reference and candidate. |
| [Initial saved-state checks](gain-state-checks/REPORT.md) | Original blanket2e−5dB gate remains **FAIL** for a near-zero SDK v2 legacy Gain value. Desktop roundtrip error identified; no original result was overwritten. |
| [Parameter inverse](gain-parameter-candidate/ARTIFACT-LOCK.json) | Exhaustive1,065,353,217normalized float words pass, correcting2,912,710ordinary-inverse misses.23nearest-target legacy controls and3nonfinite controls pass. |
| [H2 actual Mac states](gain-parameter-candidate/state-checks/RESULTS.json) | All41own saved plain Gain values exact across five recalls; actual raw208→H2 max1.90735e−6dB. Actual old/new identities independently checked. |
| [Reused known64 selection](gain-inverse-known64/REPORT.md) | Five declared gates pass; quiet automation becomes bitwise reference exact. Four hot errors are unchanged. This is reused selection evidence. |
| [Fresh Gain confirmation](gain-inverse-confirmation/REPORT.md) | All9frozen encoding gates pass;42/42held windows exact,39/42complete live suffixes exact,41/42complete recordings within1e−6FS. **Zero whole recordings bitwise exact.** |
| [Reused actual automation](gain-automation-actual/REPORT.md) |12ARM/Intel outputs exactly match frozen H2 native predictions. Quiet outputs match reference; four distinct hot-reference failures remain. This is reused regression evidence. |
| [MPC UI21 integration](gain-ui21/REPORT.md) | Native/ARM32/ARM64, validator0errors/warnings, extended2,293,095sample parity/max0, native/sanitized feature/state/preset/meter/popup suites pass. Generic SDK host's4volatile-meter state equalities fail as on UI20; retained. |

The sole fresh Gain threshold failure is44.1kHz, Gain+36dB, full input: maximum6.19292259216309e−5FS, RMS1.47799358925921e−6FS. H1 and H2 are byte-identical in that case. All live error lies in the first4096frames; the held window is exact. Tiny reference silence-floor/tail differences also prevent complete-record bitwise identity. All samples remain in primary scores. Broader Color, nonlinear dynamics and startup mismatches remain open. These finite tests do not establish that Gain or the whole plugin is identical for every possible signal, setting and history.

The fresh cohort uses44.1/48/96kHz, seven fixed Gain positions and full/half inputs in separate fresh instances. All84native predictions were locked before168actual renders. H1ARM, H2ARM and H2Intel each equal their native predictions over56,624,372sample values. All63matched-pair/center guards pass. The final criteria were frozen before output; the earlier proposed universal threshold criterion and the original failed64audit are preserved separately. The final gates promote the encoding correction while retaining the known startup failure prominently.

## UI and compatibility reconciliation

The approved donor `07839e23e3720a9cfef8b4f24d22d90377c93a11` contributes only the minimal Gain-left/Fatness-middle/Color-right layout. Q-Links13–16 follow Gain/Fatness/Color/Output. Caption tiles are permuted exactly; all other28runtime PNGs match UI20. The preview's−5dBGain illustration is adapted to31/72. Illustrative Auto Gain On in previews does not change the actual defaultOff.

Local MPC0.2.21 retains17IDs/order, default4x, Auto GainOff, Mix100%, Output−24…+12dB, meters−60…+6dBFS,32-frame latency, clipping/idle recovery, popup worker and Output-preserving factory programs. It forwards normalized Gain directly on reset/process. A bounded local observer repairs only recognized old-range MPCPv2Gain records after successful SDK loading and before UI refresh; duplicate/malformed cases retain documented SDK behavior. No sharedSDKedit occurs. Each native/sanitized Gain-state run passes101,238primary+3,788unfused checks. Old-state dB errors stay below2e−5; new sampled v2 normalized words are exact. **Existing normalized automation rescales with the expanded range.** This is not sample-identical recall of all old projects.

For reference scoring use the raw macOS plugin. Enhanced MPC core parity uses1xOS, Auto GainOff, Mix100%, Output0dB and accounts for32frames only in the internal parity test. Default4x intentionally changes audio. Raw reference scores remain unaligned.

## Source, artifacts and provenance

- Raw209source SHA256: `094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`.
- H2desktop adapter: `6cf6cec2f32e39aac59e4e125699416a0bbf02c18512730a2cf57688b92ad5c0`.
- SharedFloatGainMapping: `04ab6e7f012c8677919fbc17dac1b23def030954ed98313dda9c5cd18d37a54c`.
- Signed universalMac executable: `60dca9648164b7601dc1b03803ab8b590214eafc6c70cbbbcbbd2c8afd071eaa`.
- LocalMPCZIP: `5914e1447ed1f32d1872678c65f731e8c2c84ab0b376821e05d68532226b5eee`;39members verified.

Frozen source snapshots and original failed/preparation attempts are retained without normalization. Each study's original custom manifest schema is preserved. The final checkpoint manifest enumerates only selected source/text/approved image evidence; compiled libraries/hosts, large audio/intermediates, binary state files, caches and build products stay local. H1/H2 source locks and receipts are historical: later reports record validation/promotion, without rewriting the earlier “not yet validated” status. The native H2 bridge has a retained compile receipt and pre-audio artifact/source lock; no separate precompile lock is claimed.

Live source promotion preserves H2desktop; the range-only desktop inside the frozen UI21 assembly is not promoted. The source worktree and donor checkout are preserved. No device installation/restart, binary release or catalog publication is performed in this checkpoint.
