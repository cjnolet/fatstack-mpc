# LEFT polarity and matched zero — source preparation only

This public whole-plugin observation tests complete positive, negative and
zero LEFT responses at actual Gain **0 dB**, Fatness 0%, and Color 0/25/100%.
Gain is normalized **0.5** under the current −36…+36 dB law. The actual H2
Output is its existing 0 dB anchor (normalized 0.8). No DSP is changed.

At 96 kHz/block128, each file has exactly 192,000 conditioning frames with
literal +0 LEFT, 192,000 stimulus frames, and 96,037 tail frames with +0 LEFT.
RIGHT is the same exact ±1/64 square with 96-frame half-period throughout.
LEFT uses a declared new signed dyadic xorshift sequence at at most 1/64 FS;
the negative active section is its exact sign-bit inversion. The first
stimulus sample is ±1/64 at frame192000. Conditioning lasts two seconds; this
does **not** establish a stationary endpoint or a literal zero private state.

Three shared input files × three Colors × two repeats make 18 complete files
per native/actual/reference role. Every one of the18 files gets a fresh
process with exactlyone plan case and one input file, plus a fresh DSP/plugin. All initial settings, order, 128-frame callbacks and
partial EOF callback are fixed; there is no automation or warmup rendering.

Only technical controls block acquisition: exact source/runtime/metadata/input
checks, complete finite formats and A/B word repeatability, then all18 actual
H2/native complete word comparisons before reference. Nonzero zero-LEFT traces,
RIGHT changes, headroom/activity, early onsets and reported latency changes are
retained observations. They are never discarded to protect a symmetry claim.
The exact nonzero/word onsets and fixed inherited 1e-12 FS significance crossings
are both reported. RIGHT can make the combined raw onset frame0; LEFT input
onset remains192000. No fitted lag or latency compensation is applied.

Primary scores compare every original stereo sample to its matching reference,
plus channels and fixed conditioning/stimulus/tail windows. Complete Float64
secondary arrays retain S=positive+negative, Z=2×zero and E=S−Z in that explicit
operation order. Only LEFT is an input polarity contrast. RIGHT is unchanged,
so its S is not an oddness test. No secondary contrast modifies a raw score.

An even response or cancellation by the matched zero is a descriptive public
constraint, not a recovered denormal policy, private coefficient, topology or
unique forcing process. A null leaves odd quantization, time variation and
other effects open. No result establishes sonic identity or promotes a model.

The bounded prior search is retained in PRIOR-SEARCH.json. The V21 RIGHT
polarity null is not repeated. V6's signed tiny impulses and later sustained
waveforms already preserve zero/even behavior under quarter/eighth Gain; this
different full-waveform/Gain0dB context is not claimed globally unseen or the
first consideration of additive forcing. Reserved inputs remain unopened.

REFERENCES.json adopts the existing legitimate host/native/actual H2 compile
chain as historical evidence. Local environment checks freshly enforce the e5ca
HEAD and all58 canonical source hashes/modes, package files, complete host build
source/object/toolchain pins and exact plugin inventories before and after
each stage. No historical d546 executor or HEAD guard is imported or disabled.
Artifact hashes are adopted from metadata here and checked only after GO.

Root must review SOURCE-LOCK/PROTOCOL, create an independently reviewed
FROZEN-BEFORE.json, then issue separate bound ROOT-GO files for inputs, native,
actual, reference and analysis. Each stage binds all prior receipt/runtime
hashes. Failures and partial buffers are preserved; there is no automatic retry.
Future outer tool calls require 14400000 ms (18×600s workers plus audits). No freeze or GO is created here.

Source preparation used text/metadata/AST/hash work only. No prepared module was
imported, input generated, CSV payload/PCM/array/plugin binary read, model math,
build, render, reference capture, Git write or device action performed.

SUCCESSION.json preserves the original unexecuted draft and the Root review
concern. The successor removes within-process file-position carryover. A fresh
process does not prove that external services or every private state reset.
