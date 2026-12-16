# V17 independent prospective method review

This document declares the review scope before any V17 DSP, native, plugin,
reference or output analysis. It does not authorize execution or report results.

The question is how the observable first response to an identical small pulse
changes around a public Color step, and whether that response depends on actual
host callbacks. A nominal 10 ms Color smoothing period is a hypothesis. No
private coefficient, state, arithmetic node or implementation graph is assumed
to be identified by the measurements.

The fixed experiment has 148 shared stereo Float32 inputs at 96 kHz, each
276900 frames. The common RIGHT guard reproduces the inherited V12 prefix,
with a 24000-frame prime at amplitude .03125 and continued amplitude 9.8e-6.
Fatness is zero, Color starts at .25 and changes to 1 at frame 240000. A Gain
no-op occurs at 168000. The 147 LEFT interventions are single positive 2^-17
pulses at step ages -1, 0 through 127, and the 18 declared sparse ages 128
through 32767. Age -1 is a before-step diagnostic, not a post-step point.
Blocks 64, 127 and 128, quarter/eighth Gain, and two complete repeats give
1776 complete outputs per role. All inputs retain the same EOF and RIGHT words.

The primary scores compare complete actual H0/reference stereo outputs in their
original positions and levels, from frame zero through EOF. Retain all startup,
prime, event, background, floor, tail and signed-zero observations. No fitted
gain, delay, shift, trace correction, normalization, subtraction, trimming,
partial metric replacement or selective age/repeat choice is allowed. Native
H0/actual H0 full raw parity and controls precede any reference execution.

Each full repeat uses a fresh native/host process; the pinned host creates a
fresh plugin instance for each input. This does not establish independent
process/module globals per input. Therefore every excited-minus-zero complete
pre-pulse stereo prefix is explicitly checked for word equality and quantified
with full raw max/RMS/counts, and all complete RIGHT words must match the zero
input. Every full repeat pair is checked exactly, not averaged or chosen.

The minimal scalar diagnostic evaluates the inherited exact quarter/eighth
inverse-cell compatibility at each intervention's first sample in both channels
and the common zero RIGHT trace from frame 239999 to EOF. Matched-zero LEFT
at each intervention onset is retained as a separate floor/normality diagnostic.
Normal, minimum-normal, subnormal, signed-zero and ambiguous observations stay
distinct. Gradual, FZ-after-RNE and FZ-before-RNE alternatives are inherited,
globally intersected across the declared scope, and never chosen independently
for each point. Scalar compatibility is necessary public evidence under the
instrument assumption, not proof of a private Float node or linearity.

The main response curve retains the raw first-output word and the public
scaled proxies ldexp(y_quarter,19) and ldexp(y_eighth,20). It does not subtract
the zero trace. The zero-at-onset word and exact dyadic pulse-minus-zero are
separate descriptive diagnostics. Neither the raw proxy nor its baseline
difference is called a private b0, instantaneous coefficient or zero-state
incremental response. All rows remain even when eligibility controls fail.

Activity is calculated once per gain/block/repeat from the common zero RIGHT
trace only after full RIGHT invariance has been checked for every intervention.
Use actual host callbacks split into at most 64 frames, respecting the Gain and
Color events. Block 127 has 64+63-frame chunks, not a global 64-frame grid;
pulse ages do not split processing. Preserve chunk boundaries and host/global
32-frame phases for each pulse. Inverse rounding-cell lower bounds establish
definitely-hot chunks conditionally under the inherited topology. A last
definitely-hot reset may support less-than-one-second retention through a pulse
and its containing chunk, even after the stepped guard falls below threshold.
Never infer sleep solely from quiet output. HP sleep remains conditional
inherited-instrument support, not a newly observed private state.

The controls retain strict post-prime input headroom; complete observed output
headroom; at least one second of stereo observed downstream quiet immediately
before the Color step; downstream quiet through each pulse's relevant chunk;
and explicit conditional Color/Gain retention through every intervention. All
failures retain their original predicates and reasons. A failed isolation gate
makes the isolated-response interpretation inconclusive without erasing raw
descriptive measurements or relabeling a failure as a pass.

Known-input timing diagnostics retain first exact word difference, full
pre-pulse prefix max/RMS/word counts, first significant difference using the
fixed 1e-12 FS threshold, and peak offset separately for each channel. No lag
search, alignment or compensation is permitted. Exact tiny floor differences
are not automatically anticipatory audible transport.

For the dense ages 0 through 127, report exact proxy word increments over all
predeclared 32/64/128-age windows, including each window's predecessor-to-first
increment and an explicit age -1 to age 0 comparison, conditioned on a common
[1,2) proxy bin. Fixed block pairs 64/127 and 64/128 retain all 147 exact raw
proxy word/value comparisons without alignment. Uniform or nonuniform
increments are descriptive. In round-to-nearest
ties-to-even, a fixed real addition can produce an initial parity adjustment;
Double-add-then-Float has further boundary nuances. Nonuniform increments alone
therefore do not reject a general private fixed-delta graph. Host-block and
sample-clock phase comparisons remain conditional public observations.

Before execution, review all final source/protocol bytes and bind the pass to
the producer freeze. Root grants every later stage. This review introduces no
model variant, fit, candidate promotion, production DSP/Git/UI/device change,
storage helper, deployment or publication.
