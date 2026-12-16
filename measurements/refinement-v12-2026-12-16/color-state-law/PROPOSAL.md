# Retained double-target Color update: prior audit and bounded next calculation

The precise missing interaction is **double target, double previous target and
double delta, with only the running coefficient rounded to float after each
addition**. The old v3 double-formula trial rounded its target into float before
computing a float delta. The v6 previous-target-difference trial retained float
target/previous-target/delta/current and used float audio. Neither is this
retained-double program. This is a missing precision interaction in a known
family, not evidence that it is the reference's mechanism.

The target remains canonical raw209
`094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`
from the active worktree. The stale staging root source is never substituted.
No new source candidate, build, plugin/DSP load, reference/audio output,
coefficient prediction, product/Git/UI/device change occurred in this prior
audit. Numerical control/coefficient work requires a separate pre-output
source/dependency/history freeze. The root owns actual experiments.

## Why this question matters after V11

The accepted benchmark's existing static grid has27 conditions above.01 FS;
all use Color25. At96 kHz, immediate F0/C25/G+36 remains a large failure even
without high Fatness. V11's isolated first-Color-own-wake variant leaves all750
static recordings byte-identical to baseline and is rejected on its original
822-record gates. A startup snap-only change cannot be credited with repairing
that persistent slice.

The current absolute double interpolation forgets coefficient initialization
once subsequent targets replace both endpoints. In contrast, a rounded
incremental current can retain an endpoint difference. The distinction needs a
single general program, evaluated across known histories, not a Color25 endpoint
or parameter correction.

## Exact prior coverage

| Source/trial | Target calculation/storage | Delta/current | Audio/clock distinction | Status |
| --- | --- | --- | --- | --- |
| Canonical209 | Double RBJ target and two double interpolation endpoints | Absolute double FMA interpolation | Double Color audio; global32; per-sample float controls | Current baseline |
| v2 helper / v3 calc0+mode1 | Double formula rounded into float target | Float `(target-current)/32`; repeated float additions | v3 double audio with old non-explicit-FMA expression and old activation | Already executed; not a new proposal |
| v4 accumulated branch | Float target calculation/storage | Float delta/current | Double audio; extra nonzero-Color initialization | Already executed; coupled failures/stability limits retained |
| v6 float-state-only | Canonical double target/absolute interpolation | Double endpoints | Float DFI/FMA audio | Already executed, rejected |
| v6 RAMP | Float target | Float target-current delta/current | Float DFI/FMA; own first Color wake | Already executed, rejected |
| v6 previous-target delta | Float target and float previous target | Float `(T-P)/32`; float current additions | Same v6 float math/audio and first-wake policy | Already executed, rejected |
| v8 H1 / H2 | Float target, double absolute interpolation | No accumulated coefficient endpoint | Double / float audio respectively | Both rejected |
| v11 own Color wake | Canonical double formula/interpolation/audio | No new accumulation | Only first snap moves from raw activation to own stage wake | Rejected; all750 static outputs unchanged |
| Proposed retained-double current-correcting control | Double target and delta | Float current after double addition | No clock/audio change | Exact interaction unbuilt; conditional fixed-target bound already excludes known C1 endpoint |
| Proposed retained-double previous-target difference | Double target, previous target, delta | Float current after double addition | No clock/audio change | Exact interaction not found in audited sources; no new predictions yet |

`PRIOR-AUDIT.json` records the executed v3 configurations, named source hashes,
literal type/update checks and a bounded source search. Absence of an exact
source match is bounded evidence, not a proof against every equivalent program.

## Precise candidate program for coefficient-only feasibility

Only two recurrences should be compared, with one fixed target calculator and
clock program. The current-correcting recurrence is a negative control; the
previous-target recurrence is the missing interaction. Do not cross either
with a bandwidth, amplitude, normalization, trig or clock grid.

State is `float C[5]`, `double T[5], P[5], D[5]`, plus the unchanged float
frequency/gain controls and global frame counter. Reset all coefficient vectors
to identity and delta to zero. For each sample:

