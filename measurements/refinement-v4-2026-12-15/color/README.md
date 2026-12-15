# Color state and endpoint discriminator

No production Color change is retained. Both the unguarded float coefficient
ramp and the later rate-guarded whole-plugin trial are rejected. The guard
passed the requested finite stability grid, but compiled audio comparisons
regressed overall: broad-suite median waveform error went from -64.63 to
-63.99 dB, and worst sample error from .06325 to .06473 FS. The current v0.2.4
production candidate retains the existing double Color coefficients and ramp.

## What silence separates

The fresh 96 kHz probe uses seed 2026121504, Fatness 0/Gain 0, and identical
final Color .04 values reached from static .04, 0, and .86 histories. A repeated
static case controls determinism. Controls change at .35 seconds; subsequent
silent gaps are approximately 125, 250, 500, 750, and 1250 ms. Each gap ends in
the same signed pulse, 128 silent samples, then identical fresh noise. Paired
recordings without the pulses cancel prior tails for feedthrough diagnostics.
The maximum reference output is .1581 FS, below the limiter knee.

The up-from-0 response becomes **bitwise identical** to static .04 after the
250 ms gap, including subsequent noise, and remains identical after later
gaps. This supports audio-state history as the source of the smaller up/static
difference in this experiment.

The down-from-.86 response remains different after every gap. After the 750 ms
gap, the pre-pulse difference is below 1e-19 FS, yet the following first 128
pulse samples differ by 2.674e-6 FS and the later noise differs by 9.792e-5 FS
maximum / 2.765e-5 FS RMS. After 1.25 seconds the pre-pulse outputs are exactly
equal, while those same response differences remain. A lingering audio tail
cannot explain that reproducible feedthrough difference.

Paired pulse increments give Color feedthrough ratios around 1.00006884 for
static/up and 1.00006650 for down. These ratios are separately rounded
measurements, not exact coefficient bit identification. They establish an
endpoint difference without choosing a biquad coefficient formula. The data
do not distinguish retained coefficient state from a retained control state.
The 1.25-second gap is an idle/reset control; identical pre-pulse output does
not by itself prove which internal stages reset.

## Eight bounded target-math alternatives

The declared set has four amplitude calculations, each with common reciprocal
or per-coefficient division:

- Double `pow(10, gain/40)` followed by float conversion.
- Float `pow(10.f, gain*.025f)`.
- Float `pow(10.f, gain/40.f)`.
- `sqrt(public_fast_db(gain))`.

Frequency, bandwidth 1.893, the repeated float coefficient ramp, and the explicit
Color0/activation hypothesis are fixed. The old double-pow and sqrt/public-db
forms are controls; they are not revived production proposals.

All eight produce the same measured-model endpoint b0 values at .04 and cannot
resolve the remaining feedthrough mismatch. Their other coefficients differ.
Only the old sqrt/public-db common-reciprocal control slightly improves the
fresh down-history noise RMS, 1.309e-5 to 1.158e-5; most alternatives worsen it
to about 1.389e-4. Leading feedthrough alone therefore does not identify the
whole filter, and this is not a new validated algorithm improvement.

All eight fail per-sample Jury stability in 30 of 69 tested rate/history cases.
The grid covers 23 unique rates from standard raw rates 8–384 kHz and internal
factors 1/2/4/8, with three histories each. The first counterexample already
appears during 192 kHz startup: frame 222 is marginal, and a later denominator
DC margin reaches -2.384e-7 despite a stable endpoint. The existing double
coefficient/interpolation baseline has zero failures on this same grid.

## Separate guarded-band precondition

At the parent's request, the unchanged v3 candidate header was checked only at
44.1, 48, 88.2, and 96 kHz for all 129 target Colors `i/128`, with initial
Colors 0/.5/1. Each case has .1 seconds of initial control followed by .3 seconds
of final control. All 1,548 cases and 42,771,240 per-sample coefficient checks
pass strict Jury conditions. The smallest observed DC margin is 4.88758e-6.

This was a finite-grid precondition for a private model using float
coefficients only in that band and existing double math elsewhere. That
compiled trial has now run and been rejected; see `../guarded-color-analysis/`
and the reused automation suite's `analysis-guardedcolorv4.json`.
It does not rehabilitate unguarded use, prove every continuous sample rate or
control history, or establish reference accuracy. No shared DSP source was
edited by this research agent.

The guarded trial also included separately studied normalization/release
updates, so it is not evidence isolating every regression to a single
coefficient operation. Compared with frozen v0.2.3, Color-only automation
maximum improved .014576 to .012559 FS while its median waveform error worsened
-66.235 to -65.898 dB. Combined automation maximum worsened .006699 to .008405
FS and median error worsened -65.870 to -65.213 dB. These mixed outcomes did not
justify retaining the prototype. Broad mean absolute level error also worsened
.00215 to .00239 dB; settled mean level error approximately doubled.

## Final disposition

The silence-gap discrimination remains useful measured evidence. Neither the
target-math variants nor the guarded float ramp yielded an accepted production
Color improvement. No sample-equality claim is made, and the rejected prototype
remains separate from the v0.2.4 production source.

## Reproduction and evidence

```sh
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_color_v4.py --generate --render --analyze
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_color_v4.py --variants
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_color_v4.py --band-stability
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_color_v4.py --provenance
```

Generation/rendering require fresh destinations and never overwrite reference
audio. Analysis verifies input hashes and declared reference control, event,
rate, block, and frame metadata. Raw waveform metrics use no fitted gain or
alignment. Feedthrough ratios are diagnostics only. Noise bursts repeat within
the input; repeated gaps are not independent random trials. Selecting a formula
on the pulse makes subsequent noise a separate segment, not a globally unseen
benchmark.

`gap-results.json` contains the direct experiment; `target-variant-results.json`
the eight alternatives and full-domain failures; and `guarded-band-stability.json`
the separate 1,548-case precondition. Exact C++ helpers and a Python source
snapshot are preserved. `provenance.json` hashes sources, dependencies, plans,
inputs, references, and reports. Host/reference binary hashes are explicitly
post-run observations, not render-time attestations.
