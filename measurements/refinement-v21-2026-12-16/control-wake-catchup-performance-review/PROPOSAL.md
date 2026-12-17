# H3 performance decision: one paired full-callback fixture

The measured3.024208ms maximum is time for THREE helper replays at3.072MHz,
not a plugin callback. It omits the ordinary core processing and entire MPC
wrapper. It also has no paired H2 time. It cannot establish either a callback
pass or an H3-caused failure. The next useful check is a small paired H2/H3
whole-callback benchmark, reusing v15's isolated synchronized projects. No new
model, optimization or project preparation is proposed here.

This is source/protocol preparation only. No compiler, plugin, waveform,
recurrence, timing or reference execution was performed for this review. The
original Color packet is unchanged; its completed null is not reanalyzed.

## What existing performance evidence actually covers

The completed recurrence source times smoothFloatSteps three times from reset,
using N=rate−1, eight fixed Fatness values, Gain−36/0/+36 and three repeats.
The function pointer and checksum prevent simple removal; the exact early
target exit remains active. Its JSON's callback_benchmarks name is misleading:
there is no processReplacing, audio, H2 comparison or realtime-budget gate.
The recorded maximum three-replay times are67.875us at44.1k,72.333us at48k,
137.916us at96k,254.542us at192k,500.834us at384k and3.024208ms at3.072M.
These are existing observations, not new timings or universal parameter maxima.
The global stored maximum uses Fatness1/Gain−36; this motivates ONE fixed
stress setting, not another target grid.

Those observations used the strict CLT-O3/-ffp-contract=off recurrence recipe,
not the SDK's release-O2 plugin recipe. They are not directly subtractable
from an SDK callback duration or transferable unchanged to Cortex hardware.

The conservative3*(E−1) recurrence bound is9,215,997 at3.072MHz; exact early
exit makes that a bound on unshortened calls rather than an observed executed
count. The raw core actually caps rate at384k; the generated MPC core alone
raises the cap to3.072M for8x oversampling. Do not send3.072M to the raw core
and report it as3.072M processing: its prepare would clamp to384k.

The existing SDK simulator does time the full processReplacing call and divides
by frames/hostRate. Its report explicitly calls desktop timing orientation
only, and merely warns when average CPU exceeds50%. Its steady average and
single main-pass maximum do not isolate an initial replay wake or prove an MPC
deadline. Existing high-rate8x parity tests check finite output, not timing.

## Actual callback and build contract

Current baseline source binding is Root's canonical74a41459 checkpoint:
raw677e45b7, generated coreb8d758ef, wrapper34026ad3 and current core-parity
test99da402a. The initially inspected V20 isolated wrapper copy is byte-identical
to current canonical34026ad3, which was verified directly. The old staging
core-parityd295 test is NOT the current baseline: current99da was separately
inspected and retains the high-rate finite-only test at lines171–186. The old
simulator timing source is cited only as prior performance-method evidence.

The current wrapper defaults to4x, Auto Gain Off, Mix100%, Output0dB. Off still
performs compensation energy/sqrt work; Mix0 does not bypass the core. Retain
all17 current parameter IDs, controls and wrapper code. The active engine does
upsampling, core processing and downsampling. Core chunks are64 INTERNAL
frames, whereas wrapper capacity is max(512, announcedMaxFrames). Benchmarking
the helper or direct wrapper.process would omit the SDK's denormal scope,
pending-reset handling, transport/context construction and callback glue.

Use the actual VST processReplacing ABI with deterministic host stubs, stereo
in-place Float32 buffers and the existing meter callback behavior inside the
timed call. Prepare/reset, input fill, parameter setters, allocation and result
hashing are outside the timer. Preserve ordinary processing history and FP
state. Never reset the instance immediately before a late-wake timing, inject
private quiet counters, bypass the oversampler, disable metering/AGC computation
or time only a per64-frame slice. Timed production sources stay uninstrumented.

The SDK documents44.1kHz fixed MPC audio and actual callback choices32,64,96,
128,192,256,512 despite announcing at least128. Thus32 and128 are the small
useful timing pair.48kHz is requested compatibility testing, not an established
second MPC hardware default. Its32-host-frame reported signal latency does
NOT extend the processing deadline. The deadline is always D=B/hostRate,
independent of oversampling:128/44.1k is about2.902ms,32/44.1k about0.726ms,
and32/384k only0.0833ms.

Use matched release recipes for H2/H3. The admitted SDK1.1 log records Zig0.17.1
native/ARM32/ARM64 release success. The source recipe specifies-O2, C++17,
shared/PIC/hidden visibility and section flags; ARM32 targets
arm-linux-gnueabihf.2.31/cortex_a17, ARM64 aarch64-linux-gnu.2.31/cortex_a55.
It adds no explicit-ffp-contract=off. Sanitizer/native test builds using that
flag are a different FP/compiler tier. Freeze actual full compiler commands,
toolchain, generated-core hashes, architecture, FP/denormal state and binary
provenance for both siblings. Cross-compilation proves build compatibility,
not Cortex-A17/A55 speed. Native ARM Mac timing is a local proxy, never a
measurement of MPC scheduling, other tracks or hardware CPU capacity.

