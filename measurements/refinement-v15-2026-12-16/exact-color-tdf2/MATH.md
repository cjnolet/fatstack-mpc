# Exact TDF2 graph and complete necessary constraints

All symbols below represent IEEE binary32 words. `RN` is gradual-underflow
round-to-nearest-even and `FMA` rounds one exact multiply-plus-add once.
Coefficient order is `(b0,b1,b2,a1,a2)` and literal state is `(s1,s2)`.

```
y   = FMA(b0,x,s1)
s1' = FMA(-a1,y,FMA(b1,x,s2))
s2' = FMA(-a2,y,RN(b2*x))
```

The native microkernel and exact rational implementation both execute this
true two-state graph. They do not merely reverse two operations in a DFI
renderer. Literal default state is `(+0,+0)`, independently of measured output
history. With known last two literal inputs and observed Float outputs, exact
post-history state is reconstructed as:

```
t2 = FMA(-a2,y[-2],RN(b2*x[-2]))
s1 = FMA(-a1,y[-1],FMA(b1,x[-1],t2))
s2 = FMA(-a2,y[-1],RN(b2*x[-1]))
```

For literal zero preceding inputs and normal required targets, the necessary
normal-value shorthand is `s1=FMA(-a1,y[-1],RN(-a2*y[-2]))`,
`s2=RN(-a2*y[-1])`. Omitted feedforward signed-zero terms can alter zero-state
signs. Consequently full graph membership and arbitrary-tail scoring always
use the complete five-coefficient reconstruction, not that shorthand. The
shorthand is used only for normal-target inverse values. Explicit positive and
negative feedforward zero controls distinguish these from literal defaults.

After an impulse at n0 and zeros afterward, for n≥3 every required normal output
satisfies:

```
y[n] = FMA(-a1,y[n-1],RN(-a2*y[n-2]))
```

The feedforward zero additions cannot change a nonzero normal target's numeric
word. Write `u=y[n-1]`, `w=y[n-2]`. Strict stability gives `|a2|<1`, so the first
rounded product has error bounded by
`E = 2^-24*|w| + 2^-150`, using the global RNE relative-plus-subnormal bound.
If `[L,U]` is the exact output rounding cell, conservatively closed for this
necessary bound, then:

```
-U-E <= a1*u+a2*w <= -L+E
```

This is derived afresh from the a2 product, not the V12 DFI bound using the a1
product. Start with the full closed Jury triangle with vertices `(-2,1)`,
`(2,1)`, `(0,-1)`; clip by both exact rational halfplanes for every n3..511
of all four signed/full-half streams. All polygons and strips are logged.
Coordinate extrema give complete enclosing binary32 rank intervals. Enumerate
every pair, then apply strict Jury stability and the exact reduced recurrence.
A rectangle can overinclude candidates; no fitted ULP box can exclude them.

For each surviving denominator, numerator preimages use the following complete
monotone maps at normal targets, with A the signed impulse amplitude:

```
n0: FMA(b0,A,s1pre)
n1: FMA(-a1,y0,FMA(b1,A,s2pre))
n2: FMA(-a1,y1,FMA(-a2,y0,RN(b2*A)))
```

Each map is monotone over the whole finite Float rank domain; negative A reverses
the order. Exact target equality is searched by lower/upper binary boundaries.
Normal targets make numeric equality equivalent to word equality, including
coefficient ±0 alternatives. With `|A|≤2^-17`, finite coefficient products and
bounded feedback observations cannot overflow this inverse map. Nonfinites
elsewhere stop explicitly. Both zero words remain candidates when applicable.
Earlier normal targets are fixed before later maps; `b1=a1` is never imposed.
Every assembled tuple is checked through the full true TDF2 graph over all512
required samples, retaining all ties before any full-record or tail score.

Caps are unchanged: 2^20 denominator rectangle pairs, 4096 words per individual
inverse, 2^20 full tuples and 2^27 inverse-map evaluations per history. A cap,
empty family or nonfinite stops without widening, point omission or RMS winner.
The later all-family scoring cap is 2^31 scalar word comparisons. No subset of
an immutable early family may be scored to evade it.

Two handdeclared stable synthetic coefficient vectors, each with independent
b1/a1, begin from explicit nonzero two-state words and process two zero inputs.
Their observed prelude must reconstruct their exact state; both complete early
families must finish and contain their known truth. Exact rational, compiled
TDF2, prefixed-state and all three scalar-map comparisons cover full16384+37
tails. General-input reconstruction, inverse endpoints/neighbors, strip truth
containment, bad probe metadata, signed-zero semantics, non-strict stability,
one corrupted early word and forced-FZ→gradual→exact-restore controls are fixed
before execution. A synthetic resource stop does not establish implementation
validity and cannot authorize actual identification.

The physical Float coordinate, stationarity, literal input/forcing and actual
state form remain conditional hypotheses. Passing the scalar instrument is
not proof of these private properties. Complete raw zero, prefix, prime, event,
excited and tail failures remain separate from early-family membership.
