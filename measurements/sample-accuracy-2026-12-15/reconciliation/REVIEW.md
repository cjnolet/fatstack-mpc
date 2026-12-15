# DSP and MPC skin reconciliation review

This is a read-only audit of the Git/source state observed December 15, 2026. No repository/index changes or device operations were performed by this review. The skin checkout changed during inspection: it initially had uncommitted 0.2.4 repair work, then advanced to `006ff5e`, and then staged the root 0.2.2 changes. Coordinate with its owner before modifying that checkout. No `AGENTS.md` was present in either inspected checkout or their parent directories.

## Git history and documentation

- Root checkpoint: `f40021a` (raw four-control DSP, 0.2.2).
- Requested skin checkpoint: `52d67c9`, with parents `2e26cf1` (skin) and `b33e6d4` (raw DSP 0.2.1).
- Merge base of `52d67c9` and `f40021a`: `b33e6d4`.
- `52d67c9` is not an ancestor of `f40021a`, and does not contain the later Gain refinement.
- The top-level `plugins/Fatstack/src/Fatstack.cpp`, desktop processor, and desktop CMake at `52d67c9` equal `b33e6d4`. Their presence alongside `mpc-skin/` does not integrate their audio algorithms.
- The skin core is the `d9a5050` 0.2.0 implementation, with its class renamed, entry point removed, processing-rate cap raised to 3.072 MHz, and an extra blank line. Its SHA-256 is `9f14f845f16bc24e8719f297a27cdb601541368bbc321262fcd80d12284c989f`.
- New skin repair commit `006ff5e` contains version 0.2.4 and the +10 dB fader/blank-editor repair. A merge of only `52d67c9` omits that repair.

The README edits relative to `b33e6d4` are textually disjoint: root changes the model version/Gain description and distribution path, while the skin branch inserts a separate section. A three-way merge should preserve the new root evidence; the apparent deletions in a direct tree comparison are not instructions to delete the root 0.2.2 measurements. Resolve the remaining semantic inconsistency by describing the current raw core and current skin build independently. The inserted skin section and integration metadata still mention root 0.2.1. Preserve the explicit caveat that the wrapper has not yet incorporated the newer model, until it actually does.

## Audio implementation differences

| Component | Raw 0.2.2 | Skin frozen core/wrapper |
|---|---|---|
| Fatness dynamics | Unboosted linked detector, separately smoothed linear threshold, separately smoothed absolute makeup dB | 34 dB pre-drive plus 5 dB post-makeup, with a fixed threshold |
| Gain | Recovered float dB state, decay FMA and stagnation snap, public fastapprox dB conversion | Double nominal smoothing and interpolated ordinary dB table |
| Color | Recovered float control smoothing and public fastapprox map | Older fitted map and double nominal smoothing |
| Compressor power | Explicit float fastapprox arithmetic | Ordinary-power lookup interpolation |
| dB table boundary | Last interval index clamped | Old out-of-bounds endpoint read remains at `FatstackCore.h:35–41` for tiny negative dB |
| Processing-rate cap | 384 kHz | 3.072 MHz, supporting the wrapper's 8x engine |
| Optional features | Four controls, no added latency | FIR 1x/2x/4x/8x, 32-frame reported latency, Auto Gain, aligned Mix, outer Output trim, four meters |

Copying the newer core unchanged would silently clamp an 8x/96 kHz engine from its actual 768 kHz processing rate to 384 kHz. The shared implementation must distinguish the validated host rate from the higher internal processing rate. The old skin table boundary defect is also a concrete reason to retire the duplicate implementation rather than preserve it as the live core.

The wrapper defaults to 4x, Auto Gain on, and 100% Mix. These settings intentionally change the reference response. A direct fidelity check of the wrapper should use 1x, Auto Gain off, 100% Mix, zero Output, and explicitly account for its known 32-frame latency. The raw reference-comparison suite should continue to measure the core without wrapper compensation.

## Parameter and state compatibility

The inspected skin implementation has **11 parameters**, not 16. It has 16 physical Q-Link assignments. Both its source and compiled-host regression explicitly require 11 parameters.

| Indices | Stable IDs | Contract |
|---|---|---|
| 0–3 | `output`, `fatness`, `color`, `gain` | Preserve order and IDs in both adapters |
| 4–6 | `oversampling`, `auto_gain`, `mix` | Preserve skin choice ordering, defaults, and persistence |
| 7–10 | `meter_in_l`, `meter_in_r`, `meter_out_l`, `meter_out_r` | Keep volatile and non-automatable; retain 30 Hz host notifications |

