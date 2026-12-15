# Reduction-first float scalar order

This is one separately frozen post-primary hypothesis, evaluated on the already-known precision witnesses. It is not independent validation.

The hypothesis is float32 reduction into X first, then float32 makeup, pre-normalization L and post-normalization C:

```
y = round32(round32(round32(round32(X * R) * D) * L) * C)
```

The baseline remains `round32(round32(round32(X*B)*L)*C)`. All complete float-X preimages, R∈[0,1] word intervals, three-witness intersections, public-math predictions and lattice tests remain unchanged. `HYPOTHESIS-BEFORE.json` pins the new code and all original dependencies before scoring. No constants, gains, attack or threshold are fitted.

| Reference cohort | Points | Empty float intersections | Unique necessary lattice word |
| --- | ---: | ---: | ---: |
| F0 calibration | 888 | 0 | 888 |
| Primary makeup transient | 551 | 0 | 551 |
| Primary predicted makeup settled | 1,225 | 0 | 1,225 |

There are no baseline incompatibilities or unsupported-capacity cases. The unrestricted float set has one word at 2,647 points and multiple words at 17. The lattice is a necessary property of the public function in the declared range, not proof that an internal detector ratio was observed. No inferred word is inserted into DSP or used to alter audio.

All actual FATSTACK negative-control failures remain: this order is different from the current wide scalar graph. The independent Python audit in the study root reproduces all preimages/intersections for this and the four original hypotheses. Source/text and local binary hashes are retained. Genuinely new validation is required before promotion.
