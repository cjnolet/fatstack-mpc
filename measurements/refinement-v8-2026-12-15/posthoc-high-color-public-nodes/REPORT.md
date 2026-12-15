# Post-hoc public scalar-node probe

This standalone arithmetic probe does not explain the measured high-Color bandwidth offset. Under the pinned Clang flags, upstream scalar `fastlog2(2.f)` with implicit contraction disabled and the adapted explicit-FMA implementation both return **0.999997615814209**, word `1065353176`. Their natural-log wrappers both return **0.6931455135345459**, word `1060205052`. Substituting that natural-log value algebraically into nominal bandwidth 1.893 gives effective standard-log bandwidth **1.8929954473174393**, rather than the approximately 1.893011–1.893014 projections observed in the frozen reference silent-first fits.

At input 2, the mantissa is exactly .5. Multiplying a float coefficient by .5 is an exact binary scaling. Fusing that multiplication with its following subtraction therefore cannot account for a different result in these specific log2 graphs. A different reassociation, constant evaluation, natural-log approximation or processing graph would be a separate hypothesis.

The power nodes differ at Color .75:

| Color | Upstream strict `fastpow(10,.2*C)` | Adapted FMA `pow(10,.2*C)` | Adapted `decibels(4*C)` |
|---:|---:|---:|---:|
| .5 | 1.2588958740234375 | 1.2588958740234375 | 1.2589035034179688 |
| .75 | 1.4125442504882812 | 1.41253662109375 | 1.4125442504882812 |
| 1 | 1.5848617553710938 | 1.5848617553710938 | 1.584869384765625 |

The public `fastlog` function is a float natural-log constant times `fastlog2`. The different direct bit-linear natural-log expression in that public header is named `fasterlog`; it was not substituted into this probe. The upstream power expression and adapted power expression also differ in exp2 operation order, so their difference must not be attributed solely to one FMA.

The v3 trial in `tools/research_sample_linear_v3.py` already included `fatstackMath::pow(10.f,float(gain)*.025f)` as amplitude mode 1 in a 320-configuration cold/history arithmetic study. That is the adapted path, not an established upstream strict path. The v6 target-constraint helper instead compared standard pow, public dB at half gain, and square root of public dB, plus separate hyperbolic alternatives. Its alpha expression used standard log(2); it did not test this joint natural-log interpretation of the new high-Color silent-first measurements. These distinctions prevent presenting an old amplitude option as a new untested general law.

`RESULTS.json` retains the scalar words and algebraic projections of all 18 already-frozen generic fits. The projections `A=sqrt(n1/(2*zeta))` and the corresponding bandwidth assume RBJ structure. The fitted n0/n2 departures remain visible. These quantities are conditional descriptive projections, not original targets or literal coefficient words.

The probe was declared and source/flags/dependencies were frozen before this execution. The motivating fit pattern and related root arithmetic temporaries were already known, so this is explicitly post-hoc, not unseen validation. Fixed literal function calls may be compiler-folded; no scalar/SIMD equivalence or runtime processing implementation is inferred. No constants were fitted, no audio was read or generated, and no DSP, plugin, native audio predictor, source candidate or product change was made.

All copied public headers retain their copyright notices and `COPYING`. `FROZEN-BEFORE-PROBE.json` pins the source-only arithmetic dependencies and command; `RESULTS.json` has SHA256 `a854bebe15170b1b78fdcf5fd7ca86de544efabe499318eff8947aadd2f2f053`.
