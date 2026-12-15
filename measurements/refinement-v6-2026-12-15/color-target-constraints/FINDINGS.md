# C1 target-identity constraints and bounded trajectory checks

No exact Color target generator or replacement bandwidth is supported by this
study. Both declared literal-bandwidth trajectory controls and all three
prebounded adjacent-bandwidth candidates fail the required five-bit C1 endpoint
gate. No candidate is proposed for production, and no reference audio was
rendered during this analysis.

The independently validated, history-specific held C1 coefficient bits are:

```
[1067434512, 3217137456, 1054403484, 3217137456, 1059846624]
[1.2481098175048828, -1.5126705169677734, 0.42367255687713623,
 -1.5126705169677734, 0.6717815399169922]
```

The Color agent/root reports bitwise agreement on 98,304 fresh raw left samples
for that chained-FMA float DFI endpoint. These are held coefficients after the
declared Color1 prime, **not intended target coefficients or a general law**.
The initial two-way b2 ambiguity and later unique-bit validation are retained
in `EXACT-C1-UPDATE.json` and its hashed source results.

## Conditional algebraic information

Exact normalized RBJ identities give:

```
cos(w) = -a1/(1+a2)
A^2 = 1 + 2*(b0-1)/(1-a2)
alpha = A*(1-a2)/(1+a2)
b0+b2 = 1+a2
```

Directly inverting the held endpoint gives approximately 6720.0568 Hz,
A=1.58488416 and effective standard-sinh BW=1.89301519. Its normalization
residual is about 8.34e-7, consistent with the measured nonunity DC response;
the inverse values cannot be read as original target constants.

For a **self-correcting** 32-add coefficient ramp using
`delta=(target-current)/32`, a float held state can stall up to 16 ULP from a
same-binade target. Adding one conservative ULP for target-generation rounding
gives these conditional normalized-real-RBJ ranges:

| Quantity | Conditional range |
|---|---|
| Filter design frequency | 6719.99362–6720.11998 Hz |
| A | 1.584878788–1.584889524 |
| Effective gain | 7.99984211–7.99995979 dB |
| alpha | 0.311156397–0.311159647 |
| Effective standard-sinh BW | 1.89299094–1.89303944 |

Within **those assumptions**, `public_db(gain/2)` is outside the amplitude box
for every float gain state between the deterministic no-snap hold and 8 dB.
`sqrt(public_db(8))` remains barely compatible after the extra rounding ULP;
standard pow requires an intermediate sub-8-dB gain. The public frequency
target 6720.05078125 Hz and nominal 6720 Hz both fit, while their deterministic
no-snap held control frequencies do not. These facts discriminate conditional
target families, not all possible implementations.

Nominal BW1.9 with standard sinh, public fastsinh or public fastersinh does not
enter the alpha box. `EXHAUSTIVE-SINH-BOUNDS.json` examines all 31 float arguments
in an expanded interval, allowing eight argument ULP and 1e-7 absolute sine
slack; all three exclusions persist.

Marginal ranges alone do not establish a coherent target. Intersecting all
five coefficient inequalities with fixed `sqrt(public_db(8))` leaves no ideal
RBJ target inside the strict 16-ULP box. The 17-ULP box admits only a narrow
standard-sinh BW interval near 1.89301717 at the public frequency. That is an
algebraic feasibility interval, **not a fitted replacement constant**. The
unchanged BW1.893 target at that frequency misses held b2 by 174.5 ULP.

## Alternative update law and explicit limitations

The parent identified an important alternative:

```
delta=(newTarget-previousTarget)/32;
current+=delta;  // 32 float additions, without resetting to previousTarget
```

This law can retain cumulative drift of hundreds of ULP. The 16/17-ULP target
box and its associated formula exclusions **do not apply to that general
family**. In particular, this study does not globally rule out the half-gain
public dB function or a nominal bandwidth solely from held coefficients.

Before any bandwidth refinement, a frozen copy of root's `COLOUR` model was
tested with unchanged literal BW1.893 under both update laws. All control math,
96 kHz decay/snap, first-wake timing, target arithmetic and histories were held
fixed. The observed C1 bit differences are:

| Update law | b0 / b1 / b2 / a1 / a2 bit differences |
|---|---|
| target minus current | -32 / +32 / +184 / +32 / +32 |
| new target minus previous target | -352 / +130 / +476 / +130 / +320 |

The first law matches the measured C.04 and high-to-zero C0 feedthrough bits;
the second misses C0 feedthrough by -512 ULP. Neither matches the full C1
endpoint. C.04/C0 full-vector comparisons remain diagnostic because those
coefficient centers have not passed the same exact identification gate.

## Adjacent bandwidth test: exhausted and rejected

Only three floats in or immediately bracketing the previously derived
conditional interval were tested with the frozen target-minus-current family:

```
1.893017053604126
1.8930171728134155
1.893017292022705
```

The first two match a1/b1/b2 but miss b0 by -30 ULP and a2 by -32 ULP. The
third also misses b2 by -4 ULP. All three predict high-to-zero C0 b0=1 rather
than its measured 1.0000019073486328. None passes all five endpoint bits or the
history gate. The search was not widened; no new bandwidth was selected, and
no additional data were rendered.

The near-32-ULP residual split can motivate a future independent discriminator
for initialization/update ordering. It is not permission to adjust a bandwidth
or splice coefficient endpoints into production.

All public fastapprox sources and BSD notices are retained. The initial helper
build omitted its `cast.h` dependency and failed before evaluation; that failure
and the unchanged-header recovery are preserved. Only owned analysis/evidence
files were written. No product/core/skin, Git, device or deployment operation
occurred.
