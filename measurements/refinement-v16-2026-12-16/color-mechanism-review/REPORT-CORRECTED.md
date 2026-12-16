# Color mechanism review: coupled current state is distinct but constrained

This is a source/prior-evidence review only. No numerical coefficient/control
calculation, audio read, fit, build, render or production change ran. It uses
canonical raw209 from the active worktree, never the stale staging root.

The specific three-coordinate current-state proposal is distinct in the bounded
sources reviewed: store/update `(a1,a2,K)`, then reconstruct `b0=1+K`, `b1=a1`,
`b2=a2-K` at every emitted frame. The earlier V12 shared-unitgain study changed
only target algebra. Its `factor_controls.py` binds `program.target=shared_target`
and calls the unchanged five-element `CoefficientProgram`; `current`, `previous`
and `delta` still contain five independently accumulated coefficients. K was a
temporary target-calculation node, not a retained current coordinate.

Public peaking-EQ algebra motivates the new representation without identifying
the reference's architecture. It can couple numerator evolution to denominator
evolution and makes the old independent-b0 loop walk an inapplicable prediction
for this new state graph. It does **not** establish that the new graph matches
the reference, fixes low Color or is suitable for a runtime candidate.

## Prior coverage and retained failures

| Prior study | What was actually tested | Consequence |
| --- | --- | --- |
| V6 isolated C1 Float DFI/FMA | One constant five-word endpoint matches 98,304 fresh excited samples; C0/C.04 and tiny zero trace remain non-exact | Strong conditional C1 constraint, not an intended target formula |
| V6 target constraints/adjacent BW | Current-correcting and previous-target five-coefficient Float ramps; literal and three adjacent bandwidths | All five-word C1 gates fail; no bandwidth replacement selected |
| V8 Float target / Float target plus Float state | Absolute Double coefficient interpolation with changed target math and optional Float audio | Both fail broader raw-reference gates; not coupled current state |
| V11 own Color wake | Move first snap from raw activation to Color wake | Rejected; no static-grid improvement |
| V12 retained-Double target/previous/delta, Float current | Two independent five-coefficient recurrences | Previous-target version walks b0 by 256 ULP per loop while reference direct b0 is unchanged |
| V12 shared unit-gain target algebra | Shared K in target generation, then the same independent five-current state program | Same b0 walk; does not test current-state coupling |
| V12 callback-local Color clock | Current209 target/interpolation phase becomes callback-local | All five declared broad gates fail |
| V12 fixed unforced Float DFI family | Every stable five-independent-Float stationary denominator under literal-input/conditioned-state assumptions | One denominator fails at relative n134 by four Float steps; silent-first not attempted |
| V13 callback input floor | One general input-floor composition | Rejected by broader/cohort RMS gates |
| V15 fixed unforced explicit-FMA TDF2 family | Different complete fixed-coefficient state realization | Necessary denominator polygon empty at n46; no surviving family |
| V15 current209 Float Color fallback | Preserve unity shortcut and change only non-unity Color audio to existing Float DFI/FMA | Rejected: 8/9 known-data gates fail across 930 complete recordings |

V3/V5's fitted `1+boost,a1,a2-boost+residue` coordinates are effective held-vector
identification parameters. They include an independent residue and are not a
physical K target/current update law. Their existence is related prior work,
not execution of the three-coordinate proposal. The bounded source inventory
is not proof that every semantically equivalent implementation has been found.

## Why a fixed-kernel rejection does not settle coefficient timing

V12 DFI and V15 TDF2 require one fixed coefficient vector common to every tested
sample and signed/full/half stream within a history. If `a1[n],a2[n]` vary, each
sample constrains a different point. Intersecting all strips as though they had
one point can fail even when a time-varying recurrence is physically possible.
Public held knobs do not prove private coefficient stationarity.

Conversely, those failures do not establish coefficient variation. Literal
private input, forcing, state/observation coordinates, rounding graph and
precision remain conditional. The separate V15 feedback-order witness compares only the original DFI and
proposed TDF2 rounding orders. Neither reproduces the exact witness, and no
forcing was evaluated in that study. Forcing and its location remain unresolved
premises rather than an explanation established by that witness. V14's relative period
variation also does not identify its cause.

Because the generic fixed families allowed every stable Float coefficient,
changing only a **stationary** RBJ target formula cannot repair their failed
early recurrence under the same premises. A target/formula alteration would
need independent motivation and would still leave this conditional witness.
The separately prepared V16 local impulse comparison is an appropriate next
discriminator; this review does not prescribe its outcomes or reinterpret
probe/control subtraction as a hidden signal node.

## A pre-output constraint on coupled current state

For a common current pair `(a2,K)` and the declared Float reconstruction,

```
b0 = RN32(1 + K)
b2 = RN32(a2 - K)
r  = b0 + b2 - 1 - a2 = e0 + e2
```

Thus the real DC-identity residual is only the two reconstruction rounding
errors. At the old supported C1 magnitudes `b0∈[1,2)`, `b2∈[.25,.5)`, its
absolute bound is `2^-24 + 2^-26`, subject to the stated RNE Float graph.
The existing V6 findings report approximately `8.34e-7` normalization residual
for the supported C1 held five-word vector, substantially beyond that bound.
This is an important **conditional vector incompatibility**, not a new numeric
fit or a private-coefficient observation. It must be retained rather than
avoided by testing only direct b0 or adding a residue coordinate.

At low Color the denominator DC sum is small, so even small reconstruction
residuals can matter. The representation also changes denominator trajectories;
DC unity alone does not prove a finite-frequency response. All C25 `N0/D0`
diagnostics must therefore be retained. Neither those source ratios nor the
V14 finite-frequency shape is a directly measured DC gain, especially with
upstream high-pass zeros. No claim that coupling fixes C25 is justified.

## Final disposition: no scalar or audio trial

The distinct selected coupled Float-current graph is closed by the conditional
C1 reconstruction residual bound. `FINAL-BOUND-REVIEW.md` gives the short proof:
its maximum residual at the reported C1 magnitudes is half-ULP(b0) plus
half-ULP(b2), approximately7.45e-8, versus the old supported vector's
approximately8.34e-7. No current K, history or update schedule can remove this
per-frame algebraic contradiction under the declared emitted Float graph.

The exact C1 vector remains conditional on its supported Float DFI/FMA endpoint
interpretation. This does not identify proprietary registers or exclude every
time-varying system with an observationally equivalent effective response. It
does reject this selected graph under the established reconstruction used to
motivate its necessary constraint.

No scalar executor, control/coefficient prediction, build or audio trial will
be implemented for this graph. The earlier source-only proposal and declaration
were written before the symbolic closure and remain unexecuted chronology;
they are not an active protocol or authorization. No residue coordinate,
precision alternative or fitted correction is selected. The separate V16 local
impulse study remains the appropriate empirical discriminator for unresolved
conditional stationarity/input/forcing/state effects.
