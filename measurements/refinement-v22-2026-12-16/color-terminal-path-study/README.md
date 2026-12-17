# One terminal Color 25 path comparison — source only

This packet is prepared for Root review. No input generation, plugin load,
model/render, build or reference acquisition has run. It reuses the admitted
H2 library (source 677e45b7, library 2de53d92) and source-pinned host d2f3f346.
It adds no DSP graph, host build or parameter sweep.

Three cases, each in fresh A/B processes, give six complete outputs per role:

1. The unchanged failing 96 kHz F100/C25/Gain-normalized-1 input, 624000 frames,
   without events. Both native and reference must reproduce their complete
   declared historical cache words exactly, before conditioned captures begin.
2. Initial C25 with the fixed conditioning prefix and source suffix.
3. Initial C100 descending to C25 at frame 96000, with exactly the same input.

Both conditioned arms receive the SAME public Color 25 setter at frame 96000.
It is redundant in case 2 and genuine in case 3. This controls notification
presence inside the new strong-drive comparison, adds no cases, and does not
repeat the closed tiny-probe no-op study. The unmodified cache case has no event.

The conditioner lasts 864000 frames: one second before that setter and eight
seconds afterward. Its exact Float32 period is amplitude 2^-14, LEFT [+, +, −, −]
and RIGHT [+, −, +, −], starting at phase zero. The complete original 624000
stereo frames follow at offset 864000, making 1488000 frames total. Rate is
96000, block 128, warmup zero; event, suffix start and both EOFs are aligned to
ordinary block boundaries. No fit, resampling, gain change, trimming or source
file modification occurs. Two conditioned cases share ONE generated input file.

The native order is [Output, Fatness, Color, Gain]. Exact requested vectors are
[0.800000011920929, 1, .25, 1] and [0.800000011920929, 1, 1, 1]. Both events send
the former vector. Reference public IDs 0/1/2 request [1, Color, 1], and both
events contain only Color ID 1 = .25. Gain is described by its normalized word;
this protocol makes no physical-dB claim.

HEAD-BINDING explicitly supersedes the old 74a41459 HEAD assertion with Root's
d5460f88308110b7e2b17388835e67e10063689a baseline. All 58 protected runtime
file hashes match the earlier binding; current modes are pinned too. Actual
read-only Git HEAD, those files/modes, the full inherited 2343-file Python and
package inventory, and expanded host/source/compile/artifact provenance are
checked before and after every executed stage. Every Python worker uses -B;
-O/-OO is rejected by an explicit exception before assertions can be bypassed.
Old receipts are prior evidence, not a fresh runtime pass or permission.

Stages are separate: inputs, native, reference, analysis. Native freezes all
six complete prediction files before any new reference directory exists.
Original native cache words and all three A/B pairs must match exactly. In
both repeats, the conditioned paths must be word-identical over BOTH the last
two conditioning seconds [672000,864000) and entire suffix [864000,1488000).
If ordinary owned carryover has not vanished in this fixed protocol, reference
work stops; no alternate duration, tolerance, window or stimulus is selected.

Reference then requires complete original cache words, all three A/B pairs,
and every requested input/rate/block/parameter/event/EOF/latency manifest check.
Analysis needs its own GO and passing native/reference post-runtime receipts.
It retains complete stereo, channel and fixed-window errors, exact word and
numeric witnesses, conditioned-path differences, and separately labeled suffix
versus original-control comparisons at the declared construction coordinates.
Different history/duration is never disguised as alignment or an accuracy gain.

A late reference path difference after passed owned invariance establishes an
operational history-conditioned public response. It does not identify private
coefficients, smoothing, EQ alone or a replacement graph. Ordinary private
filter/envelope memory and Color's limiter-knee interaction remain explicit.
A floor-scale or signed-zero effect cannot by itself explain the large held
failure. A null narrows this descending route only; common conditioning could
also change the original cold behavior. All magnitudes and complete errors
remain available to judge that distinction.

All output files, native mmap buffers, commands, failures and partial results
are retained with no automatic retry or subset rescue. No production change,
promotion, push, install or MPC restart follows from this packet.

Root must create FROZEN-BEFORE.json with source_lock_sha256, protocol_sha256,
head_binding_sha256, canonical_H2_checkpoint and an independent_review path/SHA.
The review must contain all_required_source_controls_pass:true and the exact
source_lock_sha256. Each ROOT-GO-STAGE.json must bind stage, authorized:true,
source_lock_sha256, source_freeze_sha256, protocol_sha256 and exact prerequisite
receipt/runtime hashes. Prerequisites are none for inputs; inputs for native;
inputs/native for reference; and inputs/native/reference for analysis. No such
freeze or GO is created during this source preparation.
