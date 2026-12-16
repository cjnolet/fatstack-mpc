# Sonic matching investigation — iteration 12

Production remains raw/Desktop0.2.9 and MPC0.2.21. This investigation continues
from `5aad707bcce05f116f78dc4a8e0ceaee29ea62e1`; no new algorithm has been
accepted or installed. Complete raw stereo scores retain prefixes, startup,
automation and tails, without alignment, normalization, fitted gain or sample
corrections. Known selection data and isolated conditional identities do not
establish whole-plugin sonic equivalence.

## Callback timing: complete source trial rejected

The [callback-local Color phase trial](callback-color-phase/REPORT.md) changes
only two canonical source expressions, replacing global32 phase with32 phase
inside each actual processing callback. Coefficient state persists across
callbacks; targets, arithmetic, first snap, controls and other processing are
unchanged. The unfavorable older96k Color-only prototype is explicitly retained
as prior evidence; this is a contextual revisit on the current complete graph.

Freshly compiled canonical control and pinned native209 reproduce all822 actual
H2 golden recordings over1,082,388,776 sample words exactly before the candidate
is scored. All822 candidate recordings are retained. The candidate fails all
five original gates:23 records exceed regression limits, every main automation
cohort mean worsens, and the large delayed44.1k transient remains. Overall mean
RMS increases from `.0003381148003107577` to `.00033841915598942387`FS. The target
maximum increases from `.967933502048254` to `.9679336212575436`FS. The
[independent audit](callback-color-phase-audit/REPORT.md) reports zero
discrepancies. No clock variant is selected afterward.

The [startup audit](startup-host-clock/REPORT.md) separates callback alignment
from global phase. At44.1k, a delayed block63 callback can wake the raw/HP1 chunk
35 frames before the first nonzero input, consuming the32-position HP1 ramp
before audio onset. That behavior is already part of the measured chunk model;
it is not evidence by itself that the HP kernel is wrong. The same raw-counter
annotation is not canonical at48/96k, where the HP targets are static; its
original overbroad labels and separate correction remain preserved. Both
plugins exhibit large delayed block differences, while their first100ms
immediate44.1k outputs are each bit-identical across the compared block sizes.

## Retained-double coefficient state: literal recurrence excluded

The [coefficient-only study](color-state-law/REPORT.md) examines a genuinely
missing storage interaction: double target/previous target/delta with a float
accumulated current. It holds canonical target math, controls, global32 phase,
emission order and first raw snap fixed. Four saved double targets and eight
control convergence checks reproduce exactly before any recurrence prediction.

The double previous-target program predicts a256-float-ULP C1 feedthrough walk
per closed loop, while the directly measured reference feedthrough remains
unchanged. This necessary direct-word contradiction rejects that literal
program without a whole-model trial. All22 outcomes across11 histories remain
recorded. Source-only drift at Color25 is not measured agreement or a target to
copy. No fitted bandwidth or per-setting/history coefficient table is added.

## Finite-precision scalar instrument

The [new exact scalar feasibility study](color25-instrument/REPORT.md) derives
common real rounding cells and exhaustive Float preimages of known quarter/
eighth scalar outputs. Its48 synthetic FloatDFI/floor cases pass. Some valid
Float cases fail the old matched-zero sign statistic because a tiny floor
rounds away in excited words; this does not retroactively pass the original
V11 gate or authorize extraction from it.

All327,680 selected retained C1 word pairs satisfy the new scalar compatibility
condition. These are known feasibility data. A compatible real cell admits
non-Float binary64 values; the predicate does not establish a Float node,
linearity, isolation, coefficient words or the reference's forcing mechanism.
Signed-zero/subnormal/FTZ ambiguity remains explicit. The exact public guard
prediction for Color25 is117.04457092285156Hz, word `0x42ea16d2`.

## Shared unit-gain algebra: direct contradiction remains

The [shared-factor RBJ study](color-shared-unitgain/REPORT.md) passes its
baseline and independent rational/algebra guards. All 41 inspected held Float
vectors still equal the preceding rejected state program, including its
unobserved 256-ULP feedthrough walk per loop. This closes that one operation
graph without a whole-model trial or another target-algebra choice.

## Fresh Color25 measurements: usable instrument, incomplete sonic match

The [24-condition direct study](color25-direct-ftz/REPORT.md) measures both cold
and eight-second silent-first startup, quarter/eighth Gain, signed/full-half
left probes, and fresh Color-zero negative controls. Complete raw recordings
include every prefix, prime, no-op event and tail.

The first native-only study fails 1,564 late-tail scalar inversions under its
gradual-underflow assumption. Its source, recordings and failure remain
unchanged. A [separate exact arithmetic extension](color25-ftz-math/REPORT.md)
retains gradual, flush-after-rounding and flush-before-rounding alternatives,
all signed-zero/subnormal ambiguities, and the corrected minimum-normal
boundary. The successor adopts the same 24 native predictions by hash as known
feasibility data. Actual H2 matches them over 30,740,208 sample words exactly.

All ten declared instrument gates pass in the reference, independently
reconstructed by the [corrected auditor](color25-ftz-audit/REPORT.md). All
327,680 probe scalar pairs are compatible; all three scalar models remain
globally possible. No private arithmetic mode, Float state, literal isolated
input, stationarity or forcing mechanism is established. The auditor's narrow
event-decimal adapter was declared after H2 metadata was known; the original
failure and this chronology are retained.

Full raw agreement remains false: 20 of 24 conditions exceed the 1e-6 FS peak
criterion, four pass, and none is byte-exact. Worst complete peak error is
0.00026293090922990814 FS; worst complete RMS is 0.000033034286356763445 FS.
Passing the instrument gates does not turn these audio failures into passes.

## Generic Float filter: fixed early family is empty

The [generic five-coefficient identification](color25-kernel/REPORT.md) allows
independent numerator and feedback coefficients, with no RBJ target formula or
fitted ULP box. Exact rational necessary strips begin with the full stable
triangle; complete finite-Float inverses and full early recurrence checks
retain every surviving tuple and tie. The source and limits were frozen before
execution. A failed compiler-header build and its environment-only correction
remain recorded separately.

Both complete synthetic identification controls pass and retain all three ties
including each known truth. Independent rational arithmetic verifies every
early tie, all 4,072 necessary strips, 339 denominator dispositions and inverse
endpoint evidence before reference identification.

The actual cold-history necessary bounds admit one stable Float denominator
pair. It fails the fixed zero-input recurrence at probe sample 134: predicted
word `0x2f7a5b5e`, observed `0x2f7a5b5a`, a four-ULP difference. The declared
family is empty before any numerator search. Execution stops; silent-first is
not attempted, no early lock exists, and no tail scoring or fresh validation
uses a selected coefficient vector. This rejects this conditional stationary
Float DFI/FMA model with literal zero input. It does not distinguish time-varying
coefficients, other arithmetic/state, or unknown forcing. None of those
alternatives is promoted by this failure.

The32 off-grid benchmark settings and reserved C.067 dense recordings remain
unused for tuning. Canonical raw source SHA256 remains
`094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`;
the accepted Gain mapping, approved layout,17 MPC IDs and installed device are
unchanged. The checkpoint preserves source, exact failure receipts and all
full raw scores. Large JSON/JSONL evidence uses lossless deterministic archives;
the [closeout guide](closeout/README.md) describes original-path restoration.
