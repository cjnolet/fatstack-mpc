# Independent H3 source-only review

Result: no blocking defect or contradiction found in the exact prepared H3
construction, finite-control replay proof, or stated prospective gates. This is
a source review only. It does not establish reference improvement, compiled
word parity, performance, or permission to execute the candidate.

Reviewed H2 SHA-256:
`677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`.
Reviewed H3 SHA-256:
`6992c4cf69319d091e82a9c26aaf1653ecc0df0eb93c41a1ebe97da2522765b2`.
The complete candidate packet and all nineteen source/metadata entries in its
SOURCE-LOCK were rehashed unchanged. No PCM or plugin binary was opened.

## Complete change against the validated baseline

The reviewer independently parsed the preparation source as text/AST constants;
the preparation program was not imported or run. Applying its three unique
text replacements to the exact H2 bytes reproduces the complete H3 bytes.
Reversing those replacements recovers all H2 bytes. Independently constructing
the complete unified diff reproduces PHYSICAL-DIFF.patch exactly, and the
standalone helper matches the inserted helper exactly. These are byte/text
checks, not DSP or numerical recurrence execution.

The only changes are the helper insertion after inherited smoothFloat, the
Gain wake block, and the compressor/makeup wake block. The inherited recurrence
at h3/model.cpp150–153 and the ordinary consumed recurrence/conversion loops
remain untouched. Existing cstdint/cstring includes cover the new helper uses.
No Color, HP, knee, Output, audio, envelope, parameter, gate implementation,
chunk geometry, wrapper or state-format change occurs in this diff.

## Replay and signed-zero proof

At h3/model.cpp154–162 the helper calls inherited smoothFloat once per requested
step, then tests all four target bytes. It has no initial seed-equality return.
Consequently N=0 returns the supplied seed word, including its zero sign, and
N>0 executes the first complete inherited step even when seed and target are
numerically equal. It does not use tolerance, a cap, an analytic decay shortcut
or an altered arithmetic precision.

The exact-word early exit is sound in the documented finite-control, strict
Float domain. Once a completed step yields the target word, a subsequent
target-minus-target is zero and the finite-decay FMA is numerically equal to
the target. The inherited next==state branch therefore returns the target
operand itself. This preserves either signed-zero word even if the intermediate
zero has the opposite sign. Remaining calls would return that same target word,
so the post-step exact-word test can omit them. Numeric-only equality before
the first step would require different reasoning and is correctly absent.

The helper is generic in seed/target/count, but the proof does not purport to
cover arbitrary NaN/Inf payloads, altered floating-point semantics or every C++
implementation whose float happens to have sizeof4. The actual proposed
controls are finite and bounded; the pending target/compiler/FP freeze and
construction checks must establish the actual supported Float32 environment.
That documented domain restriction is not a defect in the proposed call sites.

For fixed targets since reset, induction over identical inherited operations
establishes that replay from reset0/1/1 gives the original pre-wake control word
after N prior samples. For earlier changing targets, H3 intentionally substitutes
the CURRENT-target history. No source argument says that such substitution
matches the reference, and the prepared proof correctly makes that limitation.

## Timing, branch predicates and expiry

Gain lines387–396 and compressor lines402–417 capture their own asleep flag
and own quiet count before the original begin resets quiet on hot input.
Gain and compressor do not share a snapshot. Compressor remains after Gain
audio, so a downstream initial wake may be delayed independently.

Each branch requires previously asleep AND now awake. N>=uint64(sampleRate)
retains the exact H2 target assignment; its else is the nonoverlapping N<E
branch, including at fractional sample rates. Replay receives exactly N,
excluding the current chunk. The ordinary loop remains afterward, so its first
consumed sample uses step N+1. Whole-chunk hot lookahead and the existing first
processed sample stay unchanged. N=0 and zero-frame/missing-I/O behavior receive
no extra recurrence or invented elapsed count.

The inherited gate can enter ordinary sleep only with quiet>=E. While asleep
that count increases until hot begin. Thus, absent uint64 overflow or external
corruption, an own-stage short wake can occur only at its initial activation.
Later expired wake preserves H2's literal branch. The proof correctly avoids
claiming later complete-output equivalence after an earlier H3 divergence has
changed audio, envelope or downstream stage history.

## Prospective gates

The stated known panel arithmetic is consistent:930+48+16=994 recording entries,
with overlaps and A/B repeats explicitly retained as entries rather than994
unique settings. Complete stereo peak/RMS strict nonregression, old-pass
preservation, inherited full/window reports and suite/cohort/field/automation
mean checks retain the error rather than permitting a selected short window.
The declared peak and combined numeric thresholds match the stated inherited
definitions, including the zero-error-RMS case.

Five Gain-only short prefixes times two repeats give ten individually required
1% complete-peak AND complete-RMS improvements. Four original-control short
prefixes times two give eight. Original prefix0 retains strict nonregression.
These are consistent prospective requirements; source review does not predict
that any of them will pass.

The long-prefix, sixteen factorial, sixteen neutral and fixed-target word
preservation requirements are stronger exact controls. For a literal zero
initial prefix lasting at least E, initial wake takes the unmodified H2 long
branch, so that preservation intention is coherent. The new H3 protocol
explicitly replaces H2's old long-macro improvement target with exact H2
preservation and short-prefix improvement. It does not retroactively change an
old failed graph's gates. All994 entries are correctly labeled known selection
data, not fresh validation.

The packet is preparation, not an executable frozen study. Exact994 record
inventory/identities, grouping definitions, fixed-target/long-prefix membership,
runner/metrics bindings, current canonical H2 HEAD, runtime/build provenance
and construction controls remain to be bound and reviewed before execution.
Their absence here is explicitly pending, not a claim that they already passed.
A future fresh protocol and complete predictions must precede any new reference
acquisition; neither is supplied by this packet.

One nonblocking clarification is needed when freezing the executable gate
manifest: the old H2 runner also had a distinct overall automation mean-RMS
STRICT improvement gate (run.py204), whereas this new prose explicitly names
the retained mean NONINCREASE gates and short-prefix improvement targets. It
does not say that old strict overall-automation gate is retained. Record its
disposition explicitly so that an implementation neither silently drops a
claimed requirement nor inadvertently reapplies strict improvement to a
cohort required to remain word-exact. The fixed negative-Gain silent-first
controls should likewise receive explicit membership in the stated fixed-target
word controls. This is an execution-manifest clarity issue, not a discovered
source defect or permission to relax an already frozen H3 execution gate.

## Performance and review limits

Worst-case direct work is Ng+2*Nc <=3*(E-1), or9,215,997 recurrence evaluations
at the supported3.072MHz internal cap before exact early exits. The helper's
valid early exit supplies no measured callback budget guarantee. The prepared
protocol correctly requires supported-rate/ARM timing before promotion and
does not permit silently capping N or changing the recurrence if it is slow.

This review ran source/metadata hashes, text/AST inspection and string-diff
checks only. It did not compile, load a plugin, evaluate any recurrence,
perform numerical/audio analysis, render, acquire reference output, change the
candidate, mutate canonical/Git, or contact/restart the MPC. Only additive
review files in this separate V21 directory were written.
