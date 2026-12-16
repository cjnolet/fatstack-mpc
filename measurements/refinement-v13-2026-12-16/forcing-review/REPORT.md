# Independent input-floor hypothesis review

The one fixed callback-alternating Float input-floor program is defensible as a
testable hypothesis. The existing Color-zero bypass observations identify a
rounded word and callback sign pattern; they do not identify insertion point,
active-path behavior or private precision. The complete raw-source trial must
succeed on its own declared controls. No runtime change follows from this review.

## Exact documented witness arithmetic

The source and expected checks were declared before this review's own arithmetic
at `DECLARED-BEFORE-MATH.json`. The standalone Fraction implementation imports no
inherited DSP or numeric helper, reads no WAV, builds no plugin and performs no
fit or coefficient search. Its eight signed finite IEEE/RNE controls pass, and
it exactly reconstructs the documented unforced output `0x2f7a5b5e` from the
fixed witness operands. `WITNESS-MATH.json` retains every rational boundary.

The first feedback product is **not an exact rounding midpoint**. Its distance
above the lower boundary of the rounded word's cell is `133373 / 2^77`, less
than the known unsigned bias interval near 1e-18. The complete finite-Float
first-intermediate preimage of the observed final output contains exactly one
word: `0x302a4346`, one Float step below the unforced `0x302a4347`.

The required additive quantity before this first feedback rounding lies in the
closed interval `[-8521981,-133373] / 2^77`. The **entire negative** prior bias
interval lies inside it; the entire positive interval is disjoint. Thus a direct
negative addend there, including the declared Float literal, changes the final
result to observed word `0x2f7a5b5a`. The output change is four Float steps,
exactly 2^-54 FS in the lifted coordinate. Tiny earlier forcing can therefore
change several final steps through rounding and cancellation without requiring
an exact tie.

This is an arithmetic diagnostic, **not the input-floor candidate prediction**.
The candidate adds at the full plugin ingress. Three numerator operations and
their delayed input-floor terms precede feedback in a DFI model, and the V12
numerator was never identified. The diagnostic does not place the real floor,
adopt the rejected denominator as a model, or establish that the candidate
produces this intermediate. Binary64 amplitudes also remain possible: the prior
interval has one Float value but many real/binary64 values. The V12 family stays
rejected without modification.

## Source and gate review

The candidate's diff contains only phase member initialization/reset, one sign
selection/toggle outside all 64-frame chunks, and one finite Float input add.
The same sign feeds both channels; nonfinite input keeps the original positive
zero fallback. The original I/O guard precedes the phase update. Valid zero-frame
calls count by explicit candidate policy, which the positive-sized recording
cohort does not validate against the reference. Prepare/reset restores the
first-negative phase. No coefficient, target, helper, state, sleep or parameter
law is changed.

The unchanged native bridge follows actual positive processing intervals and
event/no-op splits. All 1,660 unique existing record manifests were inspected as
metadata only: each reports warmup_cycles 0 and latency_compensation false. This
rules out omitted hidden warmup calls in this known cohort; it does not establish
the reference's lifecycle behavior in every host.

The full 846-record canonical/native/golden proof precedes candidate rendering.
The latest source requires root-pinned compiled and baseline receipt hashes in
the applicable GO stages. All full raw scores, channels, windows and exact-word
counts remain recorded. The four Color-zero probe-plus-extra-tail controls must
be word-exact; all eight complete zero-control exact-word counts must not lose
matches, and their aggregate must strictly improve. The individual rule was
added before source freeze or any output, addressing the provisional peer
review's aggregate-masking concern. Suite/cohort means, per-record bounds,
previous passes and inherited instrument predicates remain mandatory.

Three old quiet nonzero input tests found no word changed by a Float input bias;
their non-explanation remains. This new trial may assess silence and tails, but
no audible Color improvement or sample identity follows from source plausibility
or the diagnostic witness. Fresh block/onset/continuous/binary/chirp validation,
actual artifact checks and independent result review remain necessary if the
known-data trial succeeds. Source and gate evaluation here is provisional until
the final frozen dependency set and exact source diff are hash-audited separately.
