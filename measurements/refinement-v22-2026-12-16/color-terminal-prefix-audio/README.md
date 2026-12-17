# External prefix-audio necessity test — source preparation only

This is a new five-case public experiment prepared before any new input,
prediction or reference recording. It asks whether nonzero externally supplied
prefix audio is necessary for the measured terminal Color25 path contrast.
The earlier exact-isolation protocol remains FAILED. Its known two-sample
native suffix residual and the later passing observational results are adopted
unchanged by hash. No native late-path equality gate is imposed here.

Five cases run in this exact order, each with fresh A/B processes per role:

1. Original unchanged 624000-frame failing cache case, without events.
2. Existing active-prefix initial C25 case.
3. Existing active-prefix initial C100 descending to C25 at frame 96000.
4. New silent-prefix initial C25 case.
5. New silent-prefix initial C100 descending to C25 at frame 96000.

Every original and active native output must match its complete declared
native cache words before either silent native arm begins. The same six exact
cache checks independently gate the new reference silent arms. No tolerance,
trim, alignment, normalization, duration change, retry or subset rescue exists.
Ten complete native predictions and passing post-runtime receipts must be
frozen before reference acquisition. All five A/B pairs per role must be exact.

Only the external pre-suffix audio changes. Existing original/active input
files are adopted without regeneration. One new shared input is generated only
after the input-stage GO: 864000 stereo Float32 frames of literal positive zero
(every interleaved word 0x00000000), followed by every original 624000 stereo
frame unchanged. Write/read-back checks every prefix and suffix word; both
silent cases share that same 1488000-frame file. Its future hash is not invented
during source preparation. Rate is 96000, block 128, warmup zero, and latency
compensation off. Reported latency must be zero; no measured alignment follows.

All four prefixed arms send the same public Color25 setter at frame 96000,
redundant in initial25 and genuine in descending. Native full-vector events and
reference ID1-only events are inherited exactly. Initial vectors, Fatness100,
Gain-normalized1, Output, callback cuts, suffix start/EOF and fixed windows are
unchanged. Gain is described by its normalized request, without a dB inference.

The prior output-only activity contract applies ONLY to cases 2 and 3. Before
silent captures, every 128-frame block in [0,96000) and [672000,864000), both
active cases and repeats, must exceed pooled stereo absolute output peak
1e-5 FS. Cases 4 and 5 instead have an exact positive-zero INPUT-prefix contract.
Their output need not be zero and no private stage is assumed asleep. Internal
forcing, filters, envelopes, control or lifecycle carryover can still exist.

Analysis requires its own GO and passing input/native/reference receipts and
post-runtime audits. Ten complete raw native/reference pairs remain primary,
each with full stereo, both channels, every unchanged fixed window, peak/RMS,
word witnesses and first numeric differences. Ten within-role A/B pairs, eight
same-prefix Color-path contrasts and eight same-Color-path prefix contrasts
are retained. Full-stream differences include deliberately unequal histories
and are not standalone accuracy improvements.

Four interactions are explicitly DERIVED Float64 diagnostics. For each role
and repeat, da = RN64(desc_active - initial_active) and
ds = RN64(desc_silent - initial_silent), after exact Float32-to-Float64 casts;
the existing metric scores RN64(da - ds), all original coordinates and windows.
Derived 64-bit words are neither original Float32 audio words nor exact rational
cancellation claims. No interaction or native residual is subtracted from any
primary score, used as a private component waveform or turned into an accuracy
acceptance threshold.

A surviving silent-prefix contrast means nonzero externally supplied prefix
audio is unnecessary in this protocol. Its absence means this public contrast
depends on active external prehistory here. Neither outcome identifies private
coefficients, control-only causality, ownership, topology or a replacement
algorithm. No sonic identity or production improvement is claimed.

The small executor reuses immutable admitted source for full actual HEAD,
58 canonical hashes/modes, 2343-file Python/package inventory and expanded host
source/compiled-copy/object/toolchain/native provenance. All adopted data and
source/runtime checks run before and after every stage, including failures.
Native workers use the existing H2 render_schedule library with pinned source,
headers and bridge; no new build or DSP variant exists. Python commands use -B,
and -O/-OO is explicitly forbidden before assertions can be bypassed.

Root must independently review SOURCE-LOCK.json and create FROZEN-BEFORE.json
with source_lock_sha256, protocol_sha256, adoption_sha256 and an
independent_review path/hash. The review must set
all_required_source_controls_pass:true and the same source_lock_sha256.
Each stage GO binds stage, authorized:true, source_lock_sha256,
source_freeze_sha256, protocol_sha256, adoption_sha256 and exact prerequisite
receipt/runtime hashes. Prerequisites: inputs none; native inputs; reference
inputs/native; analysis inputs/native/reference.

Future commands, each requiring its own Root GO:

    python -B acquire.py inputs
    python -B acquire.py native
    python -B acquire.py reference
    python -B analyze.py

No input generation, prepared-executor import/execution, PCM/binary read, DSP,
model, capture, render, build, Git/product change, push, reserved-data access,
device operation, source freeze or GO occurred during this preparation.
