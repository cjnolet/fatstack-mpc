# Causal HP1 identification at 48/96 kHz

The frozen nested-FMA float DFI model predicts **all 131,072 raw stereo samples
bitwise** in eight fresh, always-nonzero validation probes. Maximum and RMS
errors are zero, without refitting, masking, trimming, alignment or gain fitting.
This identifies HP1 signal arithmetic in the isolated regime; it does not claim
that the complete plugin is sample-identical.

## Isolation and coefficient evidence

A right-channel constant at the next float above the measured public -100 dB
boundary keeps HP1 awake. Its complete filtered output remains below that
boundary, so the next stages can remain asleep. A slow2^-30-per-sample ramp also
passes this control. The originally suggested2^-22 ramp fails, reaching
1.8591e-5 /3.5458e-5 FS and waking downstream processing; it was excluded.

Sixteen signed full/half binary pulses at distinct left-channel onsets leave the
right waveform bitwise unchanged. Direct first feedthrough is invariant across
all onsets, signs and levels. The first adjacent impulse sample constrains a1;
the following sample constrains a2. Tail-only AR estimates were biased by the
state arithmetic and were not used to broaden a coefficient search.

| Rate | b0 bits | a1 bits | a2 bits |
|---|---|---|---|
| 48 kHz | 0x3f7f8019 | 0xbfff7ffc | 0x3f7f006c |
| 96 kHz | 0x3f7fc004 | 0xbfffbffd | 0x3f7f8016 |

Both rates use b1=-2*b0 and b2=b0. The identified operation order is the
independently authored `step<1>` in frozen `causal-realization/arithmetic.cpp`:

```
y=fma(-a2,y2,fma(-a1,y1,fma(b2,x2,fma(b1,x1,b0*x))));
```

All terms/state and the first multiplication are float. After computing y,
x2=x1, x1=x, y2=y1 and y1=y. The whole right-channel output is bitwise predicted
for all4096 samples under both constant and slow guards at each rate, providing
an independent full-waveform constraint beyond the left impulse prefix.

## Fresh validation and remaining bias

`fresh/COEFFICIENT-FREEZE.json` records the coefficient/model freeze before any
fresh reference render. Seed2026121539 produces new random levels, sparse
binary impulses over nonzero DC, alternating+sparse signals and an offset
chirp through18 kHz, with constant/slow right guards. Every output remains
below the downstream idle floor. `fresh/SUMMARY.json` records complete raw
equality for every sample at both rates. No model/source changed during it.

The zero-input history remains a separate limitation. Right-only probes have
tiny left output up to2.82e-15 /5.56e-15 FS. With delayed signed pulses this
perturbs float feedback state and yields complete stereo raw maxima5.57e-12 /
1.50e-11 FS (RMS7.99e-13 /3.28e-12) for the otherwise identified signal model.
These errors are retained; they were not masked or claimed exact. The initial
analysis's literal-zero gate is therefore recorded as failed, followed by the
explicitly authorized matched-zero/polarity investigation.

Frozen C++ SHA-256:
`e99afe53d0c70bbaec35b1b576237fff9b8f6af86534884be73f299805281392`.

Frozen coefficient record SHA-256:
`bbf107d0e9679d46c95611885720993b236d1204e1ab614a59c1cd62c55f4986`.

No proprietary source/binary analysis, product/core/skin edit, Git operation,
device operation or deployment was performed. The initial host launch rejected
an explicitly supplied warmup0 argument before rendering; omitting that optional
argument uses its documented default0. That failure and recovery are retained.
