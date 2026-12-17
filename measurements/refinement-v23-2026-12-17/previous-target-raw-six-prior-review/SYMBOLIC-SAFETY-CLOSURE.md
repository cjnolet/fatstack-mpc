# Previous-target Double quotient: strict-safety blocker retained

This is a source/report-level rounding proof, authorized after the prior scope review. No new coefficient trajectory, raw-state evaluation, candidate, build or audio experiment was prepared or executed. The earlier REPORT.md and REPORT-PINS.json remain unchanged.

V16 RESULTS-REPORT.md records a cold 96k C25 **held** emitted denominator margin

`1 + f1 + f2 = -362 * 2^-24`,

where source inspection establishes `f1=RN32(q1)`, `f2=RN32(q2)`, and `qj` is the separately computed Double quotient of retained Float raw aj by retained Float raw a0. The margins in that report use exact rational values of those emitted Float words. They are not a private-coefficient observation or a measured audio-growth claim.

The unprepared proposal removes only the two final Float roundings relevant to denominator emission. Its emitted denominator would be `(q1,q2)`. Retained raw currents, Double targets/previous/deltas, control updates, global32 clock and first-raw-activation snapshot do not use the normalized emission. Therefore changing only those casts cannot change the retained raw-current trajectory at that same declared history/frame. This independence is visible in both RawSix.sample() and the C++ control program; no normalized coefficient is fed back into the raw-current updates.

Assume for contradiction that the new Double-quotient denominator is strictly real Jury stable:

`-1 < q2 < 1`, `1+q1+q2 > 0`, `1-q1+q2 > 0`.

These inequalities imply `abs(q2)<1` and `abs(q1)<2`. For every finite value in those ranges, binary32 RNE gives the global absolute bounds

`abs(RN32(q1)-q1) <= 2^-24`,

`abs(RN32(q2)-q2) <= 2^-25`.

These include ties, near-zero/subnormal values and values rounding onto the outer binade boundary. The maximum half-ULP occurs in the largest binade below the respective magnitude bound. The V16 scalar source verifies FE_TONEAREST and explicitly uses its RNE Float conversion; there is no fitted rounding allowance.

By the triangle inequality, a positive new margin could give an old Float margin no smaller than

`-(2^-24 + 2^-25) = -(3/2) * 2^-24`.

The reported old margin is `-362 * 2^-24`, strictly below that lower bound. Contradiction. Thus the same retained previous-target state **cannot** yield a strictly Jury-stable denominator merely by removing final Float casts. This proof is sufficient for the strict-safety blocker; it need not claim which new Jury inequality fails or compute a new quotient vector.

This conclusion is about the proposed program's own coefficient safety. It does not depend on the public b0 proxy, conditional stage isolation, reference precision, forcing or an effective-response fit. The unexecuted whole-audio composition remains an unanswered audio question, but it is blocked under the unchanged strict-safety prerequisite. Root has decided not to prepare or execute it. No change of target, timing, snap, initialization, safety margin or coefficient repair is selected to rescue it. All old failures remain failed.

The next evidence route is to finish the current independent-process polarity/zero experiment, retain its repeatability/forcing limits, and audit the public-to-internal observation premises before another model family. V16 already supplies a passed local early/late impulse-invariance experiment at one C25 history, with a tiny retained closure residual; do not repackage that as a new stationary test or as proof of private input/state. Any later conditioning/onset panel must first account for that existing coverage and target a remaining stage-input/observer ambiguity. This closure authorizes neither a new experiment nor coefficient recovery.
