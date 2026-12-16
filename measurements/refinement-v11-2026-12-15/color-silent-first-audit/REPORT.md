# Silent-first isolated C1: strict sign gate failed

`eligible_for_extraction` remains **false**. The only failed predicate is
`reference_sign_and_half`; within that combined predicate, all four sign
contrasts fail and every full-versus-half contrast passes. No coefficient
extraction, fixed-kernel prediction, gate change, rerender, source change or
production correction was performed. The root will not invoke the extractor
on this failed receipt.

The sign failure is quantitatively explained by the diagnostic's subtraction
of the matched zero trace. At every failing sample, the actual positive and
negative excited output words have exactly opposite values. Their sum is zero,
while the zero-left recording has a small nonzero value. Consequently the
declared sign residual equals `-2*zero/gain` exactly at those samples. This
describes the failed statistic; it does not restore eligibility or identify an
internal forcing law.

The experiment was frozen at
`568be49d22c52c42cbae6d2d885c888b74fa79ee0c08397fee8c512330a68292`.
The independent auditor was frozen at
`796743f2c09576cff920ef3aff3a84ee79e39500e1ff69fb855be8af450c0c23`.
The immutable original [RESULTS.json](RESULTS.json), SHA-256
`a9bfde0e17f69604e2aff089ba0700bc2a45d0dceafa55b47c10ea0b19c09cc2`,
retains the failed gate. The post-hoc follow-up independently reread all supplied
WAVs, checked their hashes and frozen dependencies before and after analysis,
and reproduced the raw maxima/RMS and failed sign maxima exactly.

## Complete raw product results

All ten actual raw209 recordings equal their native predictions bit for bit:
20,488,420 stereo channel words. All thirty native/actual/reference outputs have
the declared format and finite samples. Source/artifact hashes, manifests,
parameter IDs/order/float words, events, latency, peaks and RMS checks pass.

All ten complete raw actual-baseline/reference comparisons pass the declared
1e-6 FS numerical threshold. None is bitwise identical. Primary scores retain
all 1,024,421 stereo frames per condition, including the eight-second prefix,
prime, probe and37 trailing frames. There is no fit, shift, normalization,
trimming or zero-trace correction.

| Gain bin | Left probe | Complete raw maximum, FS | Complete raw RMS, FS |
| --- | --- | ---: | ---: |
| Quarter | Zero | 2.44006514549e-7 | 1.81012614882e-8 |
| Quarter | Positive full | 2.44006514549e-7 | 1.81012614882e-8 |
| Quarter | Negative full | 2.44006514549e-7 | 1.81012614882e-8 |
| Quarter | Positive half | 2.44006514549e-7 | 1.81012614882e-8 |
| Quarter | Negative half | 2.44006514549e-7 | 1.81012614882e-8 |
| Eighth | Zero | 1.22003257275e-7 | 9.05063073510e-9 |
| Eighth | Positive full | 1.22003257275e-7 | 9.05063073510e-9 |
| Eighth | Negative full | 1.22003257275e-7 | 9.05063073510e-9 |
| Eighth | Positive half | 1.22003257275e-7 | 9.05063073510e-9 |
| Eighth | Negative half | 1.22003257275e-7 | 9.05063073510e-9 |

The worst raw maximum occurs on the right at frame779617, inside the guard
prime. Mean complete-record RMS over the ten conditions is
1.3575946111661129e-8 FS. Only200 of20,488,420 baseline/reference words are equal;
the retained near-zero floor and tails account for many word differences.
Maximum ordered-float distances range from644,113,576 to1,136,531,281 because the
metric includes zero crossings and near-zero words. Those counts and distances
must be read alongside the absolute FS errors, not suppressed. Quiet1e-6 passes
do not establish an exact kernel or whole-plugin identity.

`POSTHOC-FAILURE-DETAILS.json` independently reproduces every complete comparison,
per-channel results and native parity. The original receipt retains the full
float-word-distance distribution, exact counts, diagnostic windows and all
output hashes.

## Exact failed and passing contrasts

For each scalar `g`, the declared left sign statistic is

```
S = (positive - matched_zero)/g + (negative - matched_zero)/g
  = (positive + negative - 2*matched_zero)/g
```

The limit is2e-17 FS after the known4/8 inverse-scalar multiplication. The
following four failures share the same seven time positions; they are
correlated sign/level/scalar controls, not four independent waveforms.

