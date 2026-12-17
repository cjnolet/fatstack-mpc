# Fixed prefix-duration public measurement — source preparation

Root selected exactly eight44100Hz/block128 prefix lengths:
0,256,8192,32768,44032,44288,65536,353024. There are no pilots, extra levels,
new DSP graphs or adaptive prefix choices. This supersedes the earlier one-arm
design in `gain-wake-proposal/`; that earlier proposal remains preserved.

Each prefix/repeat runs in a **fresh process with exactly two cases in order**:
`original`, then `fatness_color_held` (Gain-onlyF0C0). These are the first two
V19 factorial cases, preserving their original initial requests, all eleven
nonempty event objects, insertion/setter order and every normalizedFloat32
word. The process uses one prefix-specific folder containing only `probe.wav`,
and its prefix-specific two-case plan. Native loads one existing library and
calls the unchanged fresh-DSP bridge twice in the same order. Public actual/
reference host calls receive the two-case plan in one process. RepeatsA/B give
32complete outputs per role and16complete referenceA/B pairs.

Input source preparation has read only the opaque old input path/hash and
metadata. **No input exists from this packet yet.** After a separate inputs GO,
each new complete Float32 stereo input will contain P literalpositivezero
frames followed by all original frames `[353024:639674]`, a286650-frame suffix
including every later event/material/tail. The353024control is copied with exact
original container bytes as well as exact PCM. Other inputs have only the
literal prefix replacement. All event frames shift by P−353024; relative cuts
remain1/31/63/64/65/16317/40131/76293/124803/192717/229761. Multiples256 preserve
the owned callback128/subchunk64/global32 phase; this proves no private clock.

The earlier source/numerical/native/actual/reference metadata and artifact/
Python maps are reused by exactpath+SHA; their inventories are not duplicated.
`REFERENCES.json` separately binds the source plans, old role/repeat/arm cache
paths from the closed passing receipts, and the original input's opaque hash.
No cache/input PCM or executable was opened or hashed during preparation.
No compiler or model is added. Raw209/native bridge/artifacts remain accepted
`094ab6ad…`/`cb6e6377…` bytes under their inherited bindings.

## Separate execution gates

Preparation writes sources, exact metadata plans, source-only checks and a
preparation receipt. It grants no freeze or execution. Root's source-only
`ROOT-SOURCE-GO.json` must bind this preparation hash, passing independent review
and that review's exactpath+SHA. `common.py freeze` checks source/metadata and
the pinned Python environment, then writes `SOURCE-FROZEN.json`; it does not
create inputs, load a library or run a host.

Every subsequent command requires its own `ROOT-GO-STAGE.json` with exact
stage, `authorized:true`, sourcefreezeSHA, the same independent review object,
and ordered hashes of all earlier passing stage receipts:

1. `synthetic`: only source/metadata and synthetic arrays; no real input/cache,
   DSP or host. Tests cover signedzero, raw denominator/ties/witnesses, undefined
   dB, nonfinite rejection, setter order, full suffix/positivezero construction,
   all24plans, all11cuts for every prefix and32/16population counts.
2. `inputs`: requires synthetic. Verify old input hash and finite exactshape;
   construct eight new files with literal suffix checks. Persist a distinct
   `INPUT-BYTES-LOCK.json` and exact input inventory, bound by `RECEIPT-inputs`.
   The sourcefreeze never pretends future input hashes already exist.
3. `native`: requires both prior receipts. Freeze all32unchanged H0 predictions.
   The353024original+Gain-only cases match their old same-repeat native caches
   in every complete Float32 word. NativeA/B comparisons also remain exact.
4. `actual`: requires all earlier receipts. All32complete actual/native pairs
   must be word-exact. Both353024cases inA/B also match old actual cache words.
   These are fourfull-record anchor checks per role, not trimmed suffix checks.
5. `reference`: requires every prior stage pass, including all32actual/native
   words, before any reference process. All16referenceA/B pairs must be exact;
   all4mandatory353024cache comparisons have raw max<=1e-9FS. Word/signzero
   counts remain reported even where the numerical old-cache floor passes.
6. `analyze`: requires all reference controls pass. Retain all32new complete
   actual/reference primary scores and original-coordinate windows/events.
   Write immutable primary `RESULTS.json` before a separate complete known-suffix
   diagnostic. No charts, fitted shifts, gain, normalization or correction.

The inherited frozen host's exact source-at-compile provenance remains
unresolved. This reuses its exercised nonempty-event API and mandatory
metadata/cache/native gates; it claims no new empty-event semantics or exact
per-event readback. Initial public readback is checked word-exact; event
metadata records requested values under the inherited host tolerance.

## Failure retention and interpretation

Every native worker creates both exact file-backed NaN-filled Float32 output
buffers before loading the library. Returned/partial buffers and status/exception
metadata are retained before finite/status guards. Logs, command/timeout
receipts, all32outputs and failed checks remain local; there is no automatic
retry, sample replacement, overwrite, relaxed guard or fallback source. A crash
before the unchanged native bridge returns its private temporary output vectors
cannot expose those vectors; preallocated file-backed buffers remain retained.

The numerical scorer retains complete stereo and per-channel words, reference
RMS/peaks, errors, earliest maximum/mismatch witnesses, control context and all
eleven event intervals. Empty P=0prefix windows are explicitly undefined rather
than a fabricated zero score. Full-record RMS varies with inserted-silence
duration and must not be ranked as model improvement. Secondary suffix scores
use only known construction indices, never fitted alignment or replacement of
the primary stream. Fixed20ms/100ms and old live243 witnesses remain labeled
secondary; all channels and the complete suffix are retained.

This tests prefix duration/control history and host lifecycle, not a uniquely
identified private sleep clock. No threshold is estimated from results, no
wake-snap candidate is selected, and no pilot or reset-delay grid follows
automatically. All failed predictions, controls and source attempts remain.
Source preparation changed no V19, production, Git, UI, install or MPC state.