1. Apply that frame's public controls, then run the canonical float FMA smoothers
   for frequency and gain with the measured per-rate decays. Preserve the
   `next==state ? target : next` control stagnation snap.
2. At global `frameCount & 31 == 0`, calculate T using canonical double
   `colorFilter`, including its explicit double FMA numerators, standard
   amplitude, BW1.893, normalization and zero-gain RBJ calculation. Keep T in
   double. Set either `D=(T-double(C))/32` or `D=(T-P)/32` in double; then set P=T.
3. On the declared first raw-activation frame, evaluate the same target from
   this sample's already-smoothed controls and atomically set T=P=that result,
   C=float(T), D=0. Do not change its epoch to first positive Color, first
   sample, first host call, or Color's own first wake in this calculation.
4. Emit the current float coefficients promoted to double, then perform exactly
   `C=float(double(C)+D)` once. The current coefficient is used before the add.
   Do not round T/P/D into float and do not snap C at the32-sample endpoint.
5. Keep the global frame counter and all control/target/current updates running
   through silence. The coefficient calculation reads no audio and does not
   introduce any hypothetical forcing or change audio-state gates.

This separates control stagnation snapping, first-activation initialization and
32-frame endpoint snapping. The first two remain declared operations; the last
is absent. A coefficient-only simulation must not claim that its chosen
activation frame proves private host activity.

At a settled target, the current-correcting graph can retain only about16 float
ULP of same-binade error. Its unchanged canonical C1 target already lies35–73
ULP from four coordinates of the supported conditional cold C1 vector. Keeping
the delta in double does not evade that bound. A previous-target-difference
graph has D=0 once target updates cease; its accumulated drift is therefore not
subject to the same16-ULP bound. That is the substantive distinction to test.

## Call phase and order ledger

Keep the first feasibility calculation at the existing global32 epoch, with
controls updated before target evaluation and current used before addition.
v3's per-host-call phase study, the old32/64 schedule study, v7 first-active
clock reset and first-snap removal already cover different timing ideas under
their stated older graphs. V11 own-wake is now an isolated negative result on
the current graph. Root's separately prepared V12 callback-phase trial owns
that new current209 composition; it must not be bundled into a storage test.

Rounding targets and deltas, resetting the current to each previous target,
computing D after an emission, adding before emission, clearing D on a host
call, suspending updates during sleep, and changing first-wake P initialization
are different algorithms. List their semantic distinctions before considering
one; do not choose a phase/order after seeing coefficient agreement. No
call-phase or before/after-add grid is recommended here.

## Predeclare the finite calculation before execution

A useful initial coefficient-only lock would include canonical target/control
positive controls from the saved v7 static inspection, then:

- The known C1/96 kHz immediate2.5-second endpoint.
- The exact immediate/no-loop, delayed.75-second/no-loop, one-loop and four-loop
  timelines from v6, preserving their public no-op events. Direct b0 words and
  other equation-center status must remain distinct.
- C25 cold and eight-second-delayed activation at44.1/48/96 kHz, with fixed
  coefficient observations relative to first activity and after settling. These
  are source predictions without measured coefficient words or audio accuracy.
- A C1 eight-second-delayed control, reported strictly as a prediction. V11's
  failed matched-zero sign gate remains failed and supplies no extracted vector.

The port must specify exact float arithmetic, not approximate FMA with ordinary
Python multiply/add. A standalone calculation may use the public C `fmaf` and
double standard math functions or an exactly rounded integer implementation;
it must not load any plugin/native audio renderer. Before interpreting any new
recurrence output, require byte/word reproduction of the saved canonical
target/control positive controls. Preserve failure if the port differs; do not
tune operation order after scoring.

Record all target/current/delta/previous-target types, target bits, held current
bits, finite/stability margins, DC cancellation sums and whole-history
comparisons. No effective audio fit, coefficient endpoint fit, fitted bandwidth,
gain/alignment correction, setting table or holdout consumption is permitted.
Existing C1 constraints are conditional on their supported float audio kernel;
coefficient feasibility is not whole-plugin identity or a new production result.
Any later audio candidate requires its own immutable source/build and complete
raw existing-data gates, followed by genuinely fresh validation if it survives.
