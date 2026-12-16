# Coupled current reconstruction: conditional C1 contradiction

The selected three-coordinate Float reconstruction is closed without a scalar
or audio run. Its algebraic residual bound is incompatible with the old
supported C1 five-word vector under that vector's conditional interpretation.
The earlier proposal/declaration is retained as an unexecuted proposal, not an
authorized or completed experiment.

Let current `a2` and `K` be shared Float values, and emit exactly:

```
b0 = RN32(1 + K)
b1 = a1
b2 = RN32(a2 - K)
```

Using exact real arithmetic to describe the two rounding errors gives
`b0=(1+K)+e0` and `b2=(a2-K)+e2`. Consequently, at every emitted frame,

```
b0 + b2 - 1 - a2 = e0 + e2.
```

For the already reported C1 magnitudes `b0∈[1,2)` and `b2∈[.25,.5)`, ordinary
binary32 RNE bounds each error by half an ULP:

```
|e0| ≤ 2^-24
|e2| ≤ 2^-26
|b0+b2-1-a2| ≤ 2^-24 + 2^-26 = 5*2^-26 ≈ 7.45e-8.
```

The old V6 `color-target-constraints/FINDINGS.md` supplies the supported held C1
Float vector and reports its normalization residual at approximately `8.34e-7`:

```
[b0,b1,b2,a1,a2] words
[1067434512,3217137456,1054403484,3217137456,1059846624]
```

That residual is over an order of magnitude above the shared-reconstruction
bound. No choice of current K, target formula, initialization, control history
or previous-target schedule can make this **particular emitted graph** equal
that vector while retaining its declared Float operations. Time variation of
the coordinates also does not remove the per-frame identity bound.

This is a conditional coordinate-level exclusion. The five-word vector was
validated as a fixed Float DFI/FMA endpoint against 98,304 fresh excited samples;
it is not a directly observed private coefficient register or an intended RBJ
target. The result therefore does not prove the proprietary architecture,
reject every time-varying observationally equivalent system or settle unknown
forcing/state coordinates. It does eliminate this exact selected coupled graph
under the established C1 reconstruction used to motivate its necessary gate.

V12's shared-target experiment remains different: it shared K only while
calculating targets and retained five independent accumulated current states.
Its failed b0 loop walk is unchanged. The distinct three-coordinate proposal
does not inherit that prediction, but fails the earlier residual requirement
instead. Adding a residue coordinate, changing reconstruction precision or
loosening the full-vector requirement would be a new graph requiring separate
evidence; none is selected here.

No scalar predictor, coefficient/control calculation, grid, compiler, DSP/audio
render or fit was run. Production and all prior artifacts remain unchanged.
The proposed 11-history scalar run is unnecessary for supporting this exact
graph and will not be implemented. C25 startup response is not claimed fixed.
The separate V16 local-impulse study remains the next empirical discriminator
for conditional stationarity versus other unresolved effects.