## Minimal fixed fixture and finite matrix

Reuse the separate H2/H3 snapshots and v15's matching17-ID wrapper. One fixed
setting is Fatness100%, Color25%, Gain−36dB, Output0, AGCOff, Mix100. Choose
each oversampling mode BEFORE prepare on a fresh instance, so no accidental
512-frame crossfade occurs. Inactive engines do not accumulate processed
silence; wall time is not their quiet history.

Use a fixed bounded period4 stereo input, LEFT[.25,.25,−.25,−.25],
RIGHT[.1875,−.1875,.1875,−.1875], preallocated/fill outside timing. Process
positive-zero silence for P=B*floor(.75*hostRate/B) host frames at those fixed
targets, then the hot callback and32 further active callbacks. The same fixed
targets from reset make H2/H3 full output words a construction control. Preserve
every source-defined prefix callback; do not add hidden audio warmup. Shared
table/runtime initialization may occur before creating the measured instances.

An untimed owned-code witness must establish that BOTH own stages take the
initial short branch, their real quiet counts stay below their integer E, and
their reconstructed states reach the target word within the requested replay.
The last condition establishes that a still-longer short N would execute no
additional helper iterations for this setting, explaining why the.75s prefix
can exercise its maximum replay work without a fragile E−1 wake boundary.
The witness must preserve identical output words to the uninstrumented sibling.
If any premise fails, retain the construction failure; do not choose another
prefix/control after timing. This is not a global proof of worst CPU over all
Float parameter words.

The finite matrix has30(rate/mode/block) configurations, using B32 and128 as
already counted below:

* MPC wrapper at44.1k and48k, each1x/2x/4x/8x:16 configurations.
* Raw full-ABI plugin at8k/44.1k/48k/96k/192k/384k, without oversampling:
  12 configurations, covering its real minimum and maximum rate caps.
* Wrapper384k/8x:2 explicit extreme-cap diagnostics at3.072M internal rate.
  These are not claimed MPC hardware operating modes.

Run seven fresh paired repetitions per configuration, alternating H2→H3 and
H3→H2 order. Use identical host stubs, construction, FP flags and input bytes;
do not reuse a state across repetitions or profiles. Time only complete calls,
retain all durations, model/phase/configuration identity, output checksums and
construction controls. Record first-hot and maximum subsequent active callback
separately; report observed max and median, not an unsupported seven-sample
p99. Measure timer overhead separately without subtracting it from a pass.

At44.1k/4x/B128 only, append one fixed2s-silence ordinary expired-wake control
and one separately initialized4x→8x512-frame crossfade control. They distinguish
the unchanged long-wake branch and already-expensive two-engine baseline from
initial replay. Their phase premises must be established rather than inferred
from silence duration. This avoids a full crossfade/parameter/lifecycle grid.

## Prospective decision, baseline and known limits

There is no formal per-instance CPU percentage budget in the inspected SDK.
The following is a proposed conservative NATIVE SCREEN, to be accepted/frozen
by Root before timing; it is not a discovered hardware guarantee:

1. For each profile/phase let H2max and H3max be the maxima of all seven
   complete-call observations, and D=B/hostRate. Retain every outlier.
2. A deadline pass requires H3max<=D. A condition where H2max<=D but H3max>D is
   an H3 deadline regression and blocks an unrestricted promotion for that
   condition. No average, helper-only result or longer latency rescues it.
3. Where H2max<D, require H3max<=H2max+0.5*(D−H2max), leaving at least half
   the observed baseline headroom. This explicitly permits bounded replay cost
   rather than demanding an impossible zero-overhead H3. Report the normalized
   increment and both absolute callback costs.
4. If H2 itself exceeds D, label BASELINE_OVER_BUDGET rather than calling an
   H3-specific failure or claiming that configuration supported in realtime.
   Keep its paired H3 cost and delta. Extreme384k/8x baseline failure does not
   negate measured normal44.1k behavior, nor may it be hidden to claim all-rate
   realtime support. Any normal documented44.1k condition failing the absolute
   or headroom screen prevents declaring the full matrix passed.

The existing3.024ms helper observation already makes extreme tiny-block cost
a serious concern, but only actual paired full calls establish the observed
baseline and added cost. A native pass supports this Mac/release/fixture scope
only. Actual ARM32/ARM64 compile compatibility and later hardware budget
evidence remain distinct. This task authorizes no hardware benchmark, deploy
or restart. Do not silently change rate/oversampling support, add lookahead or
optimize/rewrite the exact helper in response to results.

Root owns any later source fixture, review/freeze, build and timing GO. This
proposal supplies no executable, GO, performance result or promotion authority.
