# Reciprocal compressor-power discriminator: rejected

The separately frozen scalar-only reciprocal hypothesis does not close the
retained 44.1 kHz / Gain +36 dB startup failure. It does not justify a whole-model
candidate on this evidence. No reference recording, candidate waveform, build,
source mutation, Git or device action was performed.

The parent approved this follow-up after the six envelope/detector-boundary
hypotheses in `BOUNDS-REPORT.md` failed. `RECIPROCAL-FROZEN-BEFORE.json` pins the
source/instrument/operands, all prior full/half ratio and observation bounds, and
three general laws before computed results:

```
ratio > 1 ? public_pow(float(ratio), -.9f) : 1
ratio > 1 ? public_pow(float(1.0 / ratio), +.9f) : 1
ratio > 1 ? public_pow(1.f / float(ratio), +.9f) : 1
```

All constants, point eligibility, float graph, full/half controls, three attack
laws and both detector boundaries remain fixed. Every possible float argument
between propagated bounds is enumerated; no ratio or gain is fitted. These are
conditional scalar constraints on reused data, not generated audio predictions.

With the current attack and detector, reference full-input compatibility is:

| Power law | Compatible eligible points | Failures |
| --- | ---: | ---: |
| Current negative power | 2441/4072 | 1631 |
| Double reciprocal then positive power | 2478/4072 | 1594 |
| Float reciprocal then positive power | 2479/4072 | 1593 |

The other exact 2.69 ms attack laws also retain 1,594–1,596 failures under the
reciprocal laws. All half-input points pass, 4094/4094, for every law. The current
negative-power calculations reproduce every prior positive/negative point flag
and every prior gain-bound endpoint exactly. The known current-source positive
control passes every eligible full and half point. All failures and all point
bounds remain in `RECIPROCAL-RESULTS.json`.

A prior-source search found negative-power compressor expressions in current
research tools and targeted v8 dynamics/precision/scalar evidence. No earlier
reciprocal-positive-power compressor test was found in that scope. Unrelated
Color coefficient reciprocal tests exist. This is not an exhaustive Git-history
novelty claim.

The next cheap causal discriminator would invert the accepted public power law
into conservative ratio cells for the already constrained reference R words,
then intersect those cells against a single envelope recurrence over frames
with unambiguous release-branch margins. That can separate a missing detector
coordinate factor from an incorrect envelope state transition without inventing
per-frame gains. Any new variant must be separately declared/frozen and retain
these failures. A genuinely new recording is required for validation after
selection; these results do not establish an exact compressor or whole-plugin
identity.