Preserve UID `CnFs` and the existing raw four-parameter interface. The skin adapter keeps all existing 11 parameters. If another active branch introduces more controls, retain its exact appended IDs/order rather than renumbering the existing ones. Do not treat physical Q-Link count as a parameter count.

The 0.2.4 skin extends Output from -24..+6 dB to -24..+10 dB. Its saved plain-value chunks preserve dB settings, as the repair's prior-binary test documents. Normalized automation necessarily changes its meaning: 0.8 maps to 0 dB in the old/root range and +3.2 dB in the expanded skin range. Keep the raw adapter's range unchanged and describe this skin distinction accurately. Matching IDs alone cannot preserve both normalized mappings.

Existing four-control projects loaded into the skin wrapper also acquire its added-control defaults. Validate that behavior explicitly; identical UID and parameter prefixes do not establish identical audio. Both variants use the same MPC folder/identity, so they are alternate builds of one installed identity, not independently installable effects without a deliberate product-identity decision.

## Safe source sharing

1. Commit/snapshot the current skin owner's repair before reconciling history; use an isolated integration checkout. Preserve the old binaries, state chunks, and core hash as regression fixtures.
2. Extract the final raw implementation mechanically into one canonical `FatstackCore.h`, alongside `FastApproxMath.h`, without changing arithmetic. Keep root `Fatstack.cpp` as the four-control entry shim so existing desktop/native tools continue to include it. Preserve global float contraction policy and explicit FMA ordering.
3. Make the skin feature wrapper consume that canonical class through its build preparation. Materialize the canonical header/helper into the isolated SDK build target, with recorded hashes; do not keep an independently editable second core as the live source. Carry `Content/THIRD_PARTY_NOTICES.txt` into the skin project/package as well.
4. Retain the wrapper's FIR engines, preallocation, 512-frame crossfade, dry delay, Auto Gain, Mix, outer Output trim, and meter implementation. The inner core Output remains zero dB; only the outer adapter owns the skin's trim/range.
5. Provide an explicit internal-rate preparation path up to 3.072 MHz for validated 8x operation while retaining the raw adapter's current host-rate validation. Do not silently change detector time scaling as part of extraction: first measure physical attack/release and smoothing across factors, then make any oversampling-time-policy change a separate, evidenced DSP change.
6. Record the exact common core/helper hash in both build snapshots. Update integration documentation only after both adapters have been built and the wrapper has passed refreshed audio/state tests.

## Checks needed after integrating the shared core

- Raw core before/after extraction: identical input, parameter automation, reset/chunk boundaries, and all current sample-rate cases; require bit-identical output when extraction is the only change. Run the existing sanitizer/alias test with complete canonical-header fingerprints.
- Skin 1x/Auto Gain off/Mix 100/Output 0: compare with the same canonical raw core after the declared 32-frame delay, including cold activation and non-block-aligned control steps. This verifies the adapter adds only its documented delay in this configuration.
- Keep the existing 36 rate/block/mode dry-path tests, 72 Output combinations, seven-control state restoration, previous-version plain-dB state migration, four meter notifications, editable oversampling choices, live mode transitions, stereo isolation, and in-place tests. Add identical-input in-place versus out-of-place equality where current feature tests only require finite output.
- Exercise 8x above the old raw cap: 96/192/384 kHz host rates imply 0.768/1.536/3.072 MHz processing rates. Verify actual rate use, finite coefficients/output, latency, and no allocation during processing/transitions. Evaluate detector/smoother physical timing across factors separately.
- Re-run alias suppression across multiple tones/noise levels and every oversampling factor; the existing 19 kHz/third-harmonic check establishes only one case. Re-measure Auto Gain on tones, broadband noise, percussion, silence/re-entry, and gain changes because the new core changes its input statistics.
- Rebuild native/ARM32/ARM64 plus package validation and license/resource checks. Run the meter-aware compiled host, not only direct class tests. Measure CPU on actual MPC before making hardware-performance claims.
- Re-run strict custom-component handle and skin/layout regressions. The prior 0.2.3 build passed local checks but rendered a blank editor on hardware; the 0.2.4 repair's actual screen/touch confirmation remains distinct from local validation.

History reconciliation and this plan do not authorize deployment or imply that the combined audio is already sample accurate against the reference.
