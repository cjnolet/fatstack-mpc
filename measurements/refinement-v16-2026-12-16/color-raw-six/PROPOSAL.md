# One raw-six scalar graph and mandatory current209 baseline

This is a source-only proposal, not an executor or numerical authorization.
There is one new graph, one normalization operation and all eleven old histories.
No target, bandwidth, amplitude, timing, precision or per-history grid is allowed.

## Unnormalized target and state

Keep the canonical209 Double prefix:

```
w = (2*pi)*min(hz,rate*.45)/rate
sine=sin(w); cosine=cos(w)
A=pow(10,gain/40)
alpha=sine*sinh((log(2)/2)*1.893*w/sine)
u=alpha/A
m=(-2)*cosine
T=(fma(alpha,A,1), m, fma(-alpha,A,1), 1+u, m, 1-u)
```

T is ordered `(raw_b0,raw_b1,raw_b2,raw_a0,raw_a1,raw_a2)`. Each ordinary named
operation rounds in Double; only the two explicit numerator operations are
FMAs. Reusing u or m does not introduce a new rounding operation. No target
normalization occurs before the six current states.

Current C is six binary32 values. T, previous target P and delta D are six
binary64 values. Reset `C=P=T=(1,0,0,1,0,0)`, `D=0`. Update the same Float
frequency/gain controls first. At every global32 phase0:

```
T=raw_target(rate,hz,gain)
D[j]=(T[j]-P[j])/32       // Double subtraction, then Double division
P=T
```

At the original first raw activation set `T=P=raw_target(...)`, `C=RN32(T)`,
`D=0`. Then emit before adding:

```
a0=Double(C.raw_a0)
used=RN32(Double(C.raw_b0)/a0), RN32(Double(C.raw_b1)/a0),
     RN32(Double(C.raw_b2)/a0), RN32(Double(C.raw_a1)/a0),
     RN32(Double(C.raw_a2)/a0)
C[j]=RN32(Double(C[j])+D[j])
```

There is no rounded reciprocal, reciprocal multiplication, endpoint snap,
reconstruction residue, coefficient repair or new wake/sleep policy. State and
controls continue through silence as in the old declared scalar program. A
nonfinite/zero current a0 stops the graph; preserve its value/sign and failure.
Do not silently substitute identity. Record all six raw values and all five
emitted values before/after additions.

## Mandatory accepted-source baseline

Implement the source-faithful current209 Double-absolute control described in
PRIOR-REVIEW.md in the **same scalar port**. Both graphs share parameter decoding,
the exact public Float power/control implementation, clock, events, first raw
activation and eleven old histories. They differ only in the declared
coefficient-state representation/update/emission. Retain the original baseline
Double vector and its RN32 projection at every old inspection.

Before any raw-six output, require the baseline port's saved canonical target
and Float-control positive checks to pass exactly. Independently inspect the
baseline against raw209's reset, update-before-target ordering, phase0 endpoint
copy, first-activation override and Double FMA interpolation. Source fidelity
and numerical port controls are separate recorded checks.

## Pre-output gates and retained diagnostics

Use all eleven old histories/inspection frames, including four direct C1 b0
anchors, all conditional vector coordinates and C25 cold/silent-first cases at
44.1/48/96 kHz. No inspection is selected from predictions.

Mechanism consistency is reported separately:

- All four direct b0 words exactly match their original observed words.
- Immediate cold C1 matches the supported five-word Float DFI/FMA vector,
  retaining that conditional status. Other loop non-b0 values remain equation
  centers and are never relabeled as newly validated exact words.
- Every inspected raw/emitted state is finite, current a0 is nonzero, and each
  emitted normalized denominator is strictly Jury stable.

Predeclared **partial-improvement eligibility** requires:

- At each of the four direct C1 anchors, absolute ordered-Float b0 word error
  versus its observed word does not exceed the mandatory current209 baseline
  error; at least one anchor strictly improves.
- No new immediate one/four-loop b0 walk relative to observed invariance:
  candidate absolute ordered-word loop-minus-no-loop contrast must not exceed
  the baseline contrast. If the baseline contrast is zero, candidate must also
  have zero contrast. Report observed zero, baseline and candidate separately.
- All inspected raw/emitted states are finite, current a0 is nonzero and all
  normalized denominators are strictly Jury stable.

Passing partial eligibility never makes a failed exact/direct or conditional
five-word check pass. It supplies only a reason to consider a separately frozen
runtime trial; it is not an exact hidden-state identification or an audio result.
The distinction is declared before any new output and does not reinterpret any
earlier failed experiment.

For every history retain raw/normalized target, current, previous and delta
states, every inspection vector and full b0 comparisons. Report all C25 N0/D0
values and ratios as source diagnostics, not measured DC gains. Raw-six state
can violate the old shared-K residual bound, but no particular tilt, endpoint
or normalization residual is targeted or fitted.

Only after independent implementation/source review, pre-output freeze and Root
GO may this one finite scalar calculation run. Failure authorizes no graph,
precision, normalization, bandwidth, clock or history rescue. Any later runtime
trial needs complete 930-record raw guards plus separately frozen fresh actual
and latency tests. There is no production, UI, wrapper, device, Git or deployment
change in this proposal.
