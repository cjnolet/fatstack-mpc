# Fixed all-pair Color notification analysis

Root explicitly authorized freezing and executing this separate analysis after
all native24/reference24 acquisition controls and the exact old-tiny-history
reproduction guard passed. No change to the acquisition packet or DSP is made.

Primary: all12 reference Color-no-op minus original pairs, every complete stereo
sample and each channel, and all four CASES intervals (pre_event, post_event,
probe, extra_tail). Metrics use Float64 differences/reductions and exact raw
Float32 word comparisons; first differing word/channel/absolute frame is kept.
Every pre-event word must match before causal notification attribution. The
only declared null is all12 complete reference pairs word-identical, which
rejects only this exact same-value notification-sensitive hypothesis.

Benchmarks: all12 native H0 groups versus both original and no-op references,
using the identical metric/window method. The native variants are independently
rechecked word-identical. No score is shifted, fitted, normalized or trimmed.

Secondary: for both signs, variants and A/B, matched-zero D and history DeltaD
are computed in Float64 in the source-fixed pulse-minus128 through full-tail
window (16549 stereo frames). DeltaD is silent-first minus cold. Every D and
DeltaD array is saved losslessly; secondary coordinates explicitly name their
relative-to-pulse frame and retain each history's absolute bounds. Original
LEFT DeltaD must reproduce the already-passed qualification arrays. These
known-construction diagnostics never replace full primary error scores.

INPUT-BINDINGS pins passed receipts/runtime/source locks/tiny guard and new-host
SHA before variant PCM access. Source/formulas are frozen before comparisons.
The Root task message is the delegated GO, recorded explicitly in JSON.
Source/data hashes and all2343 pinned runtime files/identity/package sets are
verified before and after execution, including failures. Control failure holds
interpretation; no retuning or alternate comparison follows.
