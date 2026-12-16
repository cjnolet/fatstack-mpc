# Prior realization tests and scope of this one test

This is a source-only audit before any V15 arithmetic, compiler or audio access.
No existing experiment is amended, rerun or promoted by this review.

`tools/research_sample_color_schedule.py` previously compares six realization
labels in an older 96 kHz Color .86→.04 scheduling prototype. Its Float TDFII
code is `y=b0*x+s1; s1=(b1*x-a1*y)+s2; s2=b2*x-a2*y`, with separate rounded
operations and contraction disabled. It uses formula-generated, time-varying
coefficients, a zero start and an existing C0 output as the signal input. The
retained `sample-accuracy-2026-12-14/color-schedule/README.md` shows mixed
max/RMS outcomes; TDFII is not an established complete match. That unfavorable
and conditional prior remains unchanged.

`tools/research_sample_linear.py` also labels a separate-rounded two-state form
DF2T. It concerns two high-pass sections and quantized fitted coefficient
neighborhoods at C0, with gain-placement/order alternatives and warmed data.
It does not exhaust this Color25 five-independent-Float FMA family.

V6's `color-isolation/float-kernel/run.py` explicitly declares the chained-FMA
DFI kernel, a local coefficient neighborhood, and `b1=a1` as a hypothesis. It
does not test this TDF2 graph. V12's later exact generic family is likewise DFI;
its fixed recurrence and denominator bound use the other rounded feedback
product. Its empty family and sample134 witness remain rejected.

The new scope is exactly one standard binary32 TDF2 graph with four explicit
FMAs overall and one Float product, using independent finite
`b0,b1,b2,a1,a2`, RNE and gradual underflow. It derives a new necessary bound,
enumerates the complete finite enclosing denominator rectangle, and uses exact
monotone numerator preimages under fixed caps. It uses the V12 Color25 causal
instrument and conditional two-output prestate, rather than a C0 proxy or
formula-selected coefficient vector. This specific complete family was not
found among the prior tests. This is a contextual new constraint test, not a
claim that transposed DFII itself is a new idea or already matches the reference.
