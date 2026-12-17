# Descriptive coordinates, fixed before calculation

Read only the completed V23 real-biquad LS RESULTS and existing environment
binding. Retain all36 groups, rank/condition/nonuniqueness/stability, original
coefficients and two ideal-peaking coupling residuals b1-a1 and
(b0+b2)-(1+a2). No new fit, projection, rounding, precision/order grid, LS
slice, input, PCM, reference render, candidate or production edit.

For rank5 nonzero Color only, map each existing effective representative with
cos(w)=-a1/(1+a2), A^2=(b0-b2)/(1-a2), alpha=A*(1-a2)/(1+a2),
f=w*fs/(2pi), g=20log10(A^2), BW=(2/ln2)*(sin(w)/w)*asinh(alpha/sin(w)).
Retain undefined coordinates without a repair or alternate. Coupling is not
enforced, so these are descriptive ideal coordinates rather than a claim that
the LS representative is exactly an ideal peaking filter. C0/common-factor
nonuniqueness precludes physical inversion. No uncertainty/significance or
private implementation claim.

Report DC and Nyquist evaluations only as explicitly unmeasured algebraic
extrapolations of the effective representative, never measured endpoint
responses. No threshold, target selection, endpoint/history table or product
correction is selected from this report. All earlier errors/failures remain.

Pin script/protocol/complete prior results and current e5/58 runtime binding
before execution, verify pins and canonical modes/HEAD before and after.
Only stdlib math/JSON are used; record actual Python identity. No NumPy/FFT or
plugin work. One attempt, preserve any error; no automatic numerical retry.
