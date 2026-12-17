# Prefix/Gain wake probe — independent source-only design review

The selected design is a bounded public startup-history discriminator with no
design blocker. This is not a producer source-packet pass or execution approval.
No input, numerical control, audio, DSP/native library or host was generated,
loaded or run by this reviewer. The producer packet remains under preparation.

Eight prescribed positive-zero prefix lengths are0/256/8192/32768/44032/44288/
65536/353024. For each prefix, the exact old286650-frame live suffix is retained,
with two cases in fixed order: original, then Gain-only with Fatness/Color held
zero. A/B fresh-process repetitions give4 records per prefix,32 per role and
16 reference repeat pairs. No pilot or Fatness-only arm is part of this design.

The public question is whether otherwise identical suffix/control requests
produce a different cold/silent-prefix response. The near44100 prefixes do not
identify a proprietary one-second counter, activity deadline or wall-time clock.
All prefixes are multiples256, controlling the specified owned global32 phase
and128-frame callback parity at live onset. That does not prove private phases,
initial state, hidden activity, parameter smoothing or host context are equal.

## Required source semantics

- Copy the original suffix sample words, without generating a new program,
  rounding, resampling, amplitude scaling, extra warmup or tail edits. Prepend
  literal positive Float32 zero words. The353024 case should preserve the old
  complete input bytes via the declared copy policy and prove its exact hash.
- Initial values precede prepare/reset in the same role-specific order. Preserve
  all11 event frames shifted by the known prefix difference, event ordering,
  normalized Float words and every setter key/order, including held values.
  AtP0 the first event remains live frame1. No setter call or callback cut is
  elided as a no-op. All event objects use the already supported nonempty API.
- The two cases and process boundaries remain fixed. Where feasible, bind the
  old353024 anchors to the old factorial's original/first Gain-only pair in
  the same order. Never select a favorable old repeat or context after output.
- Source freeze precedes separately authorized synthetic controls and input
  generation. Future actual input bytes receive a new immutable input/hash lock
  after generation and before native output; no retroactive pre-input-byte-freeze
  claim is made. Every dependent stage binds all required earlier receipts.

## Mandatory controls before interpretation

Native and actual353024 anchors for both cases/both repeats must reproduce their
old complete cache words. Reference353024 anchors must satisfy the fixed full
raw maximum difference1e-9FS to their declared old caches, without fitted gain,
shift or suffix substitution. All32 actual/native recordings must be complete
word-exact before **any** new reference output is requested. No partial actual
pass permits a reference subset. All16 complete reference A/B pairs must be
word-exact before the prefix-response interpretation is treated as eligible.
Every failure remains a complete retained result, without a new tolerance,
prefix choice, repeat selection, field omission or hidden rerender.

The source/plan freeze, synthetic, inputs, native, actual, reference and analysis
stages each need separate Root authorization. Input/source/dependency verification
and process exit/log handling must be explicit. Returned nonfinite/status-failed
buffers and timeout partials must remain retained. The existing frozen public
host is reused; its source-at-compile provenance limitation and event-readback
limits remain stated. This does not establish an empty-event API contract.

## Full records remain primary

Every complete new stereo file, including its exact declared prefix, startup,
all events and tail, participates in primary raw H0/reference max/RMS/word scores.
Different prefix lengths change total duration and RMS denominators, so retain
word counts, reference RMS and prefix length with every full score. A smaller
full RMS after a longer zero prefix is not by itself improved signal matching.

The known input-prefix correspondence may support a separate secondary suffix
comparison in explicitly named coordinates. It is not fitted output alignment,
new latency compensation, a replacement primary score or proof of equal hidden
state. Predeclare any fixed20ms/100ms windows and retain all tails; no favorable
onset interval, lag or gain is selected from observed differences.

## Next gate

Review the producer's stable complete source/metadata packet against this
contract: exact case matrix, input recipe, plans, stage gates, old-cache anchor
bindings, all32 actual/native dependency, all16 reference repeat controls,
complete metrics, failure retention and host-provenance statements. This design
review authorizes none of those code paths and claims no runtime outcome,
private reference mechanism or new matching algorithm.
