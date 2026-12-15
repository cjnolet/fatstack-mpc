# First-wake and closed-loop Color history

The new bounded measurements show component-dependent endpoint history. A
delayed first wake changes Color1 feedthrough by three float ULP. One and four
closed control loops leave feedthrough unchanged but change the later impulse
response. These observations do not uniquely select a general update law, and
no target bandwidth or conditional production lookup was fitted.

Everything was declared and hash-frozen before 40 new public reference WAVs.
At 96 kHz, four histories end at the same 5-second left probe:

- Immediate first wake, Color1 held throughout.
- First wake delayed until .75 seconds, with Color1 requested during silence.
- Immediate wake, one final Color1→.04→1 loop.
- Immediate wake, four Color1→.04→1 loops.

Immediate/delayed right primes last .25 seconds. All histories then share the
same raw9.8e-6 right guard, including identical40/6720Hz changes during every
down/up slot. Slots run3.0–4.75 seconds, .25 seconds each. No-loop/unused slots
send Fatness0 no-ops at the same event frames; every event and final probe is
at global32 phase0. The final return-to-probe wait is .25 seconds for every
history. Zero and signed full/half binary left probes use both exact public
quarter/eighth Gain bins.

All causal checks pass across the entire post-settling loop/probe interval:
right output has exact power-of-two equality, quarter output never exceeds
6.1539141e-6 FS, left differential responses agree exactly after4/8 scaling,
and the longest inferred pre-Gain quiet run is .249333 seconds, below one
second. This controls ordinary stage sleeping and downstream reactivation.
All controls/zeros/transitions and complete recordings remain in the evidence.

| History | Direct b0 bits | Delta from immediate | a1 center bits | a2 center bits | b2 center bits |
|---|---:|---:|---:|---:|---:|
| Immediate/no loop | 1067434512 | 0 | 3217137456 | 1059846624 | 1054403485 |
| Delayed/no loop | 1067434509 | -3 | 3217137465 | 1059846638 | 1054403497 |
| Immediate/one loop | 1067434512 | 0 | 3217137456 | 1059846624 | 1054403481 |
| Immediate/four loops | 1067434512 | 0 | 3217137456 | 1059846624 | 1054403505 |

All eight sign/amplitude/scalar combinations corroborate each direct b0.
The other columns are equation-grounded nearest-float centers under the
previously supported chained-FMA/b1=a1 hypothesis; they are not newly selected
exact coefficient bits. The existing binary-impulse b2 ambiguity remains.
The immediate/no-loop centers reproduce the earlier isolated Color1 result.

For the positive full probe, complete left endpoint differences versus immediate
no-loop are max/RMS1.79057e-12/3.36659e-14 for delayed wake,
3.69482e-13/5.73763e-15 for one loop, and1.81899e-12/2.83503e-14 for four loops.
These are raw history contrasts at known positions/levels, not whole-plugin
accuracy scores. First two odd impulse samples remain identical across loop
counts while the third and subsequent samples change, so feedthrough alone
cannot characterize the retained endpoint.

The observed component spans are at most24 float-bit steps. They do not exceed
the conditional32-ULP span of a self-correcting ramp at an equal fixed target.
That conditional bound does not apply to previous-target-difference
accumulation. Conversely, unchanged b0 does not reject that broader drift
family: different coefficients can accumulate or cancel rounding differently.
Delayed wake is evidence of initialization/control history, not proof that its
held coefficients are the intended target. Parameter-event state changes and
remaining control-state differences also remain alternatives.

No general model is selected from these observations. A proposed update law
must predict all four histories, the complete vector/response and elapsed-time
controls without changing a target formula after the fact. Another selected
model would need a new freeze and independent control sequence. Current
production and frozen v0.2.6 candidate c6f remain unchanged.

run.py reproduces preparation/render/analysis; summarize.py produces the compact
table. DECLARATION.json, FROZEN-BEFORE/AFTER.json and RENDER-PROVENANCE.json pin
inputs, plans, copied generic host and reference binary before audio. RESULTS
and SUMMARY retain every observation and criterion. No product/core/UI, Git,
installation or device operation was performed.
