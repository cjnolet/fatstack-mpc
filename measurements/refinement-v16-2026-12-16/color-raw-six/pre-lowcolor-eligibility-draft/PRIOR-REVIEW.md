# Raw-six current state: bounded prior review

No exact six-raw-current implementation was found in the named prior Color
sources. This is source/prior-report review only: no new scalar, coefficient,
audio, build, fit or model output was produced. The completed coupled-K review
is unchanged and its selected graph remains closed.

V3 `research_sample_linear_v3.py::coefficient` constructs five raw numerators/
denominator feedback terms plus temporary a0, then divides or reciprocal-scales
them before returning five normalized values. `simulate` stores five-element
`state`, `target` and `delta` arrays. Its normalization alternatives therefore
do not interpolate a0 as current state.

V6 `MeasuredColourRamp` returns five normalized targets and stores five Float
current/delta values. Its previous-target follow-up adds a five-element previous
array. V8 H1/H2 also normalize during target generation before absolute Double
interpolation of five values. V12 `CoefficientProgram` retains five normalized
current/previous/target/delta values; shared-unitgain changes only its target
function and preserves those five independent current coordinates.

The public SDK `BiquadCoeffs::normalise` accepts six raw Float arguments but
immediately computes a Float reciprocal of a0 and five Float products. It has
no six-value current ramp. It supplies public normalization context, not
evidence of the reference plugin's state or precision. This proposal chooses
one direct-division graph instead: promote each current Float to Double, divide
by the promoted raw a0, then round once to Float. The direct a_i/a0 form is the
public RBJ normalization and is already represented in V3's Double target
calculation; its placement after six-coordinate state evolution is new here.
The SDK reciprocal alternative is not an additional candidate.

This representation is distinct from the closed three-coordinate K graph.
Independently rounded/accumulated raw numerator and a0 terms need not retain the
per-frame shared-K DC identity. Normalizing their correlated histories could
change the b0 ratio without the old independent-normalized-b0 prediction. This
is a general mechanism motivation, not a prediction that the observed C1 loop
invariance or C25 startup response will be reproduced.

The bounded inherited source inventory plus named V12/V15 additions is recorded
with hashes. Token scans and semantic review of these generators do not prove
absence of all equivalent programs. All old failed target/state/clock/kernel
experiments retain their original results and gates.

## Accepted-source baseline fidelity

The mandatory scalar baseline must port **current209 absolute Double
interpolation**, not reuse the rejected V12 Float-current program as baseline:

1. Reset Double `start=end=(1,0,0,0,0)` and the exact original Float control states.
2. Update Float frequency/gain controls first, using original FMA decay/snap.
3. At global phase0: `start=end; end=canonical_colorFilter(rate,hz,gain)`.
4. At first raw activation: `start=end=canonical_colorFilter(rate,hz,gain)`.
5. Emit each coefficient with Double `fma(phase/32, end-start, start)`.
6. Project emitted b0 to binary32 only for the declared coefficient-word
   comparison; retain every emitted Double and projected five-word vector.

These operations map directly to canonical raw209 reset/process/colorFilter/
interpolate by source inspection. The target must retain the explicit numerator
FMAs, ordinary denominator expression, BW1.893, canonical Float power/FMA center
frequency and all original control ordering. A port that instead accumulates
five Float currents would not be an accepted-source baseline.

The eleven old histories/activations/public events are reused exactly. Parameter
request decoding and the saved positive target/control checks must be reconciled
with current209 before any new alternative output. This is an algorithm/source
fidelity review; no new baseline implementation or numerical parity claim is
made in this source-only package.
