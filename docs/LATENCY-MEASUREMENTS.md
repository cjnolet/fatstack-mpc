# Reference-matching latency measurements

Latency is measured separately from sonic error. Primary comparisons retain
complete stereo recordings at their original sample positions, without alignment,
shift, padding, trimming, latency compensation or fitted gain. A measured lag must
be investigated rather than fitted into the model as intentional delay. Future
core candidates need before/after onset measurements under identical conditions;
an unexplained sample shift blocks acceptance even if an aligned score improves.

The December 16 study covers 44.1/48/96 kHz, blocks of 64/127/128 samples,
Color 0/25/100%, Fatness zero, Gain zero dB, and cold/warm startup: 54 conditions,
108 matched impulse/control recordings per role. Warm tests keep a right-channel
1 kHz guard active; cold tests begin in silence. Both public VST3s are hosted
with compensation disabled. All 108 current FATSTACK VST3 recordings match the
accepted native model exactly.

| Quantity | Current FATSTACK VST3 | Sausage Fattener 1.4.1.0 |
| --- | --- | --- |
| Host-reported latency | 0 samples | 0 samples |
| Signal-significant onset relative to input | 0 samples in 54/54 | 0 samples in 54/54 |
| Probe/control words before input impulse | Equal | Tiny differences in 27 cold cases |

The onset threshold was fixed before outputs at 6.25e-9 FS. Reference prefix
differences reach 5.03901569675457e-16 FS and remain in complete raw scores.
An exact tiny word change is therefore distinguished from signal transport.
The rejected Float Color native candidate also has zero onset offset in all 54
conditions; no candidate VST3 was built, so its public reported latency is not
claimed measured.

Impulse peaks occur hundreds of samples after causal onset in some cold cases.
At 44.1 kHz, cold startup and Color 100%, reference/FATSTACK peak offsets
are 330/329 samples in all three block sizes; Color 0/25% peaks match.
These are response-peak timing differences; no waveform shift is applied.
Known-input-time frequency/phase/group-delay tables retain every FFT bin and
undefined crossing. Their scope is this finite signal and startup history, not
a proof of ideal linear behavior for arbitrary input.

The MPC wrapper separately declares 32 samples and implements direct/dry delay
paths. This study does not measure MPC hardware I/O, host compensation or
oversampling-path latency. Future wrapper changes need their own measured checks.

See the [full report and frozen protocol](../measurements/refinement-v15-2026-12-16/latency-check/REPORT.md)
and [iteration overview](../measurements/refinement-v15-2026-12-16/README.md).

## Subsequent local Color test

Iteration 16 records early/late impulse-control pairs at 96 kHz, Color 25%,
Fatness zero and the inherited quarter-Gain bin. All 12 pairs across accepted
native, actual FATSTACK and reference roles/two repeats have zero exact and
signal-significant onset offset, exact prefixes and zero peak offset. The fixed
threshold is 1e-12 FS. Whole stereo raw scores remain at original positions.

The new coefficient-ramp candidate failed the broad sonic gates and was not
promoted or built as an actual VST3/MPC update. Its fresh actual-artifact and
latency validation therefore remained blocked. The measured zero offsets above
apply to the unchanged current implementations, not that rejected candidate.
See the [local report](../measurements/refinement-v16-2026-12-16/color-time-history/REPORT.md).

## Color-transition follow-up

Iteration 17 places pulses at 147 ages around a 96 kHz Color change and repeats
across blocks 64/127/128 and two Gain settings. All 1764 excited impulse/control
pairs per role have zero combined and LEFT significant onset offset at the
fixed 1e-12 FS threshold, with exact full stereo prefixes; native, actual
FATSTACK and reference pass the declared controls. Invariant RIGHT has no
onset: its zero-difference argmax placeholder is not negative latency.

The reference first-output proxy is unchanged from age −1 to age 0, then begins
to change at age 1. That public control-update ordering is separate from causal
audio onset. It does not authorize a one-sample audio delay. No fitted shift,
alignment, trimming or compensation enters the complete stereo comparisons.
No new runtime is promoted. See the [transition study](../measurements/refinement-v17-2026-12-16/README.md).

## Full-waveform error peaks are separate from latency

Iteration 18 displays complete accepted-core/reference waveform comparisons without shifting or fitting either recording. In the delayed 44.1 kHz rapid-automation example, the largest error occurs 151 frames after the live-input boundary. This is the location of an error peak, not a measured transport delay, and no 151-frame delay is added to the model.

The combined rounding candidate fails its audio gates and receives no new actual-plugin/onset validation. The separate off-grid Color-event study reaches source/toolchain metadata preparation only: no host build, input generation or audio runs. Existing measured onset results stand without extrapolating them to an unbuilt candidate. See [iteration 18](../measurements/refinement-v18-2026-12-16/README.md).

## Held-control and automation localization

Iteration 19 retains original sample positions and levels in every primary recording. Under the same delayed 44.1 kHz event cuts, all-neutral controls produce exact LEFT/RIGHT output equality over the first 100 ms. Gain-only or Fatness-only motion restores substantial error. This is conditional control-intervention evidence, not a new general latency measurement. The 151-frame largest-error location remains separate from transport onset; no fitted delay is introduced.

The single dormant-control candidate fails its complete accuracy gates, so no actual candidate plugin/onset validation or promotion follows. Raw desktop comparisons use the core without the enhanced MPC oversampling wrapper. Prior 1x core parity is distinct from capturing the MPC physical audio path; no such hardware measurement occurs in this iteration. See [iteration 19](../measurements/refinement-v19-2026-12-16/README.md).
