# Conditional Color1 coefficients and float kernel

The chained float-DFI/FMA kernel with the coefficients below reproduces all
98,304 raw left-channel samples of three new isolated Color1 waveforms at both quarter and
eighth Gain. It does not yet identify a Color target/update law, the .04/C0
endpoints, other rates/histories, or the tiny zero-history forcing.

| Coefficient | Float value | Float bits |
|---|---:|---:|
| b0 | 1.2481098175048828 | 1067434512 |
| b1=a1 | -1.5126705169677734 | 3217137456 |
| b2 | .42367255687713623 | 1054403484 |
| a2 | .6717815399169922 | 1059846624 |

The tested recurrence is
`fma(-a2,y2,fma(-a1,y1,fma(b2,x2,fma(b1,x1,b0*x))))`, with float input,
coefficients and state. No output gain is fitted; known power-of-two Gain bins
and the independently validated causal guard retain the isolated path.

This is a separate bounded experiment following the completed FIR/AR2 study.
b0 is pinned by signed binary feedthrough. Under b1=a1, the first impulse
sample gives a1 from y1/(delta-y0); the n3 recurrence constrains a2 and n2
constrains b2. Paired odd responses reduce common tiny zero-history bias for
identification. They do not replace the complete raw zero/positive/negative
comparisons, which remain recorded separately.

The declaration precedes search scores. Its local neighborhoods are a1±4 ULP
around the paired-odd center, a2±8 ULP around the n3 inversion for each a1,
and b2±2 ULP around the n2 inversion for each pair. There are 765 strictly stable
candidates per endpoint. No previous AR center, arbitrary gain, target grid,
additional kernel form or widened neighborhood is used.

At C1, two adjacent b2 values tie on every scored full/half impulse odd sample;
their other coefficients agree. Both were frozen, with .04/C0 minima and fixed
identity controls, before new seed2026121573 waveforms were generated. The
initial lexicographic lock and complete tie-family lock are both preserved.

Fresh sustained multisine/noise, chirp+DC and binary-level waveforms retain
the same declared guard/history and full16384-sample endpoint boundaries.
All new causal gate/scalar checks pass. Candidate381 is exact for all six C1
excited recordings: literalzero state, no injected forcing, no trimming,
alignment, fitted scalar or additive-zero adjustment. Candidate382, differing
only in b2 bit1054403485, fails with maximum1.02318e-12 FS. This disambiguates
the impulse tie within the declared family; no coefficients changed afterward.

The .04 candidate is not exact (maximum6.48754e-10 on these new waveforms).
The C0 candidate is not exact (5.05395e-10), and its selected a1 lies on the
declared neighborhood edge. Both b1=a1 and the inferred centers remain
hypotheses there. Their complete results and every failure remain in REPORT.md,
fresh-results.json and fresh-metrics.csv. No endpoint lookup is proposed.

Tiny zero-history behavior remains explicit: its literalzero-state prediction
has nonzero residuals, while adding a fixed measuredzero trace spoils eight
otherwise exact C1 samples by up to3.46945e-18 FS. The zero trace is a
diagnostic, not an inferred forcing law or production correction. Exact C1
claims apply to the stated excited conditions only.

SUPPORTED-C1.json records the supported conditional coefficients/kernel and
the new-waveform proof. NEIGHBORHOOD.json and search-results.json retain every
declared candidate and score. All model/source/input/reference hashes and
unmodified locks are checked by the provenance script. No production/core/UI,
Git, installation or device operation occurred.
