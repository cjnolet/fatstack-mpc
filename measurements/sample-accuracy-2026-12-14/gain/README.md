# Gain automation topology

`tools/research_sample_gain.py` renders constant F0 / C50 / G0 baselines for the
existing independently seeded automation suite, then compares explicit signal
paths against the original Gain automation reference audio. No parameters,
alignment, or output normalization were fitted. The reference Gain parameter
mapping is `72 * (normalized - .5)` dB.

The supported Gain implementation is separate from Fatness:

```cpp
float inputGainDbState = 0.f;
float next = std::fma(controlDecay,
                     inputGainDbState - rawInputGainDb,
                     rawInputGainDb);
if (next == inputGainDbState) next = rawInputGainDb;
inputGainDbState = next;
float inputGain = fatstackMath::decibels(inputGainDbState);
```

Use the same independently recovered control-decay bits as makeup: 0x3f7f6b80 at
44.1 kHz and 0x3f7fbc00 at 96 kHz. Apply this gain after the high-pass/Color filters,
to both audio and compressor detector input, before the linked envelope follower.
Fatness makeup and the smoothed Fatness threshold remain separate.

Quiet noise stays below compression in all step windows and isolates the audio
Gain law. Across both rates and all three directions (0→−18→+18→0 dB), the float
FMA/snap plus public fastapprox dB law gives maximum sample error 9.934e-10 FS and
mean window RMS 4.678e-11. The current double nominal-10-ms smoother plus ordinary
dB conversion gives maximum 1.439e-5 and mean RMS 3.210e-7. The two later held-out
directions have maximum 9.934e-10 and mean RMS 6.876e-11 with the new law.

Loud noise and stereo tones retain approximately .0118 FS maximum error, showing
that correcting the Gain audio law alone does not resolve all compressor/limiter
error. Their maximum errors improve modestly from .0126 FS. These are isolated
reference-linear-path experiments; actual candidate builds still require the
full hold-out matrix and simultaneous-automation validation.

Rejected alternatives:

| Alternative | Maximum loud error |
|---|---:|
| Combined makeup target 1+39F+G and smoothed threshold db(-34F-G) | .725 FS |
| Same exact Gain audio law, but Gain multiplied after the envelope follower | .681 FS |
| Gain before the filters | .0729 FS |

Before-filter placement also fails quiet noise decisively (1.05e-4 maximum and
4.39e-6 mean RMS, versus 9.93e-10 / 4.68e-11 after the filters). This comparison
uses `measured_linear(input*(gain-1)) + exactReferenceBaseline`, cancelling the
fixed filter-model bias. The remaining approximation is the filter response to
the modulation delta, so this is a placement rejection rather than a proof of
exact filter coefficients.

Reports: `gain-topology-validation.json` (8 models, 18 windows each) and
`placement-validation.json`. `placement_check.py` reproduces the placement study.
The main script embeds the own C++ helper, compiles it with `-fno-fast-math`, and
records the source/header hashes for reproducibility.

Reference source and plugin binaries were not inspected or modified.
