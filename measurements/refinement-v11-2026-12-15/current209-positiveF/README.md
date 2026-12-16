# Prepared current209 positive-F visibility replay

This is a provenance replay of the nine existing v8 precision witnesses, not
a DSP candidate, retune or new reference recording. Canonical raw209 source
SHA-256 is094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b.
The existing H2 native library and bridge are reused unchanged for the baseline.
Canonical source is read from the active fatstack-scalar-028 worktree and the
identical pinned native209-build/model.cpp. The staging directory's top-level
plugin source is an older207 snapshot and is not used to build this replay.
The initial preparation stopped on that path mismatch before copying or
compiling anything; PREPARATION-ATTEMPT1.json retains the failure.

Mapping is fixed at public reference Fatness0/1, Color0, Gain normalized.5
(0dB). Own normalized order is Output/Fatness/Color/Gain:
`[.8, Fatness, 0, .5]`. Own Output.8 decodes through its established exact0dB
anchor. Gain.5 decodes as `fma(72,.5,-36)=0`, then the existing H2 Gain inverse
returns.5. The F0→100 event changes only Fatness at frame24000; original64-frame
calls,96kHz,96017frames and zero warmup are retained. Source207's older Gain
range is not copied over current209. Saved reference manifests are pinned and
checked against the exact public timeline before source freeze.

The conflicting frames24011/24027 occur inside host calls. To preserve those
calls, a private source snapshot adds marked, read-only copies of already
computed locals after reduction. Stripping the marked source block reconstructs
canonical source byte-for-byte. Marked bridge globals/signature/initialization/
cleanup strip back to the original H2 bridge byte-for-byte. No arithmetic,
parameter syncing, loop bound, DSP state update or process call is changed.
The uninstrumented/instrumented complete outputs must agree before interpreting
any trace. Logging effects on optimization are guarded by that byte comparison.

After the source/toolchain/input/reference/control freeze, the parent permits
compilation only. Do not load either library or produce own audio until a
ROOT-GO.json binds both SOURCE-FROZEN-BEFORE-BUILD.json and
COMPILED-BEFORE-OUTPUT.json and explicitly lists the allowed stages. The parent
is reviewing the mapping. Preparation/compilation do not create a GO receipt.

Proposed gated capture order is `runner.py baseline`, then `runner.py trace`.
The first freshly captures all nine complete uninstrumented current209 outputs
from the pinned existing native library and freezes them. The second captures
all nine instrumented outputs/traces, requiring complete word equality with
those current209 baselines. On any mismatch it preserves the failed recording
and stops without trace interpretation or reference inference.

All original888 query frames per case are retained, including24011/24027.
Per-frame traces include E, detector level, threshold, applied reduction,
raw makeup, Input/Output gain, actual unity branch, compressor awake and
activation. Only owned states are exposed. They are not observed private
reference states. Original reference R intervals and old207 failures remain
unchanged; current209 must not inherit old E/T silently.

The exact inverse assumptions for later gated work are recorded in
PROTOCOL.json: complete float-X preimages of F0's `Q(Q(Q(X*B)*L)*C)`, followed
by all float-R preimages of `Q(Q(Q(Q(X*R)*D)*L)*C)` using the saved/current
public makeup D, without a gain-lattice restriction or final-round-only
shortcut. All three witness unions are intersected. Own source R containment,
common E/T/R across witnesses, makeup/parameter/headroom/sign/activity guards
must pass before interpreting the saved reference. A later inverse executor
must be frozen and receive root authorization before it runs.

No actual plugin, MPC, UI, Git, installation, reference binary or network action
is part of this replay. Complete original-position raw stereo metrics retain
all frames and remain the audio accuracy criterion. This is identification,
not independent validation or a claim of sonic identity.
