# One coupled-coordinate scalar falsification proposal

No calculation or implementation is authorized by this proposal. There is one
state precision and one operation graph, all 11 original V12 histories and no
audio, coefficient fitting, formula grid or changed target/control parameters.

Use the old V12 shared-unitgain target's unchanged binary64 prefix and suffix:

```
w = (2*pi)*min(hz,rate*.45)/rate
sine = sin(w); cosine = cos(w)
A = pow(10,gain/40)
alpha = sine*sinh((log(2)/2)*1.893*w/sine)
u = alpha/A
s = 1/(1+u)
a2T = (1-u)*s
gain_product = A*A
gain_difference = gain_product-1
first_product = gain_difference*u
KT = first_product*s
a1T = (-2*cosine)*s
T = (a1T,a2T,KT)
```

Each named operation is binary64 RNE, without suffix contraction, reassociation
or added FMA. Preserve K directly from this node: do not recover it from a
rounded `b0-1` or add an identification residue. The existing public power,
measured Float FMA controls/decays/stagnation snap, global32 phase and first raw
activation frames remain byte-for-byte/source-identical in the scalar port.

Current C is three binary32 values. Target T, previous target P and delta D are
three binary64 values. Reset all coordinates and deltas to zero. At each sample,
update the frequency and gain controls first, then:

```
if global_frame % 32 == 0:
    T = target_coordinates(rate,hz,gain)
    D[j] = (T[j]-P[j])/32       // separate binary64 subtraction/division
    P = T
if first_raw_activation:
    T = P = target_coordinates(rate,hz,gain)
    C[j] = RN32(T[j])
    D = (0,0,0)

used = (RN32(1.f+C.K), C.a1, RN32(C.a2-C.K), C.a1, C.a2)
C[j] = RN32(binary64(C[j])+D[j])
```

Emission precedes current addition. The two reconstruction operations are Float
RNE add/subtract, not Double output reconstruction, an FMA, an endpoint snap or
an independent numerator state. Current/target/control state continues through
silence with the old raw-activation snap policy. There is no new own-wake,
sleep, zero-gain branch or audio-state policy. A fixed-state skip is permitted
only with the prior proof and must stop before every original public event,
activation and inspection. No new skip heuristic is introduced.

Before evaluating new coordinates, the unchanged old independent-five/shared-
target program must reproduce every saved V12 shared-algebra vector at every
old inspection exactly, plus the existing target/control/algebra guards. This
is a port/source control, not evidence for the alternative. Independently check
RNE add/sub reconstruction and retain its exact real residual; do not force
finite DC equality beyond what this graph actually supplies.

For the new graph, preserve all 11 old histories and every inspection. Require:

- All four observed direct C1 b0 words exactly: immediate/no-loop 1067434512;
  delayed/no-loop 1067434509; immediate/one-loop and four-loop 1067434512.
- No unobserved b0 walk across immediate zero/one/four loops.
- Every inspected emitted coefficient vector finite and strictly Jury stable.
- Report all five current words and the conditional immediate C1 vector match
  `[1067434512,3217137456,1054403484,3217137456,1059846624]`, retaining its
  supported Float-DFI endpoint status. Other loop non-b0 columns stay equation
  centers, not newly exact observations.
- Explicitly test the reconstruction/DC-residual bound against that old C1
  vector. A direct-b0 pass cannot override a conditional full-vector failure.
- Retain all C25 cold and silent-first vectors at 44.1/48/96 kHz, `N0`, `D0`,
  their exact rational/2^-24-unit values and `N0/D0` when defined. These are
  source diagnostics, not measured DC targets or audio scores.

All failed constraints, component differences, target/current/P/D nodes,
inspection frames and residuals stay in the report. Failure stops support for
an audio trial. No precision/order/state/normalization/BW/amplitude/history
variant may be selected from these outputs. A future materially different graph
would need a separate justification, declaration and pre-output freeze.
