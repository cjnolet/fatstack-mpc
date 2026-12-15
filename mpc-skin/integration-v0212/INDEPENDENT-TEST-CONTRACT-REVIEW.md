# Independent meter/clip integration review

The revised comparison strategy preserves the original assertions while
separating the intentional raw-core audio change from meter-wrapper behavior.
No assertion or audio tolerance needs weakening for core 205→206.

The generated core matches frozen raw source `c6f67baa…` exactly under the
reviewed class rename, entry suppression and internal-rate-cap adapter. Its
generated header SHA-256 is `7f22d850643119147db289adc8eeef4f5602421f89d7e5c564e39fe8907fabc9`.
The wrapper matches commit `8ba65f2` byte for byte except version 211→212.
`meter_idle.cpp` and `meter_clipping.cpp` are byte-identical to that commit.

The historical 0.2.10/core205 binary remains the pinned negative recovery
control. It cannot serve as a positive exact-audio control for new core206:
the audio implementation intentionally changed. A separately labeled expected
historical-core audio mismatch retains that diagnostic.

The positive control uses the **exact b043 old wrapper with the current
generated core206 and math headers**. I independently verified all three
source relationships and its frozen native binary hash. Its native Zig/SDK
flags match the current build contract. The same-core old wrapper must also
fail the named recovery assertion, so the recovery improvement remains
attributable to wrapper behavior rather than the new DSP.

`--audio-baseline` and `--audio-baseline-source` supply this explicit control.
Native and sanitized positive tests retain all **11,624,580 exact audio sample
assertions**, nine rate/block settings and 54 recovery episodes per run.
Sanitized old/new wrappers both use the same core206 headers, Clang flags,
ASan/UBSan instrumentation and disabled implicit FP contraction. Control source
and binary hashes are checked before/after. The historical meter baseline is
still independently recorded by path and hash.

All recovery assertions remain: one refresh per wake, continuing idle timer,
no continuous-playback refresh loop, no audio-thread display rebuild, no user
control automation, stopped-processing clip cleanup and suspension/resume.
Clip threshold/hold tests use the dry Mix0 path with its known 32-frame delay,
so their 30 signed/adjacent-float/stereo/rate cases, exact unity threshold,
750 ms hold, expiry/reset and post-fader overload assertions remain valid
unchanged by core206.

I independently inspected the final integration-owned runtime results: all
17 compiled-host checks and six core checks pass with unchanged source/control
hashes. Native and ASan/UBSan builds each pass 11,624,580 exact audio comparisons
and 54 recovery episodes. Both historical and same-core old wrappers fail the
intended recovery assertion; the historical-core positive comparison fails the
intended audio assertion. Core/wrapper parity reports 2,293,095 samples with
maximum error zero, and all 30 clipping cases pass.

This review confirms the recorded execution evidence and test contracts. It
does not claim to reproduce MPC firmware's internal idle behavior.
`INDEPENDENT-TEST-CONTRACT-REVIEW.json` records the checked hashes and exact
source relationships. No plugin/test source, original repository or device
was changed by this review.
