# Signed-zero clarification to the symbolic prestate shorthand

Source review found an important qualification to the prestate shorthand in REPORT.md. No numerical execution was performed.

The denominator-only formulas `s1=FMA(-a1,y[-1],RN(-a2*y[-2])); s2=RN(-a2*y[-1])` are sufficient for the declared normal early-output constraints. They are not an exact arbitrary-state reconstruction when zero signs matter: omitting feedforward products with literal +0 can change a zero result sign.

Exact full-graph conditioned state for arbitrary prior inputs must instead use all five coefficients:

```
t2 = FMA(-a2, y[-2], RN(b2*x[-2]))
s1 = FMA(-a1, y[-1], FMA(b1,x[-1],t2))
s2 = FMA(-a2, y[-1], RN(b2*x[-1]))
```

The same expressions must be retained when x[-2]=x[-1]=+0. Literal initial TDF2 state remains (+0,+0), a separate mode. Full early replay and arbitrary-tail/raw scoring should use the exact reconstruction. The producer has accepted this correction and added separate literal/reconstructed signed-zero controls before source freeze. This is a harness arithmetic correction, with no reference-model selection or production change.
