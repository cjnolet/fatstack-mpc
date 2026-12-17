# Independent performance fixture source review

No remaining blocking source defect was found in the final four-file snapshot
listed in `REVIEW.json`. The concrete crossfade-construction gap found in the
first run.py snapshot was corrected by the owning session during this review.
This review did not modify either snapshot, compile, time, process audio, hash
payloads, inspect performance results, change canonical files or invoke Git.

The source was initially WIP: run.py changed from a004163f to dd7f3ec8 while
review was in progress. The final instrument/Witness/benchmark/run hashes were
then checked against the existing SOURCE-LOCK476d5891 and FROZEN-BEFORE71f5ada1,
and matched. This is a source-snapshot conclusion, not independent authority to
execute, a claim that every external dependency was rehashed, or a performance
budget result. Root owns final freezing/admission and every execution GO.

## Resolved concrete finding

The first `witness()` implementation verified initial short wakes and ordinary
expired reentry, but did not verify any new8x engine participation in the
crossfade control. Merely reading back the oversampling parameter and obtaining
equal H2/H3 output hashes could pass if both siblings failed to switch engines.
The final run.py190–192 now requires additional stage3 and stage4 wake rows at
8x expiry after the initial4x wakes. Together with the unchanged wrapper's
transitionLength512 and the harness's four128-frame crossfade calls plus one
after-crossfade call, this supplies the missing phase construction control.
No assumption that the new stage must wake at precisely N0 was introduced.

The final runner also rechecks the built native artifact inventory after
witness/timing/assessment, retaining its existing pre-stage prerequisite checks.

## ABI and state construction

The harness uses the SDK's actual AEffect/VSTPluginMain/dispatcher/
processReplacing ABI, checks stereo I/O and4/17 parameters, sends rate and
announced block before mains resume, and prepares outside timing. Its actual
callback frames are32/128 even when the announced capacity is128. Constructor
Output0 is retained; Fatness100, Color25, Gain-36 and selected wrapper mode,
AGCOff and Mix100 are set before prepare. The initial parameters are recorded.

The prefix integer expression implements B*floor(.75*hostRate/B) without a
floating rounding ambiguity. Prefix input is positive zero, followed by the
declared period4 stereo input. Setters, input fill and lifecycle preparation
are outside clocks; there is no private counter injection or immediate reset
before the timed late wake. Extra expired/crossfade controls are restricted to
44.1k/4x/B128. Actual own-stage witness counts establish short/expired premises.
Raw rates stay <=384k; only wrapper384k8x uses the generated3.072MHz core cap.

## Timer, outputs and witness

The timestamps immediately surround the complete processReplacing call.
Container updates, sample interleaving, finite checks, checksum/file writes,
JSON and allocation are outside the interval. SDK denormal scoping and actual
host callback counters stay inside the call as intended. Timer overhead is
retained and never subtracted. All completed untimed prefix/prelude/silence and
timed outputs are retained, and exceptions produce failed captures.

The witness is built from independent copies. Source additions record own-wake
snapshots and an integer executed-loop count, leaving the Float recurrence and
its exact early-exit comparison intact. The fixed128-row store has an overflow
guard and does not allocate, format or log inside processing. Formatting occurs
after processing and before library closure. Complete strong SHA256 output
comparison guards witness/release equivalence, H2/H3 fixed-target equality and
each timed release against its untimed release. The FNV field is diagnostic;
the control decision uses the separately calculated full-file SHA256.

FP metadata reads host FPCR/rounding before plugin open and after cleanup,
requires nearest-even and exact restoration, and explicitly excludes FPSR
exception flags. No witness timing enters accepted release CPU assessment.

## Deadline and headroom arithmetic

The runner uses D=B/hostRate, with no wrapper latency allowance or oversampling
rate substitution. Integer tests a*rate<=B*1e9 and z*rate<=B*1e9 implement the
H2/H3 absolute deadlines exactly, without floating boundary rounding or integer
overflow in Python. Where H2 is strictly inside its deadline, the test
2*z*rate<=a*rate+B*1e9 is exactly H3<=H2+.5*(D-H2). At equality H2==D, the
headroom screen is correctly absent while H3 still must meet the deadline.
H2 over-budget is separately labeled and retained, and cannot make the full
matrix pass.

Every declared duration and outlier is retained. `active` median/count refer to
the pooled subsequent complete calls (32*7), and `crossfade` to four calls per
repetition; the counts and every raw duration are explicit. No seven-sample p99
is claimed. Measurement-integrity success remains separate from native-budget
success, so an assessment-stage all_pass flag cannot itself establish realtime
support. No source-level claim extends the Mac fixture to physical MPC CPU,
other tracks, untested control words or arbitrary callback sizes.
