# Independent read-only idle-stage review

`idle_timeout_review.py` reads the root-owned idle recordings and writes
`idle-timeout-review.json`. No additional probe or product change was needed.
Carrier slope and complex-response fits are identification diagnostics only;
they are never acceptance scores or output gain corrections.

The recordings rule out one final-output gate controlling the entire plugin.
After a kick, F25/F50/F100 and positive-Gain cases become a zero-phase scalar
multiple of raw input at frame 51520 (44.1 kHz) or 99520 (96 kHz), although their
final output stays above 1e-5 thereafter. Thus filters can become inactive while
later gain/makeup stages remain active.

The 96 kHz negative-Gain kick17 case has three distinct transitions:

| Frame | Change | Interpretation |
|---:|---|---|
| 97792 | Magnitude .28177→.25115; HP phase remains | Approximately +1 dB makeup/limiter normalization bypasses |
| 99456 | Magnitude .25115→.99982; HP phase remains | Negative Input Gain bypasses |
| 99520 | Phase becomes zero and magnitude becomes one | Remaining high-pass processing bypasses |

At 44.1 kHz, makeup bypasses at 50368, one high-pass phase change appears at 51008,
and the final identity transition is at 51520. These changes are consistent with
separate stage timers, including separate filters, using their own input/output
activity. A timer based solely on final output misses negative-Gain identity by
1152 frames at 44.1 kHz and 1728 frames at 96 kHz.

For the ordinary F0 kicks, the candidate deadline

```
ceil((lastAboveThreshold + 1)/64)*64 + ceil(sampleRate/64)*64
```

matches five of the six observations. The 44.1 kHz kick8193 exception predicts
58624 but changes at 58880: an extra 256 frames, consistent with an upstream
stage remaining active longer than the combined external waveform. These data
support stage-local activity and approximately one second of quiet in short
chunks; they do not identify every internal timer or threshold comparison.

Rare samples near carrier zero crossings differ by about 1e-18 even after the
path bypasses. Therefore a strict requirement that every remaining sample be
bitwise equal can report a misleadingly late time. The JSON retains that strict
suffix separately from the first exact 32-sample window and a sustained identity
criterion bounded by 2e-18. The latter two recover the reported 96 kHz transitions.