| Gain bin | Contrast | Maximum residual, FS | RMS residual, FS | Samples above limit |
| --- | --- | ---: | ---: | ---: |
| Quarter | Full positive versus negative | 2.417787719127171e-17 | 9.722552645766332e-19 | 7 |
| Quarter | Half positive versus negative | 2.417787719127171e-17 | 9.035401337593680e-19 | 7 |
| Eighth | Full positive versus negative | 2.417787719127171e-17 | 9.722552645766332e-19 | 7 |
| Eighth | Half positive versus negative | 2.417787719127171e-17 | 9.035401337593680e-19 | 7 |

The maximum exceeds the limit by20.8893859564%. Failed probe offsets are
`[6, 7, 37, 38, 39, 40, 41]`, absolute frames
`[1008006,1008007,1008037,1008038,1008039,1008040,1008041]`.
At every one, `positive+negative == 0` and `S == -2*zero/g` exactly under the
declared arithmetic.

At the worst offset38 in the quarter/full pair:

| Observed quantity | Value |
| --- | ---: |
| Positive excited output | −6.597339896607934e-10 FS |
| Negative excited output | +6.597339896607934e-10 FS |
| Matched zero output | +3.0222346489089637e-18 FS |
| Signal float ULP | 5.551115123125783e-17 FS |
| Zero magnitude / signal ULP | .05444373935461044 |
| Declared inverse-scaled sign residual | −2.417787719127171e-17 FS |

At the same half-level offset, the floor is .10888747870922089 of the signal
ULP. Across all failing samples it remains below half an ULP of the excited
word, including the smaller half-level signal. This is consistent with a tiny
component being visible in an unexcited path while disappearing into the
finite-precision excited words. It does not locate the component's injection
point or prove that it is added independently of signal/state.

The known-scalar diagnostic compares
`4*(quarter_probe-quarter_zero)` with
`8*(eighth_probe-eighth_zero)`. Every excited comparison has exactly zero
residual throughout all16,384 probe samples. The zero traces and excited words
scale together by two at these downstream gains, so this cancellation can pass
while the sign statistic subtracts the nonzero zero trace twice. These two
tests impose different finite-precision identities.

All full-versus-two-times-half contrasts pass their unchanged2e-17 gate:

| Gain bin | Contrast | Maximum residual, FS |
| --- | --- | ---: |
| Quarter | Positive full versus2×half | 1.2088938595635855e-17 |
| Quarter | Negative full versus2×half | 1.8776881618126133e-17 |
| Eighth | Positive full versus2×half | 1.2088938595635855e-17 |
| Eighth | Negative full versus2×half | 1.8776881618126133e-17 |

Thus the failed combined gate must be described as a **sign failure**, rather
than a measured failure of quarter/eighth scaling or the half-level tests.
The strict failure remains part of this closed experiment.

## Directly observed floor and timing patterns

All ten new reference recordings have the same eight-second silence prefix:
each channel contains only words `0x219392ef` and `0xa19392ef`, values
±1.000000045813705e-18 FS, each occurring384,000 times per channel. Left and
right are identical, and both Gain bins have identical prefix words. Each of
the6,000 128-frame blocks is constant, starts negative at block0, and changes
sign at every128-frame boundary. The12,000 64-frame blocks are also constant,
with equal signs in consecutive pairs. This repeats the previously identified
v8 processing-call floor at block128; it is not a newly discovered amplitude
law or evidence of a unique internal bias value.

During the probe, the reference zero-left trace is no longer a constant-sign
block floor. In the quarter recording it spans
−3.1405357453696132e-18 to+3.0224095976085187e-18 FS with RMS
2.016229521823404e-18. The eighth trace is exactly half. Its complete16,384
left samples repeat bit for bit at lag256; lags32,64 and128 do not repeat or
simply negate it. This is an observed active-path periodic trace, not a forcing
array to inject into predictions. The first16/32/64/128/256 windows and the exact
failed sample values are retained in the post-hoc details.

These observations motivate a general processing-call/state/rounding question.
They do not justify adding this measured trace to a model. The earlier v8
floor investigation already rejected several simple input/late-output bias
placements on its quiet controls; the current records do not overturn those
failures.

