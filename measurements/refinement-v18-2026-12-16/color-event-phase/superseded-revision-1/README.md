# Matched-cut Color event phase — design for review only

This is one proposed public-audio timing experiment. No new input, prediction,
arithmetic test, model, build, host run, reference recording or freeze is created
here. Root must review this design before input/executor preparation proceeds.
No old GO or freeze is copied or executed.

V17 passed its measurement controls. Its public first-output proxies agreed
across the tested host buffers, while the reference's within32-sample word steps
were constant where the accepted H0 projection alternated. That narrows the next
question; it does not identify private coefficient precision, an update clock or
the meaning of a raw sample as an internal b0.

V18 would keep one96 kHz/Fatness0/quarter-and-eighth-Gain setup, block127 and the
same right-guard prime/continuation. Two conditions put the Color25%→100% request
at absolute frame240000 or240013. **Both conditions have both callback cuts.**
The other cut carries a same-Gain no-op; the old Gain no-op at168000 remains.

| Condition | Frame168000 | Frame240000 | Frame240013 |
| --- | --- | --- | --- |
| Phase0 | Same Gain | Color→100% | Same Gain |
| Phase13 | Same Gain | Same Gain | Color→100% |

Each condition has the V17 age set:−1, every0…129, and the same sparse later ages
above129 through32767. Its union is still147 pulse ages, plus one zero-LEFT
baseline:148 logical input files per condition. Both conditions use common
EOF276913, exclusive, enough for the latest phase13 pulse and4096+37 response/tail
frames. Two fresh-process repeats and two Gain cases give1184 recordings per
role. Each file uses a fresh plugin/DSP instance in identical lexical/case order.

Complete original H0/reference stereo recordings would remain primary, including
all prefixes, no-op events, both cuts and all tails. The first-output proxies
remain exact power-of-two-scaled public samples, with matched-zero words/dyadic
differences separate. Prefix, RIGHT invariance, scalar feasibility, retention,
quiet, headroom, repeats and measured onset controls remain mandatory. Physical
onset latency is separate from the time a Color change becomes visible.

Matching cuts removes a difference in callback boundaries **between the two new
conditions**. It does not prove that a Gain no-op has no parameter-setter side
effect, nor make the phase0 condition identical to V17. The extra cut/no-op and
13-sample EOF extension change that cross-study context. Comparisons with V17
would be explicitly descriptive on the known common old-record support, with
the new13-sample suffix separately retained; new primary scores always use full
EOF276913. No fitted output shift or gain is allowed.

The [proposal](PROPOSAL.json) fixes the prospective design. The
[questions before inputs](QUESTIONS-BEFORE-INPUTS.md) call out no-op/lifecycle,
right-guard phase, clock attribution and rounding limits for Root's review.
It adds no experiment arms, target/precision variants or source correction.
Accepted raw209 remains the only baseline; no failed H1 or fresh holdout is used.

After design approval, input/source preparation would need new synthetic controls,
independent source review, a new source/input freeze and explicit Root stage GOs.
Native and actual H0 full-word parity must precede reference recording. This
document authorizes none of those stages. Existing source/framework licenses
would be reused by hash. Production, Git/index, UI, device and installed plugins
remain unchanged.
