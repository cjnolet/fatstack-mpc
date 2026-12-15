# Causal HP2 identification and exact two-HP validation

The frozen two-HP nested-FMA float DFI cascade predicts **all230,400 raw stereo
samples bitwise** across eight independent fresh validation probes at48/96 kHz.
Maximum and RMS errors are zero. There was no refit, masking, trimming,
alignment or gain fitting. Whole-plugin regression remains a separate gate.

## Validated downstream isolation

A right15 Hz sine at4e-5 has reconstructed HP1 peaks1.867e-5 /1.889e-5 FS,
which keep HP2 awake. After twelve0.2-second warmup cycles, measured output
peaks4.425e-6 /4.448e-6 FS remain below the public stage-activity boundary.

At recorded frame0, changing Color to100, Gain to+24 dB, Fatness to100 or all
three leaves the **complete** guard and left-pulse waveforms bitwise unchanged.
A10-times-larger right guard responds to every control change, demonstrating
that these controls detect active processing. This supports downstream
inactivity without treating measured C0 output as an isolated input proxy.

The frozen, freshly validated HP1 model reconstructs the input to HP2. Matched
guard/pulse first samples constrain b0,a1,a2 in at most27 float combinations per
rate, tested with the already identified nested-FMA DFI. Exactly one coefficient
set/rate predicts every complete right-channel training sample bitwise.

| Rate | b0 bits | a1 bits | a2 bits |
|---|---|---|---|
| 48 kHz | 0x3f7f4040 | 0xbfff4000 | 0x3f7e8101 |
| 96 kHz | 0x3f7fa00c | 0xbfff9ffc | 0x3f7f4039 |

Both rates use b1=-2*b0 and b2=b0. Both HP stages use the same float equation:

```
y=fma(-a2,y2,fma(-a1,y1,fma(b2,x2,fma(b1,x1,b0*x))));
```

No physical-frequency/Q retune or broad nominal formula grid was used. Quiet
left-channel training history still has tiny unresolved bias; full stereo raw
maxima are3.65e-14 /2.69e-14 FS and RMS4.92e-15 /2.78e-15. Every error is retained.

## Frozen independent validation

`fresh/COEFFICIENT-FREEZE.json` precedes all fresh reference renders. Seed
2026121549 generates new random levels, alternating+sparse impulses, an offset
chirp through17 kHz and alternating-sign random-duration nonzero steps. Right
guards use new phases and amplitudes3.75e-5 /4.25e-5. All recorded reference
outputs remain below the downstream activity boundary.

The frozen two-stage implementation predicts every recorded sample exactly;
`fresh/SUMMARY.json` reports zero maximum/RMS for each of the eight probes and
unchanged model/kernel/library hashes. No change followed selection/validation.

Frozen source artifacts:

- `identification/arithmetic.cpp`, SHA-256
  `e99afe53d0c70bbaec35b1b576237fff9b8f6af86534884be73f299805281392`.
- `identification/bridge.cpp`, SHA-256
  `b513448782ed1920263eb71dd313cfa14b94d70d5502a2a4506960d150c31d94`.
- `fresh/COEFFICIENT-FREEZE.json`, SHA-256
  `139c154775953999ea6d24e92c0891dfe4b45b63e68e87d8b0c80abd71589185`.

The bridge reproduces the declared64-frame stage wake checks over all13cycles;
the arithmetic kernel and coefficient record specify the signal model. These
causal results do not assert a general hidden module graph or resolve zero-input
denormal behavior. Only owned research/evidence files were written; no product,
core, skin, Git, device or deployment operation occurred.
