# Shared unit-gain RBJ algebra: necessary C1 checks still fail

The single shared-K factorization passes its baseline and independent algebra
guards but leaves the known C1 feedthrough contradiction unchanged. It predicts
a256-float-ULP b0 walk per loop, while the reference's direct b0 is unchanged
across zero, one and four loops. Both necessary C1 gates fail. This graph does
not justify a whole-model audio trial; no order, parameter or target adjustment
follows this result.

## Frozen execution and controls

Source, operation order, dependencies, guards and the existing11 histories were
frozen before any new shared-algebra output at SHA256
`25c8e5fc1b26d1bbafa6b7653f3c3f6ff0d8619b604cadc093b278f19cd2bf24`.
Root reviewed the graph and supplied the matching execution receipt. The
original canonical calculator reproduced all four saved target coefficient
vectors in binary64 and all eight control convergence counts exactly before
the intentional target binding.

All seven independent shared-algebra guard points pass:

- Exact rational equivalence to the normalized RBJ formula and the real
  `b0+b2=1+a2`, `b1=a1` identities.
- Independent integer-rational operations with RNE binary64 after each named
  operation reproduce every alternative target word.
- Exact IEEE target identity at gain0, with b0=1, b1=a1 and b2=a2.
- Finite values and strict Jury stability at the declared guard points.

The alternative was not required to reproduce canonical target bits. Its
rounding distinction was the hypothesis. The target's binary64 DC-identity
residual is retained: the C=.11 guard at44.1k has−2^-53, at96k+2^-53, and the
other five guard points zero. Thus the real shared identity is preserved while
finite arithmetic can retain a tiny residual; no residual was forced away.

The actual fixed suffix is `u=alpha/A`, `s=1/(1+u)`, `a2=(1-u)*s`,
`K=((A*A-1)*u)*s`, `b0=1+K`, `a1=b1=(-2*cosine)*s`, `b2=a2-K`, with each named
operation in binary64 and no suffix FMA or reassociation. The same hash-pinned
previous-double-target/float-current state program, FMA controls, clocks,
first raw snap and absent32-frame endpoint snap remain intact for all histories.

## All necessary C1 outcomes

| C1/96k history | Observed direct b0 word | Shared-algebra prediction | Difference |
| --- | ---: | ---: | ---: |
| Immediate, no loop | 1067434512 | 1067434513 | +1 |
| Delayed.75s, no loop | 1067434509 | 1067434524 | +15 |
| Immediate, one loop | 1067434512 | 1067434769 | +257 |
| Immediate, four loops | 1067434512 | 1067435537 | +1025 |

`all4_old_direct_C1_b0_words_exact` and
`no_unobserved_b0_walk_across_declared_loops` are false.
`all_frozen_inspection_vectors_finite_and_stable` is true. The direct b0
counterexample remains independent of the weaker status of other loop
equation-center coefficients. Their full vectors and statuses are retained;
no new coefficient extraction or audio-kernel interpretation is introduced.

All11 final held float vectors match the previous normalized-numerator/double-
previous-target program. `COMPARISON-TO-PRIOR.json` additionally compares every
frozen inspection frame and records both binary64 targets and deltas. This
comparison does not claim equality at unrecorded intermediate coefficient or
audio samples.

## C25 and silent-first predictions

The final C25 cancellation sums remain unchanged. D0=`1+a1+a2` and
N0=`b0+b1+b2` below are expressed in2^-24 units. Ratios are source coefficient
diagnostics, not measured target values or product DC responses.

| Rate | History | D0 / N0 | N0/D0 |
| --- | --- | --- | ---: |
| 44100 | Cold | 4739 /4420 | .932686220722 |
| 44100 | First activity after8s | 4616 /4616 | 1 |
| 48000 | Cold | 3789 /3342 | .882026920032 |
| 48000 | First activity after8s | 3900 /3901 | 1.00025641026 |
| 96000 | Cold | 692 /20 | .0289017341040 |
| 96000 | First activity after8s | 980 /980 | 1 |

The eight-second C1 prediction also stays unchanged. No observed silent-first
vector is supplied: V11's failed matched-zero sign gate remains failed and no
extraction occurred. The new C25 reference instrument remains separate work.

Small binary64 target changes are real and recorded. At the held C1 point b2
changes by+5.551115123125783e-17; at C25/48k b0 and b2 change by
−2.220446049250313e-16 and−1.1102230246251565e-16; at C25/96k b0 changes by
−2.220446049250313e-16. These changes do not repair the observed held coefficient
drift in this frozen program. This does not rule out every algebraic realization;
it closes this one operation graph without selecting another after results.

## Evidence and containment

[FACTOR-RESULTS.json](FACTOR-RESULTS.json), SHA256
`213d1f4da818ebb57e18f96bf9d2c2954230d2d369218a0d852fc84de9245ce0`,
retains all11 histories, every inspection, old C1 comparisons, finite/stability
flags and both target vectors/deltas. The baseline and independent guard
receipts are separate. `FINAL-AUDIT.json` verifies frozen dependencies and the
comparison to the closed prior graph.

Only standalone public scalar math and coefficient/control calculations ran.
No audio was read/written, no native DSP/plugin library or compiler ran, and no
candidate, fit, correction, product/Git/UI/device change occurred. Earlier
rejected graphs and their output hashes remain unchanged.
