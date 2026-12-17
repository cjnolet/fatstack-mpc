# H3 source-only exact-replay argument

This is a proof of the proposed owned-code construction. It is not a compiled
test, measured reference behavior, performance result or authority to execute.
The H2 recurrence and every original ordinary smoother loop remain unchanged.

Let S(s,t,d) denote the inherited `smoothFloat` operation, including the Float
subtraction, Float FMA and `next == state ? target : next` stagnation branch.
Let R(seed,t,d,N) be N consecutive applications of S from the supplied seed.
The helper executes those same calls in the same order; no algebraic rewrite,
power approximation, state precision change or independent decay law occurs.

For fixed target t and decay d since reset, the original state after zero prior
processed samples is the seed, exactly the helper's N=0 return. If the original
and helper states have identical Float words after k steps, the next identical
S call at the same strict floating-point semantics gives identical words at
k+1. Finite induction therefore gives the same state after N steps. Actual
complete-output/toolchain checks remain required; this is a source argument.

The applicable states and targets are finite bounded controls: Gain begins at0
and targets -36..+36 dB; makeup begins at1 and targets1..40 dB; threshold begins
at1 and targets approximately0.01995..1. The unchanged positive finite decay is
less than1. No proposed replay needs an unbounded audio value, infinity or NaN.
The generic helper itself does not clamp, sanitize or reinterpret any argument.

## Independent absorbing-target argument for exact early exit

The helper checks for early exit **only after a complete S call**, using
`memcmp(&state,&target,4)==0`. A compile-time assertion requires four-byte Float.
It does not exit before step1 when seed and target happen to compare equal.
N=0 returns the supplied seed without an equality test or a recurrence call.

Suppose the post-step state has the exact target word. With finite t and finite
d, the next subtraction t-t is zero and the FMA returns a value numerically
equal to t. The inherited comparison then returns the `target` operand itself,
with its exact Float word. This also handles either target signed-zero word:
the intermediate zero sign may differ, but `next == state` is true and returns
the precise target word. Thus the target word is absorbing under S, so skipping
any remaining calls after reaching that word preserves R exactly. No numerical
near-equality, tolerance, iteration cap or equality before the first step is
used. This proof does not authorize skipping at any other state.

## Stage timing and N versus N+1

Gain and compressor each snapshot their own prior `!awake` and own quiet count
immediately before their original `begin`. The call to `begin` is unchanged.
If the stage was asleep and now wakes, N is that snapshot, excluding the
current chunk. For N >= uint64_t(sampleRate), the exact H2 target assignment is
retained. For N below that integer threshold, Gain replays from0, and makeup
and threshold each replay from1. The original current loop then executes the
next step, N+1, before consuming its usual conversion. Neither another gate's
quiet count nor raw-input onset is substituted for own-stage elapsed history.

Whole-chunk lookahead wake behavior is unchanged. Zero-frame and missing-I/O
behavior is untouched. A downstream compressor may initially wake after Gain;
its independent snapshot and seed are required. For noninteger rates both
branches use the exact same inherited integer threshold, with no gap/overlap.

Before uint64 counter wrap or external state corruption, a previously active
stage can become asleep only after its own `end` has accumulated at least that
integer threshold. Consequently the short branch applies to initial wake only;
ordinary expired reentry retains H2. This does not imply output equivalence
after an earlier H3 divergence changes downstream audio or wake times.

## Explicit limits and later requirements

For targets changed during initial silence, H3 intentionally discards that
earlier target history and replays the present target from reset. The fixed
target induction does not cover this case. It is the one physical hypothesis
being proposed, not a claim about reference private control storage or clocks.
No Color, EQ, HP, Output, knee, audio, envelope, stage threshold, parameter,
chunk geometry, wrapper or state-format behavior is otherwise changed.

The literal replay can cost Gain-N plus twice compressor-N recurrence calls,
bounded by3*(E-1) before exact early exits. At the supported generated-core
3.072 MHz cap this is9,215,997 serial evaluations in one callback. No performance
was measured, and research success alone cannot establish real-time safety.
Actual worst-case supported-rate/ARM timing and callback budget must pass
before any production promotion. Failure cannot silently substitute a shorter
count, approximate decay, lookup table, new precision or another graph.
