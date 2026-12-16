# Transition questions declared before reference output

No V17 model/plugin/reference output has been generated. These are competing
behavioral questions, not proposed runtime changes or identification results.

The current accepted model smooths requested frequency/gain on a nominal10ms
basis and interpolates normalized coefficient targets on a global32-frame
clock. V16's alternative retained Float-current version of that clock failed
all broad gates. Held endpoint guesses are insufficient.

The new first-output trajectory should distinguish these broad possibilities:

- A coefficient response that keeps changing for many thousands of samples,
  consistent with a slow upstream control path such as the current model.
- A direct parameter-to-target change with a coefficient transition tied to the
  callback length, potentially completing near64/127/128 samples respectively.
- A direct change with one fixed internal transition length, independent of
  callback size; or an immediate target switch with no resolved ramp.

These alternatives are not an exhaustive architecture family. The dense
pre-step/0..129 measurements and later ages are prescribed by the producer;
no audio shift or best-fitting lag is allowed. A one-sample control-update order
is measured relative to the actual parameter event, separately from causal audio
onset. It is not permission to insert or fit an audio delay.

Within a constant positive normal Float bin, a simple stored-Float coefficient
plus a fixed step often yields a fixed word increment, with RNE tie/parity
qualification at the first update. A Double trajectory projected to Float can
show alternating integer increments instead. These are descriptive diagnostics
until the output/scalar/rounding assumptions are checked; neither word pattern
uniquely identifies private state or precision.

The proxy is a power-of-two-scaled observed first pulse output. It is not a
private b0 observation. Quarter/eighth compatibility, matched prefixes, RIGHT
invariance, activity, downstream quiet, headroom and measured onset must be
retained. A failed control makes the stronger isolated interpretation
inconclusive, while every raw result remains in the report.

No DSP variant, target constant, bandwidth, correction curve or fitted endpoint
is chosen in this note. Any later implementation needs independent source
freeze, full unaligned broad guards and genuinely unseen validation.