All other new scope-limited isolation checks pass. Right output is completely
unchanged across the five left probes at each scalar. Probe right quarter is
exactly twice eighth in literal float words. Quarter stereo probe peak is
6.153905815153848e-6 FS, below the fixed9.999959729611874e-6 boundary. Both
conditionally inferred pre-Gain right traces exceed that boundary in every
64-frame chunk from prime end through probe end; their longest quiet run is0.
The quarter observed stereo output has214,144 contiguous quiet frames before
the probe, exceeding the one-second96,000-frame requirement. Calling
`output/scalar` an internal coordinate remains conditional on the inherited
stage-order/public-scalar/sleep model. This experiment does not freshly rerun
all historical preflight negative controls.

## Old cold versus new silent-first intervention

The comparison retains the declared correspondence between the new complete
256,421-frame post-prefix suffix and the first256,421 frames of each old cold
reference recording. Host and reference binary hashes are unchanged. It is an
input-history intervention, not an aligned product-accuracy score. The prefix
changes control settling for Gain and Color and can change first-wake dynamics;
the large startup difference cannot be assigned uniquely to Color.

| Gain bin | Complete common-suffix maximum, FS | Complete common-suffix RMS, FS |
| --- | ---: | ---: |
| Quarter, all five probes | .019708508625626564 | .00025271863303730126 |
| Eighth, all five probes | .026725464966148138 | .00033817750030058690 |

At the final probe, right-channel history differences are1.1823431123048067e-11
FS maximum at quarter and5.9117155615240335e-12 at eighth. Left-channel results
retain a much smaller zero-trace history difference alongside larger excited
differences:

| Gain bin | Left probe family | Probe left maximum, FS | Probe left RMS, FS |
| --- | --- | ---: | ---: |
| Quarter | Zero | 9.30578189122e-24 | 3.83143090495e-24 |
| Quarter | Signed full | 1.79056769412e-12 | about3.36658849e-14 |
| Quarter | Signed half | 8.95283847058e-13 | about1.68329425e-14 |
| Eighth | Zero | 4.65289094561e-24 | 1.91571545248e-24 |
| Eighth | Signed full | 8.95283847058e-13 | about1.68329425e-14 |
| Eighth | Signed half | 4.47641923529e-13 | about8.41647123e-15 |

The excited contrast is far larger than the corresponding zero-trace contrast.
A change in a simple additive zero trace alone is insufficient to explain that
relation. Control/coefficient history and its interaction with finite-precision
audio state remain possible mechanisms; this failed extraction gate supplies
no new coefficient words or target interpretation.

The frozen auditor contains a reporting mistake: its intervention dictionary
uses `probe` twice, so the metric dictionary overwrote the probe-name string.
The original source and results remain unchanged. The separate
[INTERVENTION-LABEL-SUPPLEMENT.json](INTERVENTION-LABEL-SUPPLEMENT.json) uses
`probe_name` and `probe_window_metric`, explicitly binds each scalar/file, and
independently confirms every inherited maximum/RMS exactly. This affects labels
only and leaves eligibility unchanged.

## Possible distinct control, separately declared

A useful small follow-up would hold this complete input, C1, two public Gain
bins and event frame fixed while changing the host block from128 to64, first
using only the zero-left input. This needs a new declaration, source/artifact
freeze, explicit predictions and root authorization before output. It is not
performed or authorized by this report, and it cannot rescue this experiment's
failed gate.

Block64 preserves the global32/64 sample phases and the raw guard/probe bytes,
while changing processing-call frequency. The old v8 silence study identified
block128/event-split behavior; it explicitly did not establish unrelated block
sizes or the active injection path. The new control should predeclare separate
predictions for the inactive prefix call sign and the active zero-left period,
then retain complete raw differences and both scalar records. Other
host-call-dependent operations remain alternatives, so a matching phase change
would constrain a general mechanism without uniquely locating a bias.

Simply increasing this left impulse is a poor immediate isolation fix: its
current2^-17 input is below the measured raw activity boundary, whereas doubling
it crosses that boundary and can wake upstream high-pass stages. Removing the
matched zero trace or loosening the2e-17 limit after seeing these results is also
outside the frozen plan. A general anti-denormal/forcing hypothesis would need
one declared rule and finite-precision placement, followed by new prediction
and validation; sample-specific traces and endpoint corrections remain
ineligible.

Reproduction uses the existing SDK Python on `failure_review.py`. That
supplement reads/hash-checks retained audio only and refuses to overwrite its
receipts. `POSTHOC-REVIEW-DECLARATION.json` makes its known-outcome status
explicit; `POSTHOC-FAILURE-DETAILS.json` preserves all numerical follow-up.
