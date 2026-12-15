# Long-pulse Color endpoint identification

The frozen endpoint models improve fresh validation samples, but do not recover
exact coefficient bits or a general Color control algorithm. No production
rate/control/history lookup, rejected ramp, or shared DSP change was added.

## Measured state versus endpoint history

Seed 2026121517 provides 96 kHz F0/G0 inputs with Color .04 reached from static
.04, zero, and .86 histories. A repeat-static case controls determinism.
Controls change at .4 seconds. The gap input has .5 seconds of silence before
a pulse at 1.5 seconds, followed by 32,768 clean samples (341.3 ms) before noise
restarts. Pulse/no-pulse pairs remove preexisting tails diagnostically. A
continuous-noise pair has the same control/onset times and no silent gap.
Reference peak is .1021 FS, below the limiter knee.

After the gap, up/static pulse and subsequent noise are bitwise identical. At
the same elapsed times with continuous noise, up/static retains maximum
1.443e-5 / RMS 4.074e-6 error in the last 200 ms. This strengthens the v4 finding
that the smaller up/static difference comes from audio-state history under
these conditions, rather than a permanently different endpoint.

Down/static remains different after silence: the pre-pulse difference is at
most 3.21e-19 FS, but the first 4,096 pulse samples differ by 1.463e-6 and later
noise by 4.477e-5 maximum / 1.763e-5 RMS. Leading feedthrough ratios reproduce
v4: static/up about 1.00006884, down about 1.00006650. A surviving audio tail
cannot explain this reproducible feedthrough difference. Retained control
state versus retained coefficient state is still unresolved.

## Bounded identification and freeze

Only the first 8,192 samples of the gap's differential pulse train the models.
The rest of the clean tail is excluded from fitting. Four bounded continuous
fits compare a paired biquad (b1=a1) and generic biquad for static/down, with
analytic Jacobians and at most 200 evaluations each. All terminate normally
in 4–7 evaluations. Each paired fit also defines an 81-point nearest-float
lattice; unstable candidates are rejected, and training raw maximum then RMS
select the lattice point. This does not repeat the rejected target-math grid.

The paired-double effective endpoint coefficients are:

| Endpoint | b0 | b1=a1 | b2 | a2 |
|---|---:|---:|---:|---:|
| Static .04 | 1.0000677550270558 | -1.9963524132125137 | .9962898398638368 | .9963574727209391 |
| Down from .86 | 1.0000674215416672 | -1.9963456846015504 | .9962847434233487 | .9963522780199504 |

These are effective transfer fits from **measured reference Color0 audio**.
That input is separately rounded and may include a numerically nontransparent
Color0 stage. Fitted b0 shifts several ULP away from direct feedthrough; the
generic structure provides almost no further benefit. The data do not justify
calling these the original plugin's coefficient bits or physical center laws.

All eight conditional model/history rows, including nominal controls, were
frozen before their first noise prediction and before fresh input generation.
Freeze SHA256 is
`166a53056c6d1a4e0ce93861a55f00bdfbe98a3d06715f5e3b9b1f355df6832d`.
The identification source snapshot matches its recorded hash. No fitted model
was changed after the fresh validation was observed.

## Fresh heldout validation

Seed 2026121518 changes the noise, adds a 23.7 Hz–.477 Fs chirp, and changes the
pulse/channel amplitudes to .1875 and -.109375. Conditional control histories,
rate, and event phases remain the same. Static/up use the frozen static model;
this is a predeclared experimental comparison, not an implemented production
lookup. Reference peak is .2181 FS. Frozen model/source/input/plan/host/reference
records are identical before and after rendering.

The table compares the nominal double Color formula with the frozen
paired-double endpoint models. Raw complete endpoint windows start at the
actual pulse onset and include its entire tail plus subsequent noise. They do
not claim reconstruction of the original cold-start/control-transition region.

| Input/window | Nominal max / mean-history RMS | Paired-double max / mean-history RMS |
|---|---:|---:|
| Gap, complete endpoint | 5.220e-4 / 7.353e-5 | 4.954e-5 / 1.274e-5 |
| Continuous, complete endpoint | 5.222e-4 / 7.502e-5 | 6.808e-5 / 1.506e-5 |
| Gap, clean pulse | 3.164e-6 / 3.917e-7 | 1.389e-6 / 1.559e-7 |
| Gap, last 200 ms noise | 4.925e-5 / 1.758e-5 | 4.381e-5 / 1.477e-5 |

All three fitted structures improve RMS in all 24 scored history/family/window
comparisons and improve maximum error in 23/24. The retained regression is the
up/continuous pulse interval: paired-double maximum 5.145e-5 to 5.357e-5, while
RMS improves 1.810e-5 to 1.441e-5. For continuous input, the JSON's `clean_pulse`
window label means the same pulse-time interval **with ongoing noise**, not a
noise-free interval. All individual errors and regressions remain in the report.

No complete endpoint case meets maximum absolute error 1e-6. One paired-float
clean-pulse history meets that tolerance, but this is not a full endpoint or
plugin pass. Static/up share an endpoint and are not independent random trials.
All frozen constant endpoints are strictly stable: maximum pole radius
.99818228, minimum Jury margin 4.88758e-6. They are identified only at 96 kHz/
Color .04 and are not extrapolated across controls, rates, or updates.

## Reproduction and artifacts

```sh
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_color_v5.py --generate --render --analyze
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_color_v5.py --identify --freeze --diagnose
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_color_v5.py --fresh-prepare --fresh-render --fresh-analyze
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_color_v5.py --provenance
```

Generation, rendering, and freeze operations require fresh destinations; they
do not overwrite frozen data or refit a frozen model. Training and fresh suites
each contain four files and five reference control cases, with hashes and
declared controls/rates/blocks/frame counts checked. Acceptance metrics use no
time alignment or external output-gain normalization. Coefficient fitting is
explicit model identification, not proof of exactness.

`measurement-results.json` records the direct discriminator;
`identification.json` all four fits and two lattices; `model-freeze.json` the
eight frozen rows; and `diagnostic-predictions.json` the original-seed noise
diagnostic. Fresh results, all regressions, and frozen-before/after records are
under `heldout-seed2026121518/`. Both identification and validation source
snapshots are retained. `provenance.json` hashes sources, public math
dependencies, plans, input/reference WAVs, reports, and snapshots. No proprietary
source or binary inspection was used.
