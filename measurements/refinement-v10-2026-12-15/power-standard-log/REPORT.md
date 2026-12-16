# Standard-log/public-exp hybrids: limited closure, no candidate

All four frozen hybrids close74 of the1631 failing full-level reference points,
leaving1557 failures. Each reaches2515/4072 compatible full-level points versus
current2441/4072, with no new reference failure. This is not near-full closure;
the declared condition for considering an audio/source candidate is unmet.
No source/audio candidate, production edit, Gain-helper edit or new recording
follows from this discriminator.

The hypotheses retain the unchanged public approximate exp2/decibels stage and
its output-word lattice while replacing only the compressor's logarithm:

| Variant | Fixed expression |
| --- | --- |
| H0 | Current `fastpow(floatratio,-.9f)` |
| H1 | `fastExp2(float(-.9f * float(std::log2(floatratio))))` |
| H2 | `fastExp2(float(-.9 * std::log2(double(floatratio))))` |
| H3 | `fastDecibels(float(-18.f * float(std::log10(floatratio))))` |
| H4 | `fastDecibels(float(-18. * std::log10(double(floatratio))))` |

`scalar.cpp` makes every cast/product explicit. The accepted public exponential
source/constants are unchanged; compiler contraction is off. The same2029
ratio float words and all16332 fixed-envelope observation points are reused.
Every float word in each original model-bound interval is evaluated, with at
most2 per point; no alignment, gain fit, trimming, curve or constant fit occurs.

| Variant | Full own-H2 pass /4072 | Full reference pass /4072 | Reference failures closed | New reference failures |
| --- | ---: | ---: | ---: | ---: |
| H0 |4072|2441|0|0|
| H1 |2588|2515|74|0|
| H2 |2588|2515|74|0|
| H3 |2588|2515|74|0|
| H4 |2588|2515|74|0|

All five variants pass4094/4094 half-level own-H2 points and4094/4094 half-level
reference points. Necessary min/max and exact enumerated-gain-word compatibility
agree at every point. H1–H4 have identical pointwise compatibility masks, although
their scalar word tables differ: H2/H3/H4 differ from H1 at11/12/9 of2029 inputs.
Each hybrid differs from H0 at1849 inputs. The1484 full own-H2 incompatibilities
per hybrid are retained as changes from the known-source control, not evidence
by themselves about the opaque reference implementation.

H0 reproduces all saved16332 model bounds/compatibility flags and every existing
C++/Python positive-control output word. Thus the baseline detector/envelope
assumptions and current helper are contained by the evaluator. Passing the
conservative reference bound remains necessary consistency, not exact internal
state recovery or a whole-plugin match. Full/half are paired amplitude controls
from one reused startup history, not fresh independent validation.

The bounded487-source prior audit found no exact fixed-current-envelope hybrid.
A related v5 experiment already used standard `log2(level/threshold)` **before**
envelope smoothing followed by public exp2. It changes the envelope coordinate
and trajectory, so it does not duplicate these post-envelope tests. Earlier
standard pow comparisons change both log and exp, while diagnostic log10 uses
for metrics/public parameter inversion do not implement a compressor law.
The audit's scope and all standard-log hits are retained in `PRIOR-AUDIT.json`.

`FROZEN-BEFORE-BUILD.json` pins all five graphs, assumptions, evaluator, public
header, fixed input bounds and build command before compilation/function output.
The public-only scalar library built without compiler messages. All output words
are in `RATIO-EVALUATIONS.json`; all20 summaries/failure lists and16332 point
masks are in `RESULTS.json`. Each compact mask row points to the immutable input
row by index; its ratio words plus the complete output-word table reconstruct
every gain-word set without omitting evidence.

`FINAL-AUDIT.json` independently reconstructs every point mask and all summary,
regression and closure lists from those fixed inputs/output words, then verifies
the source/build hashes. The earlier operation-order study,522-row Color pool
and deterministic archives remain unchanged. No follow-up math variant is
selected under this freeze.
