# Proposed causal attack/reduction recovery — not executed

The new quiet-witness constraints make a bounded interval study worthwhile, but they do not identify an attack coefficient by themselves. At the two existing maxima, H0 is on release, with detector ratios about 26 and 47. The quiet-channel public gain deficit is shared with the loud channel, while the transient_train limiter is inactive. This is a stronger constraint than the earlier attack retunes made before exact HP kernels; it is not permission to revive an attack grid or change a product.

A proposed first step is an H0-only trace of the complete level trajectory from frame 0 through these existing witnesses, with unchanged whole public output bytes. Propagate uncertainty for HP-buffer precision, Color0/Gain0 multiplication and detector normalization rather than treating the own level as an observed reference level. Independently constrain any common output/makeup scale from the already frozen noncompressing F0 weak controls; do not fit that scale on the startup residual.

For each predeclared multiplication/rounding and public-pow arithmetic class, propagate the quiet reference float's rounding interval backwards through the bounded stage operations to allowed reduction intervals. Invert the public pow mapping over the finite witnessed domain, preserving its discrete float plateaus and any verified nonmonotonic boundary behavior. This yields intervals for the normalized envelope `r = envelope / threshold`, not an observed absolute detector state.

Test recurrence feasibility in normalized coordinates:

`r[n] = (1-a) * r[n-1] + a * k * abs(filteredInput[n])`

Here `a` is attack or release and `k` absorbs unresolved detector gain/threshold coordinates. Use intervals and the exact declared arithmetic order; retain both branch possibilities wherever the level/envelope intervals overlap. Only unambiguous rising segments constrain attack directly. The current maxima are falling segments, so their previous attack history and release coefficient remain confounded unless the complete prefix and release constraints are included.

Use at least two distinct existing stereo witnesses, both channels where usable, the independent weak/no-compression controls, and all three rates. Require one common coefficient/arithmetic class to explain every declared attack and release segment and the C0 negative controls. Existing 48/96 kHz neutral matches must not be sacrificed. Public-pow plateaus may leave a coefficient interval much wider than one float ULP; source multiplication uncertainty may leave several arithmetic classes feasible.

Absolute envelope scale and threshold scale are not separately identifiable from reduction alone. Unknown common scale can also trade against the inferred normalized level, and a wrong pow or multiplication model can mimic an attack change. If several coefficient/scale/precision combinations survive, report that non-identifiability rather than a tuned point coefficient. A genuinely new public probe should be proposed and frozen only after identifying which ambiguity it would separate. Any recovered candidate would still need all prior regressions, static-target guards and independent fresh native/plugin validation before promotion.

No full-prefix trace, recurrence solver, coefficient search, new reference render or attack retune was run for this proposal.
