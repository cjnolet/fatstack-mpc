# Minimal next discriminator

**The coefficient-ramp candidate is rejected for production pending a stable,
independently validated realization.** The domain check finds3 unstable and1
marginal endpoint among24 cases:384kHz down,768kHz static/up, and1536kHz down.
See `candidate-domain-stability.json`. The44.1/96kHz audio improvements remain
research evidence, and96kHz static/up regressions also remain unresolved. Keep
the canonical DSP and validated limiter/Gain changes separate from this code.

Any successor must first establish pole stability over the supported raw and
oversampled internal rates, including intermediate coefficient updates and
approach histories. A pole/DC clamp would be another algorithm and needs new
sample-domain validation; it cannot be treated as an exactness-preserving fix.
The additional16-case schedule check favors repeated float linear32 updates;
one-pole32/64 updates lose on endpoint noise, and linear32/hold32/update64 loses
on dynamic onset samples. Do not repeat those same variants without new evidence.

1. Separate retained filter state from retained coefficient/control endpoints.
   Freeze the3 histories ending at C.04, then insert an identical short silence
   gap before an identical new impulse/noise burst. Choose the gap below the
   separately measured idle-reset interval, and verify that the processor does
   not reinitialize there. Ordinary40Hz transients should decay below tolerance
   before the burst. If burst responses still differ reproducibly, target or
   coefficient endpoints retain history; if they converge, prioritize numerical
   sample-state history. Include repeated-static controls. Use a new noise seed,
   not another amplitude copy of the existing noise.

2. If endpoint differences survive, keep the candidate's float linear32 ramp
   fixed and test a small target-arithmetic set before fitting more constants.
   First vary the currently untested pure-float amplitude calculation:
   `powf(10.f,gainDb*.025f)` versus `powf(10.f,gainDb/40.f)`, alongside the
   current double-pow/cast and sqrt(public-fast-db) forms. Pair only with the
   two standard normalization orders, giving8 variants. Tiny target rounding
   differences can change a stalled endpoint by many ULPs. Require matching
   direction and scale across44.1/96kHz and the C100 anchors; do not choose a
   separate rule per rate. Expand to algebraically equivalent numerator forms
   only if these8 fail and the new burst test supports coefficient endpoints.

3. A surviving arithmetic candidate must improve raw absolute samples on every
   current rate/history group, without reference-static cancellation. Freeze it
   before generating a fresh validation waveform/control trajectory. Then run
   the whole existing suite, including startup and all recording boundaries.

The current evidence does not prove that the reference Color control states use
the candidate's snap rule, nor that Color0 is implemented as a special identity
filter. Those are testable hypotheses. The decisive new fact is reproducible
steady output dependence on approach history, with bitwise identical static
repeats. Stop another free coefficient/physical-frequency fit from substituting
for an explanation of that fact.
