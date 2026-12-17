# Independent owned-startup-trace source review

**PASS for source/metadata preparation; runtime gates are unexecuted.** No blocker
was found in source-preparation receipt
`0e6601a9d81608cd7977c9c1c8ef5def277936a6215c6db281bb06cb67a5c4fc`.
Root retains the separate source-freeze, compile, render and export decisions.
The producer's files were held stable and were not edited by this review.

`review_source.py` is an independently authored stdlib-only checker. It imports
no producer code. It verified every prepared source-file hash, parsed Python
source without executing it, reversed the complete instrumentation and bridge
patches in memory, and recovered entire canonical209 source
`094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`
and accepted native bridge
`cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9`.
The original bridge is an exact byte prefix. Independently removing only the
added trace entry's signature extension, argument guard and pointer attachment
recovers the original render function body exactly.

## Instrumentation and row/column semantics

Manual source review found no changed DSP arithmetic, control/target sampling,
stage gate, FMA/cast, callback cut, preparation or audio-copy sequence. Added
values copy existing locals/fields/results. The only new floating conversions
are exact Float-to-Double promotions or small integer/boolean metadata values.
The extra Gain/final-output loop braces preserve their original loop bodies.

The six timing fields use the callback's original starting frame, each <=64
chunk's starting frame and the original frame counter. Store indices cover
columns0–75: timing0–5, stereo stage taps6–21, applied controls22–27, smoother
states28–34, targets35–41, detector42–47, activation/awake48–56, HP phase57–60,
and the three five-coefficient tuples61–75. Dynamic indices are bounded by the
original two-channel/three-filter loops. The header, declaration and schema
agree on4410rows at `[353024,357434)` and76columns.

HP phases are copied immediately before and after each original optional
increment inside coefficient preparation. They are not read after the whole
chunk has advanced. Assigned coefficients are copied from channel0 before
audio use; stage output taps precede the original buffer copy. Gain/final taps
copy the original results. Detector/envelope taps bracket the original envelope
FMA and retain original level, ratio and reduction. An assigned control or
coefficient is not evidence that an asleep stage consumed it. Awake flags are
the actual chunk-level `begin()` results, including leading lookahead silence.

## Exact metadata cohort

The independent checker verified all eight hold masks against the original arm
using requested Float32 words: original; Color0; Gain0dB; Fatness0; Fatness+Color
held; Fatness+Gain held; Color+Gain held; all held. Every initial vector and all
eleven full-vector setter schedules match their admitted V19 native-plan source.
All cuts are exactly353025,353055,353087,353088,353089,369341,393155,429317,
477827,545741,582785. Their source metadata hashes and each A/B accepted-cache
path/hash binding agree with the closed native receipts. No cache/input PCM was
opened or hashed by this review.

Input metadata fixes44100Hz,639674stereo frames,353024prefix frames, block128,
warmup0 and the original input's opaque hash reference. Future workers verify
the input/cache hashes and finite Float32 stereo dimensions before loading the
owned library. A/B and OFF/ON yield32fresh processes:16ON and16OFF. No reference
binary path is followed by the harness.

## Fidelity, retention and execution boundaries

The worker preallocates file-backed full Float32 audio and `(4412,76)` Float64
trace buffers, flushes their initial contents, passes only the4410-row interior,
and retains exact buffers before status/finite checks. Both guard rows retain
the fixed NaN payload; ON requires every interior cell finite; OFF requires the
entire sentinel buffer unchanged. Timestamp schedule, flags/phase bounds, exact
raw-input/final-output copies and unchanged input words are required controls.
Partial buffers/logs/commands survive ordinary failure or timeout without retry;
the documented limitation for a crash before native temporary audio vectors
return is accurate.

All16ON and16OFF **complete** audio outputs must match their corresponding
accepted H0 cache as Float32 words, preserving signed zeros and all frames.
The parent additionally requires A/B trace hashes and ON/OFF full audio hashes
to match. Failed native status raises; ordinary fidelity failure blocks export.
No scientific trace values are printed during gate collection. A separate
Root export GO binds the source freeze, compile receipt and successful render
receipt, verifies retained output hashes, then exports all4410×76 stored values
for all16ON records in hexadecimal Double notation. Owned-stage summaries use
only the declared20ms/100ms windows after those gates.

Strict build source uses explicit CLT/sysroot/C++ headers, O3, no-fast-math,
contraction-off and no-associative-math flags. Runtime code binds the current
Root-chosen HEAD,57 committed/worktree runtime bytes/modes/path set, complete
Python runtime/package file map and actual compiled library/log/source hashes.
Source freeze, build, render and export each have separate Root receipt gates;
source preparation itself grants none of them.

This review ran no compiler, Git command, producer import, DSP, prediction or
audio operation. It decoded no input/cache audio, followed no reference binary,
and changed no V19/production/UI/device state. Source/metadata PASS does not
prove instrumentation preserves compiled audio: the32 full-record runtime
comparisons must still pass before any exported interpretation. An owned trace
cannot identify a private reference stage or establish sonic improvement.
