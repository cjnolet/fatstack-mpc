# Exact-R scalar hybrids: partial improvement, no closure

The existing H1 standard-float-log2/public-exp2 hybrid reduces active-point
distance RMS by about 63.8% on this reused F0 key identification cohort. It
improves 636/642 active points, ties six and regresses none. It still matches
**0/642 active reference-compatible R sets exactly**. This is partial numerical
improvement, not identification of the reference implementation or closure.

The original near-full-closure gate remains failed. No source/audio candidate,
fit, new DSP/reference recording, threshold change, Git or device action results
from this screen. Root owns any separately frozen whole-model trial.

## Frozen scope and controls

Freeze `d7ede6daad85d1d812ec23330530109fe62d5dacb26d8c522438ebb233ff34ad`
pins the script, exact reference/source operands, owned traces and the unchanged
existing scalar helper before scalar evaluation. All 35 dependencies remain
unchanged after completion.

The ratios use the fixed source envelope/threshold and normalization
`E/(T*P²)` in binary64, followed by the unchanged FLTMAX clamp/float cast and
original unity branch. Before any reference scores are interpreted, H0 matches
all **4,998/4,998 traced source R words exactly**. The helper is the existing
`power-standard-log/scalar.cpp`/dylib, with no new formula or compilation.

The five formulas retain the previous exact literals and precision:

| Variant | Scalar formula for active compression |
| --- | --- |
| H0 | publicPow(float ratio, −.9f) |
| H1 | publicExp2(−.9f × float standard log2) |
| H2 | publicExp2(float(−.9 × double standard log2)) |
| H3 | publicDecibels(−18.f × float standard log10) |
| H4 | publicDecibels(float(−18. × double standard log10)) |

Distances are dimensionless R distance to the exact conditional reference word
union. They are not audio-sample FS errors or fitted corrections. Every one of
the 4,998 original query rows, every variant and every regression/tie is retained.

## Active cohort

| Variant | Exact set membership | Mean distance | RMS distance | Maximum distance | Improve / regress / tie vs H0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| H0 | 0/642 | 3.4390765930e-5 | 3.4853200655e-5 | 6.8664550781e-5 | 0 / 0 / 642 |
| H1 | 0/642 | 1.1065203081e-5 | 1.2612716540e-5 | 4.9591064453e-5 | 636 / 0 / 6 |
| H2 | 0/642 | 1.1074115925e-5 | 1.2620092394e-5 | 4.9591064453e-5 | 636 / 0 / 6 |
| H3 | 1/642 | 1.1080150664e-5 | 1.2626825631e-5 | 4.9591064453e-5 | 636 / 0 / 6 |
| H4 | 0/642 | 1.1085999718e-5 | 1.2627246571e-5 | 4.9591064453e-5 | 636 / 0 / 6 |

All variants match all 4,356 inactive points, whose distances remain zero. H1's
all-point RMS is 4.5204120464e-6 versus H0's 1.2491427013e-5; exact all-point
membership remains 4356/4998. Inactive points do not conceal the active failure:
the complete active cohort remains separately reported above.

H1 has the lowest mean/RMS distance among the four hybrids on this finite reused
cohort; the differences among H1–H4 are small. No new variant is added and no
constant or function is fitted to those rankings. The prior study's failed
near-full gate and every prior regression remain intact.

`RESULTS.json` includes all-point/active/inactive aggregates by rate, Gain and
each rate/Gain job, plus all 4,998 rows and exact reference unions.
`FINAL-AUDIT.json` verifies the frozen source/helper/operands unchanged and H0's
exact positive control. The shared-left/uncompressed-low/all-float reference
graph remains conditional, and the identification domain was selected after
the original cold-native guard failure. Raw whole-model benefit, broader
regressions, performance and independent validation require separate work.
