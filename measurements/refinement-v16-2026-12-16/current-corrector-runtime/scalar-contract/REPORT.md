# Retained double-target coefficient calculation: no full-model trial supported

The newly tested double-previous-target/float-current program produces retained
Color25 coefficient drift, but contradicts the existing direct C1 loop
feedthrough observations. It predicts a256-float-ULP b0 increase per completed
loop. Reference b0 stays unchanged across zero, one and four loops. This
specific frozen program does not justify a whole-model audio trial. No target
formula, bandwidth, endpoint, setting correction or production candidate was
selected.

The current-correcting double-delta/float-current negative control also misses
the supported conditional C1 vector, as the prior fixed-target bound predicted.
Both algorithms and every outcome remain in the results. Their failures do not
exclude every possible retained-double target/state program; they reject these
specified arithmetic, initialization and clock choices.

## Scope, freeze and exact positive controls

This is finite control/coefficient arithmetic only. No WAV was opened or
written, no plugin or native DSP/audio renderer was loaded, no compiler was
invoked, and no product/Git/UI/device file changed. Public standard math is
resolved through Python `math` and the process's public `fmaf`; no owned DSP
library is used. The canonical source remains raw209
`094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`.

The algorithm, source, old operands and11 histories were frozen before any new
control/coefficient output:

- Freeze: `b046fb89040e580c4eb06e3f4809c4295d3e37bbc6ac848b132e70c8f127647f`.
- Root reviewed the source/math and supplied a receipt bound to that freeze
  before execution.
- All four saved canonical targets reproduce their full binary64 coefficients
  and float control-target words exactly: C=.11 at44.1/48/96 kHz and C1 at96 kHz.
- All eight saved control-convergence update counts reproduce exactly, covering
  C0/C1 initial extremes, the three rates and the declared stagnation snap.
- These checks precede the new recurrence calculations. None was relaxed or
  changed after seeing results.
- [CONTROL-RESULTS.json](CONTROL-RESULTS.json), SHA256
  `5463005acf123880b62dade9ecb9ad31e2bc6ec021c3fb24153418a0ad97401b`,
  retains all22 graph/history results, intermediate inspection states and exact
  fixed-state skips. All frozen source/operand hashes remain unchanged.

These are existing-data hypothesis checks, not unseen validation. Successful
port controls establish the stated arithmetic reproduction; they do not prove
the reference's hidden target or universal cross-compiler intermediate bits.

## Exactly two specified recurrences

Both algorithms keep the canonical double RBJ target calculation, standard
amplitude/math, BW1.893, normalization and explicit numerator FMAs. Frequency
and gain controls retain float FMA updates, measured decays and the
`next==state` stagnation snap. Target updates use the global32-frame epoch;
controls update first and the current coefficient is used before its addition.
Controls, target and current continue through silence.

State is float current C, double target T, double previous target P and double
delta D. On each32-frame target update:

| Graph | Double delta |
| --- | --- |
| Current-correcting negative control | `(T-double(C))/32` |
| Missing previous-target interaction | `(T-P)/32`, then P=T |

After emitting the current coefficients, both do exactly
`C=float(double(C)+D)`. Target and delta are never rounded into float. The
declared first raw activation sets T=P=the newly calculated target, C=float(T),
D=0. There is no32-frame endpoint snap, host-call clock reset, new sleep policy,
zero-gain identity shortcut or audio-state change. The fixed-state skip stops
before every public event, activation and inspection and is used only when all
non-counter states, including P and D, are provably fixed.

This is distinct from old v3's double-formula-to-float-target calculation and
v6's fully float previous-target accumulator. The [prior audit](PRIOR-AUDIT.json)
and [proposal](PROPOSAL.md) preserve those executed/rejected families and their
precise differences. No old trial is relabeled as a new success.

## C1 anchors: a direct loop contradiction

The immediate/no-loop calculation is unchanged between2.5 and5 seconds in both
programs. All controls have reached the exact canonical targets6720.05078125 Hz
and8 dB. Direct reference b0 words below come from the passed original
quarter/eighth, signed/full/half causal study. Other loop coefficient columns
are conditional equation centers and retain that weaker status.

