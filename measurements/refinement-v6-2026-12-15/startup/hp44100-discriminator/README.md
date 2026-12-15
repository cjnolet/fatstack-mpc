# Isolated 44.1 kHz HP1 startup reconstruction

A frozen, independently reconstructed float HP1 model matches all 1,536 active
stereo samples in eight new complete waveform recordings **bit for bit**. Across
the complete recordings, including all preactivation silence, worst raw error is
1.00000005e-18 FS. The reference produces a tiny additive signal during zero
input; the research model emits zero. No alignment, gain fitting, startup removal
or output normalization was used.

This is a result for the isolated first high-pass section at 44.1 kHz. It does
not establish a complete FATSTACK/Sausage Fattener match. The production source,
plugin, UI, Git history and MPC were not changed by this experiment.

## Isolating the section

With one-frame host blocks, a right-channel linear ramp awakens HP1 while its
second difference vanishes. HP1's right output stays below the independent HP2
wake boundary. Tiny left impulses or waveforms then reveal HP1 directly, with
HP2, Color EQ, input gain, makeup and limiter asleep. Every validation recording
checks that both observed HP1 outputs stay below the downstream wake boundary.

The identification guard is `(n+1)*2^-16`, and the left impulse is `2^-24`.
Its guard peak is 2.901399e-8 FS; the maximum left peak across all 41 onsets is
below 1e-5 FS. Signed and half-amplitude controls retain tiny additive noise
rather than subtracting it away.

The frozen full-model validation uses seed **2026121534**, new activation onsets,
signed sparse pulses and random integer waveforms, with a doubled right guard.
The reference guard peak is 5.802798e-8 FS and largest left peak is 1.803762e-6 FS.
All isolation requirements pass. All 96 active stereo frames per recording
match exactly; only the preactivation additive signal remains in the raw error.

## Reconstructed observable coefficients

All coefficients and state are float32. At first activation, use these current
coefficients, then add their float steps after each sample for 32 samples. Hold
the accumulated endpoints thereafter. Numerator coefficients obey `b1=-2*b0`
and `b2=b0`.

| Coefficient | Initial float bits | Step or observable increment | Held endpoint bits |
|---|---|---|---|
| b0 | `0x38529c89` | float `0x3cff7183` | `0x3f7f74cb` |
| a1 | `0x3ffd47f6` | float `0xbdfe5e50` | `0xbfff74aa` |
| a2 | `0x3f7a9d15` | coefficient bit pattern + `0x2266` each phase | `0x3f7ee9d5` |

The representative a2 float step in `HP1-model.cpp` reproduces this exact curve.
Several nearby hidden step floats would produce the same rounded accumulated
coefficients, so its hidden step is not uniquely identified.

State evaluation uses chained float FMAs in this order: `b0*x`, `b1*x1`,
`b2*x2`, `-a1*y1`, `-a2*y2`. Adjacent-impulse equations uniquely identify the a1
start/step within the bounded 4,225-candidate float neighborhood, matching 31/31
values. The measured a2 curve and this FMA order match 39/39 two-step values;
the alternative orders match only 20 or 22. These equations condition on the
public direct-form-I numerator shape; fresh full-waveform validation then
tests the complete resulting model.

Endpoint interpolation fails because repeated float additions retain drift.
For example, b0's consistent inferred intended target is `0x3f7f74cd`, but the
observable held endpoint is two float ULPs lower. The audio uniquely establishes
the observable curve, rather than the hidden intended target. No physical
frequency/Q retuning was used.

## Scheduling and reactivation

Cold impulses and signed alternating guards were rendered with host blocks
1/31/63/64/65, plus no-op events at frames 1/31/63/64/65. Activation follows the
start of the active process subchunk. A one-frame subchunk can leave HP2 and
makeup asleep, exposing b0 directly; a larger chunk can awaken those stages
using later samples in the same chunk. This difference must be separated from
coefficient arithmetic and global gain.

The b0-only lock passes nine future activation/phase probes and six three-second
reactivation probes exactly. Reactivation retains `0x3f7f74cb`; it does not rerun
the startup ramp. The constant just-above-threshold reactivation guard also
remains below the downstream wake boundary after HP1.

The original quadratic diagonal approximation and its preliminary lock remain
preserved. Their public-gain hypothesis contained a mistaken db1 literal; the
correction is explicitly retained in `ramp-isolation-analysis.json`:
`fast_db(1)=1.1219635009765625`, and its product with measured public limiter
normalization is `1.1219476221333284`. No final model relies on the mistaken
literal or on factoring global gain.

## Evidence and reproduction

`HP1-FULL-MODEL-LOCK.json` pins the research source before the new waveform
inputs and reference renders. `full-model-unseen-results.json` retains complete
raw metrics, input/output hashes, guard checks and compilation provenance.
`denominator-derivation.json` retains the bounded arithmetic discriminator.
`HP1-RAMP-LOCK.json` and `locked-validation.json` retain the earlier b0-only
freeze and all 15 future/reentry observations.

`tools/research_hp_startup_discriminator_v6.py` reproduces the input generation,
black-box renders, analytic derivation and validation. Existing evidence folders
are frozen; input/render commands refuse overwrites. Generated WAVs and the
local model dylib remain local. Only scripts, research source, metrics, hashes
and documentation belong in a checkpoint.
