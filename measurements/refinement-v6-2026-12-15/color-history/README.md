# Color history, silence and repeated-control discriminator

No production change or general coefficient/control law is supported by this
bounded study. It adds two constraints: first activation has the same observed
endpoint across these Color histories, whereas reactivation after ordinary idle
retains a down-history endpoint; repeating the same requested Color has no
observed extra effect.

The frozen 96 kHz experiment uses new seed 2026121563, Fatness0/Gain0, and final
Color .04. Static stays at .04; up/down start at 0/.86 and change at 1.25 seconds.
For the silent families input has already been zero since 1 second, or since
initialization for the never-active control. Matched continuous-noise files use
identical event times. Paired pulse/no-pulse files isolate differential responses.
Pulse amplitudes are .1875/-.109375; the reference peak is .2258324 FS.

| Timeline | First pulse | Prior-active clean gap | Control-to-pulse wait |
|---|---:|---:|---:|
| Short | 1.75 s | .75 s, under the one-second timer | .5 s |
| Long | 2.75 s | 1.75 s, over the one-second timer | 1.5 s |

Each timeline has never-active silence, a prior-active gap, and continuous
background, each with pulse/no-pulse variants. Static/up/down histories cross
same-value Color resends versus Fatness0 no-ops at global 32-sample phases
0/7/31, with identical host-call split times. Phase-matched C0 controls are
separate. This makes 12 input files, 21 control cases per timeline, and 252
reference renders. The definition, hypotheses, plans, script and dependencies
were frozen before rendering. There is no coefficient fitting or new lookup.

At each phase, never-active static/up/down pulse-plus-following-noise endpoints
are sample-identical at both waits. Their left-channel first differential
feedthrough ratio to C0 is approximately 1.000068026. After prior active audio,
static/up instead give 1.000068878 and down gives 1.000066534, for both gap
durations. The long pre-pulse output is at most 1e-18 FS. The down/static first
pulse increment differs by about 4.92e-7 FS, and its differential clean-tail
maximum is 5.79545e-6. Such feedthrough differences cannot be explained solely
by the vanishing preexisting audio tail. They survive the ordinary idle gap.

| Phase0/no-op history comparison | Short endpoint max / RMS | Long endpoint max / RMS |
|---|---:|---:|
| Never-active up/static | 0 / 0 | 0 / 0 |
| Never-active down/static | 0 / 0 | 0 / 0 |
| Prior-active gap up/static | 0 / 0 | 0 / 0 |
| Prior-active gap down/static | 3.07141e-5 / 7.24419e-6 | 3.21144e-5 / 7.00204e-6 |
| Continuous up/static | 1.08355e-5 / 2.96954e-6 | 8.89599e-6 / 2.14469e-6 |
| Continuous down/static | 3.15672e-5 / 8.82837e-6 | 2.93003e-5 / 9.19922e-6 |

These are raw reference-history differences, not candidate/reference accuracy
scores. Complete recordings and all declared endpoint windows remain in
results.json and history-differences.csv. Static/up raw gap endpoints agree
exactly; their short differential subtraction still exposes a residual below
3.73e-19 from the separately rendered no-pulse tails.

All 108 complete same-value/no-op audio comparisons have identical audio bits.
This holds across histories, phases, pulse/no-pulse and background families.
It establishes no observed reset/retrigger effect from the public request;
the public host/plugin may filter duplicate parameter values internally.

Moving even the no-op event changes never-active and long-gap pulse tails by
up to 1.094653e-6 FS, including at C0, while first-pulse feedthrough stays fixed.
Short-gap phase effects are at most 2.09e-12; continuous-noise endpoints are
sample-identical across phases. Thus a host-split/reactivation effect can exceed
1e-6 without being a Color setter effect. It must be controlled in subsequent
finite-precision identification.

The data separate first activation from ordinary reactivation but do not decide
whether retained control state, coefficient state, or their interaction causes
the down endpoint. C0 is an independently rounded differential proxy, not an
exact internal signal node; its feedthrough ratio is not an exact coefficient
bit measurement. This study does not explicitly change Color after the
prior-active path has already completed its idle timeout. A later discriminator
can test that separately. No law was chosen, so no fresh law validation is
claimed and the frozen v0.2.5 source remains unchanged.

Run the SDK Python on run.py prepare/render/analyze, then summarize.py. Creation
steps refuse existing frozen definitions/renders. frozen-before/after.json and
render-provenance.json preserve dependency/output hashes; provenance.json
inventories the final evidence. Only this research directory was written; no
production/core/UI, Git, installation or device operation occurred.