| C1/96 kHz history | Observed direct b0 word | Current-correcting prediction | Previous-target prediction |
| --- | ---: | ---: | ---: |
| Immediate, no loop | 1067434512 | 1067434513 | 1067434513 |
| First wake after.75s, no loop | 1067434509 | 1067434524 | 1067434524 |
| Immediate, one loop | 1067434512 | 1067434513 | 1067434769 |
| Immediate, four loops | 1067434512 | 1067434513 | 1067435537 |

The previous-target program predicts b0 changes of+256 and+1024 ULP relative to
its own no-loop result. The corresponding measured changes are zero. This is
a component-specific counterexample; it does not depend on interpreting the
uncertain b2 centers as exact words. The reference's later impulse response does
change across loops, so unchanged b0 still must not be generalized to an
unchanged full vector.

For completeness, the full predicted-minus-observed word differences are below
in `[b0,b1,b2,a1,a2]` order. These are differences of raw uint32 words; a positive
raw-word difference for a negative coefficient has the opposite numerical
direction. The immediate/no-loop vector is the independently supported
conditional float-DFI/FMA vector; the remaining non-b0 loop values are equation
centers, not exact five-word requirements.

| History | Current-correcting word differences | Previous-target word differences |
| --- | --- | --- |
| Immediate, no loop | `[1,33,69,33,64]` | `[1,289,-96,289,480]` |
| Delayed.75s, no loop | `[15,26,57,26,59]` | `[15,26,57,26,59]` |
| Immediate, one loop | `[1,33,73,33,64]` | `[257,33,-1272,33,192]` |
| Immediate, four loops | `[1,33,55,33,64]` | `[1025,-735,-4830,-735,-672]` |

The eight-second C1 source prediction gives the same held vector in both
algorithms as their.75-second-delayed prediction:
`[1067434524,3217137491,1054403554,3217137491,1059846697]`.
No measured silent-first coefficient vector is claimed. V11's matched-zero sign
gate remains failed, and no extraction or fixed-kernel audio prediction was
performed on those recordings.

## C25 source predictions: substantial drift, no measured target claim

The declared public frequency calculation reaches117.04457092285156 Hz and
the gain control reaches2 dB at C25. All held vectors in the table are finite
and strictly stable at the frozen inspection time2.5 seconds after activation.
This is not an audio or full-trajectory stability test.

Cancellation sums use units of2^-24: D0=`1+a1+a2`, N0=`b0+b1+b2`.
The ratio is N0/D0 of the coefficient vector, not an observed audio DC gain;
the product's high-pass stages also prevent a direct DC observation.

| Rate | History | Current-correcting D0/N0 | Ratio | Previous-target D0/N0 | Ratio |
| --- | --- | --- | ---: | --- | ---: |
| 44100 | Cold | 4643 /4612 | .993323282361 | 4739 /4420 | .932686220722 |
| 44100 | First activity after8s | 4616 /4616 | 1 | 4616 /4616 | 1 |
| 48000 | Cold | 3917 /3918 | 1.00025529742 | 3789 /3342 | .882026920032 |
| 48000 | First activity after8s | 3900 /3901 | 1.00025641026 | 3900 /3901 | 1.00025641026 |
| 96000 | Cold | 948 /980 | 1.03375527426 | 692 /20 | .0289017341040 |
| 96000 | First activity after8s | 980 /980 | 1 | 980 /980 | 1 |

The missing precision interaction can therefore create a large retained
low-frequency difference, particularly at96 kHz. That demonstrates a numerical
mechanism's capacity, not agreement with the reference. There is no measured
unique C25 vector in this experiment, no audio score, and no basis for choosing
the predicted endpoint as a correction. The independently prepared C25
instrument owns its distinct scalar-cell feasibility and any later actual
measurements.

## Consequence for the next task

Do not build a whole-plugin candidate from this literal previous-target
program. It already misses an existing direct feedthrough constraint and walks
in a coefficient the reference holds fixed across the declared loops. Do not
retune bandwidth, amplitude or a coefficient to repair that counterexample.
The current-correcting program remains a negative control, with the old
conditional fixed-target16-ULP reasoning intact.

A different graph would need an independently motivated operation or state
transition and a fresh pre-output declaration. Reordering calls, changing
first-wake P initialization, suspending updates during sleep, rounding delta
into float or changing target math are separate hypotheses. Their existence
does not rescue these results. Root's callback-phase experiment and the C25
instrument remain separate work; this calculation consumes neither new audio
nor the sealed off-grid/.067 data.
