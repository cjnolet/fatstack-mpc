# Prospective fresh validation — inputs and protocol only

Six new stereo input WAVs and72 complete conditions per role were prepared from
Root's fixed design before any candidate audio. No model, host, plugin, compiler,
candidate evaluation or reference recording ran here. This is separate from the
known930-record benchmark and the already measured V16 pulse probe. Reserved
C.067 and32 off-grid data were not read.

The design fixes44.1/48/96 kHz, block127, Colors
`0,.09375,.1875,.34375,.6875,.9375`, Fatness `0,.6875`, Gain0 dB, and cold/silent-first
histories. Each rate/history has one exact input shared by all12 parameter cases.
Cold input begins at frame17; silent-first begins at rounded.837 seconds plus17
frames. Body length is rounded2.4375 seconds, followed by1.2 seconds of literal
positive-zero tail. Seconds convert to frames with `floor(Fs*seconds+0.5)`.
Within each rate the two histories have identical body/tail words.

The input-only generator uses explicit PCG64/SeedSequence `[160216,rate]` streams:
48 logarithmic tones, bandlimited noise and a chirp span25 Hz–17 kHz, with fixed
stereo phases, an amplitude envelope and eight decaying transients. A single
input-only scale sets peak0.18 FS before the first stereo sample is replaced by
the fixed Float pulse `(0.1,-0.073)`. The actual stored Float32 peak is retained
in the manifest. Transients and the first pulse are not claimed strictly
bandlimited. There is no output normalization.

Color is requested0 at onset+0.91 seconds, then restored to its initial value at
onset+1.12 seconds. Color-zero no-op events remain present and split callbacks.
Native schedules and both actual-plugin plans use the same event frames and
original public parameter encoding. Every full recording will retain the entire
prefix, onset, body, events and tail at its original level and position.

The prospective acceptance rules compare H1/reference with the same fresh
H2/reference baseline: no lost whole-record1e-6 peak pass; each peak/RMS error
increase at most1e-6 FS; strictly smaller overall mean complete RMS; and each of
the13 marginal rate/history/Color/Fatness group means at most baseline+1e-9 FS.
Every strict regression, including changes within those allowances, is retained.
Threshold counts are not percentages of sonic similarity. The complete fixed
rules and metric scopes are in [PROTOCOL.json](PROTOCOL.json).

Latency diagnostics retain the first exact nonzero output word, prefix counts
and amplitude, onset at the fixed1e-12 FS significance threshold, and peak offset
separately. The known first input pulse supplies the time reference. Tiny prefix
floors are not called transport delay; unexpected significant offsets are
flagged for investigation. No output alignment, fitted gain, fitted shift,
padding, trimming, sample correction or latency compensation is permitted.

All output stages remain blocked until the same H1 source and native binary
pass the entire930-record benchmark and the separate known local8 tests, followed
by a Root freeze and stage GO. If those fail, this set stays unexecuted. The H1
source is fixed to`0987871d4e063ea1161576e9294b57bf117b24c75259e1dd39632805569eeb19`;
its future native binary must retain the successful broad/local SHA. Root must
also bind an isolated actual-H1 VST3 build from exactly that source, its shared
mapping/header provenance, and its bundle/executable hashes. No installation is
authorized. Both H2 and H1 must independently achieve all72 native/actual full
word-parity passes before reference outputs are permitted.

The reference/H2 host, bundle, native and source pins are retained in
[ARTIFACT-LOCK.json](ARTIFACT-LOCK.json), alongside prospective H1 provenance
requirements. [INPUT-MANIFEST.json](INPUT-MANIFEST.json), [JOBS.json](JOBS.json),
[RECORDS.json](RECORDS.json), all12 actual plans and
[SOURCE-PREPARATION.json](SOURCE-PREPARATION.json) bind exact inputs and record
bounded candidate-output absence before/after preparation. Their source-input
lock is `INPUTS-PLANS-LOCK.json`. The old source/framework licenses and notices
are preserved under `source-contract/`.

Preparing genuinely new inputs does not itself establish fresh validation,
improvement or identity; measurements would still need the stated prerequisites
and full raw acceptance tests. No production, UI, Git/index, device, build,
installation, restart or publication change was made.
