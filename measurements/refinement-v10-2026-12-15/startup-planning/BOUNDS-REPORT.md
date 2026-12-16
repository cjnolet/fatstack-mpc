# Retained Gain-startup failure: compressor localized

The 44.1 kHz / Gain +36 dB / full-input v9 failure is a linked-compressor
reduction discrepancy. A Gain-detector float boundary alone and the two exact
2.69 ms attack-decay interpretations do not explain it under the declared
shared-upstream/scalar-graph assumptions. No source model is selected here.

This is post-observation identification on retained audio. No reference render,
candidate waveform, product/source change, build, Git operation or device action
was performed. Complete primary raw scores remain the immutable v9 scores,
including the eight-second prefix, all startup samples and tail: maximum
6.192922592163086e-5 FS, complete RMS 1.477993589259211e-6 FS.

## Localization from literal recordings

For the failing full-input case, different live frames run from 58 through 1793;
the error exceeds 1e-6 FS from 151 through 1793. The first 128 live frames differ
by at most one output ULP, 5.960464477539063e-8 FS. From live frame 1794 to the end
of live audio, H2 and reference are bitwise equal. H1 and H2 are byte-identical
on the entire recording, excluding the Gain encoding correction as the cause.

The maximum is live frame 903, right channel. The left channel is quiet enough
to remain below the limiter knee and independently exposes the same relative
gain error:

| Channel | H2 | Reference | H2 minus reference / reference |
| --- | ---: | ---: | ---: |
| Left | .312245935202 | .312223404646 | 7.21616489662e-5 |
| Right | .858102142811 | .858040213585 | 7.21752022121e-5 |

The relative errors agree within 1.36e-8. Full-versus-twice-half ratios at this
frame are approximately .6876602 for H2 and .6876106 for reference. The separate
float inverse below sharpens these into exact necessary reduction words.

At 44.1 kHz every other Gain condition's complete live suffix is bitwise exact
except G4/half and G6/full, whose differences are at most one ULP and confined
to live frames 96–298 around the limiter knee. Those are separate small limiter
approximation differences. The large full-input error persists when output is
below the knee and stops when reduction returns to unity; it is not explained
by the limiter table, held HP coefficients or the already repaired unity-Color
roundoff. The isolated v6 HP2 cold cascade and v8 quiet-Color trace support those
distinctions but do not themselves establish a unique compressor cause.

## Frozen scalar-bound discriminator

`BOUNDS-V2-FROZEN-BEFORE.json` pins the instrument, raw209 source/helper and all
eight existing G2/G4 full/half recordings before computed bounds. It declares
all model assumptions and all six hypotheses. The original diagnostic attempt
hit a binary-search sentinel assertion before any result artifact; its original
source/freeze remain intact, with `BOUNDS-ATTEMPT1-FAILURE.json`. V2 corrects only
sentinel and converged-lane handling in that instrument and is separately frozen.

The complete uncompressed G2 live recordings are bitwise equal between H2 and
reference. The engine inverts the known float graph
`round32(round32(round32(X*B)*L)*C)` for every possible positive float X. Across
8,192 channel points per full/half control, each output has 1–4 admissible X
words; 6,791 have exactly one. No latent X is selected or fitted. Propagating
both extreme X trajectories bounds all possible current detector envelopes.

For every one of the first 4,096 live frames, each channel whose recorded
absolute output is between .001 and .80 FS constrains a common float reduction
R through the unchanged compressor/makeup/limiter float graph. All possible X
words remain bounded; channel R bounds are intersected. This produces 4,072
eligible full-input points and 4,094 half-input points. Noneligible points remain
explicitly masked; they are not removed from primary raw scores.

Each hypothesis uses the unchanged threshold 1, existing detector normalization,
and exact 32.9 ms float-decay release. The attacks are current literal
.00839442, exact 2.69 ms double-decay .008394212184466898, or exact 2.69 ms
float-decay .008394241333007812. Each crosses either the current double Gain
detector input or one float32 rounding boundary after Gain.

| Attack / detector | H2 full compatible | Reference full compatible | Reference half compatible |
| --- | ---: | ---: | ---: |
| Current literal / double Gain | 4072/4072 | 2441/4072 | 4094/4094 |
| Current literal / float Gain | 4072/4072 | 2441/4072 | 4094/4094 |
| 2.69 ms double-decay / double Gain | 2736/4072 | 2441/4072 | 4094/4094 |
| 2.69 ms double-decay / float Gain | 2736/4072 | 2441/4072 | 4094/4094 |
| 2.69 ms float-decay / double Gain | 2834/4072 | 2441/4072 | 4094/4094 |
| 2.69 ms float-decay / float Gain | 2834/4072 | 2441/4072 | 4094/4094 |

Current literal/double Gain passes every H2 point, the required known-source
positive control. All six laws fail the same 1,631 eligible reference points
between live 151 and 1793. At frame 903, reference requires exactly
R=.6876106262207031; current bounds force R=.6876602172851562. Detector float
rounding changes the bounded ratio by roughly 1e-10 here and cannot bridge the
4.9591064453125e-5 reduction gap. The exact 2.69 ms variants do not close it.

## Cheapest next general discriminator

`RECIPROCAL-PROPOSAL.json` proposes a separate frozen scalar-only check of the
standard equivalent-real compressor expressions:

```
fastpow(float(envelope / threshold), -.9f)
fastpow(float(threshold / envelope), +.9f)
```

The public approximate logarithm/exponent need not preserve reciprocal symmetry.
This is a general compression-law distinction with no fitted constant and a
natural exact unity branch after release. The proposal also distinguishes a
float reciprocal of the float ratio from a double reciprocal before rounding.
It has not been run under this evidence lock. A full match would still be
existing-data selection requiring a separately frozen implementation and genuine
fresh validation before promotion.

The bounds are conditional to a shared upstream signal and the declared float
audio graph; they are necessary constraints, not observed proprietary internal
state. They do not prove an exact envelope mechanism. Larger Color/history and
dynamics discrepancies remain open, and whole-plugin identity is not established.
