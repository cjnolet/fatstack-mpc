# Startup error depends on prefix and callback geometry

The huge44.1kHz delayed rapid-jump residual is a startup/control/callback
interaction, distinct in scale and trigger from the small C0 compressor
rounding discrepancy. **Immediate block128/63 first100ms outputs are exactly
equal in both actual plugins. Delayed outputs differ substantially in both
plugins**, with a much larger difference in FATSTACK. This existing-data result
does not uniquely blame HP coefficients or identify a private reference clock.

The fixed descriptive selection is all12 saved `automation_jumps` conditions:
44.1/48/96kHz × immediate/delayed × block128/63. Every complete raw stereo
sample, prefix, automation event and tail remains in primary scoring. No new
input, DSP/model/reference audio, library, production source or device action
was created. No32-setting holdout was rescored or used for tuning.

## Complete raw accuracy, all12 conditions

| Rate/history/block | Complete maximum FS | Complete RMS FS | First100ms maximum FS |
| --- | ---: | ---: | ---: |
|44100/immediate/128|.006920874118804932|.0003692723675174014|.005371749401092529|
|44100/immediate/63|.006920874118804932|.0003692723675174014|.005371749401092529|
|44100/delayed/128|.967933502048254|.018129300643019583|.967933502048254|
|44100/delayed/63|.031206250190734863|.00047348819178373884|.00003243883838877082|
|48000/immediate/128|.012788653373718262|.0009221819569090093|.000002616085112094879|
|48000/immediate/63|.012788653373718262|.0009221819569090093|.000002616085112094879|
|48000/delayed/128|.023869693279266357|.0011908050090913946|.000002436339855194092|
|48000/delayed/63|.08910107612609863|.001035521076982541|.00013679172843694687|
|96000/immediate/128|.06703388690948486|.005087310269902305|.00001013372093439102|
|96000/immediate/63|.06703388690948486|.005087310269902305|.00001013372093439102|
|96000/delayed/128|.06805098056793213|.003571804548625154|.000009059906005859375|
|96000/delayed/63|.05951881408691406|.0031318510523318617|.00002401915844529867|

All12 complete scores reproduce the original benchmark. Auxiliary known-prefix
history contrasts use the already-declared input prefix to compare identical
live input/control timelines; this is a causal diagnostic, not fitted output
alignment or replacement of complete primary scores.

For44.1kHz first100ms, direct block128-versus63 output differences are:

| History/actual plugin | Maximum difference FS | RMS difference FS |
| --- | ---: | ---: |
|Immediate/reference|0|0|
|Immediate/FATSTACK|0|0|
|Delayed/reference|.32376184687018394|.07335364690451228|
|Delayed/FATSTACK|1.0025522038340569|.27120776301921373|

The reference's own block dependence is material. It would be incorrect to
assume a block-independent ideal reference and call every callback effect a
replacement-plugin defect. Conversely, FATSTACK's much larger block-dependent
startup response remains an accuracy failure. All rolewise block/history
contrasts, first512 actual samples and full metrics are retained.

## Callback and HP1 counter facts

The public host and current H2 bridge both choose each call end as the minimum
of current offset+block, next event and end of file. Event splits therefore
start new callbacks. Canonical209 divides each callback into chunks<=64 frames.
Its raw activation and HP1 wake see the whole raw input chunk, not only its
first sample. No private state is inferred from that owned-source fact.

At44.1kHz the delayed prefix is353024 frames, a multiple of256. With block63,
the callback containing live onset begins35 samples before it and ends at live
frame1, the first parameter event. That36-sample call contains35 zeros followed
by the first hot live sample. The canonical raw/HP1 gate thus wakes at live−35
and its32-addition HP1 ramp is already held at its endpoint when live input
begins. In both immediate conditions and delayed block128, the first hot raw
chunk begins at live0 and HP1 starts at phase0. This counter derivation requires
no filtering, coefficient calculation or model audio.

This is consistent with the already established v6 chunk-wake semantics; it is
not a new own-wake law or evidence that the accepted isolated HP ramp bits are
wrong. HP2 and Color inputs are filtered stage signals not available in these
saved traces, so their wake positions are **not inferred** here.

All prefixes are multiples of256, preserving the canonical global Color
frameCount mod32 phase at identical live offsets. This does not preserve host
callback phase. The early events at live1/31/63/64/65 repeatedly restart a
callback-local32 clock; the proposed callback-local and current global phase
indices differ at510/512 first live samples in the block128 jump timeline.
Control states may also settle during the long prefix. Thus matching global
mod32 alone does not imply matching startup coefficient/control histories.

The original descriptive script annotated a generic32-sample HP counter at
all rates. That annotation is valid only at44.1kHz: canonical48/96kHz measured
HP coefficients are constant and measuredHpPhase does not advance. The
original frozen output is retained unchanged. RATE-CORRECTED-METADATA.json
keeps all incorrect non44.1 counters under explicit hypothetical keys and sets
their actual-source phase fields to null. Its correction declaration/receipt
and independent readback audit are preserved. All audio, raw activation,
callback and Color phase metadata, and the four44.1 rows, are unchanged.

## Prior equivalence and bounded next mechanism

The exact structural callback-local Color phase law was previously tested by
`tools/research_sample_color_schedule.py`: `(n-offset)&31` versus `n&31`, with
coefficient start/end retained across calls and the first raw snap retained.
At96kHz/block128, a C.86→.04 aligned event107264 gives identical predictions;
for an odd event107239, callback-local full RMS is slightly worse for all three
DF1-double probes. Those unfavorable earlier results remain evidence.

| Old odd-event probe | Global RMS FS | Callback-local RMS FS |
| --- | ---: | ---: |
|quiet noise|2.4175250517614734e-8|2.4189011952724182e-8|
|noise|.00008276074989470777|.00008280952542636832|
|stereo tones|.00039938044811729047|.0003993806032803891|

That was an earlier Color-only prototype driven by separately rounded reference
C0 output, rather than the present complete canonical209 HP/Color/Gain/dynamics
graph and explicit arithmetic. A current209 trial changing only the two target/
interpolation phase tokens to `(offset+n)&31` is therefore a **contextual
revisit**, not untried mathematics. It differs from v7's one-time first-active
frameCount reset, v7's snap removal and v11's first Color-own-wake snap. It
retains coefficient state across callbacks, all control progression, raw first
snap, HP own-wake clocks and double arithmetic.

The parent has prepared that exact two-token trial with the unchanged822 coarse
training records, excluded holdouts and five strict gates. This audit verified
the source/control/runner/selection before build; its separate independent
score auditor was frozen before candidate outputs. The prediction being tested
is complete44.1 delayed-jump max **and** RMS improvement plus broad822 safety;
phase-window gains alone cannot accept it. If it fails, retain the failure and
do not retune this clock to the same recordings.

A later controlled public probe, only if separately authorized/frozen, could
separate two remaining axes using long-settled prefixes N,N+32,N+63 at block63.
N+63 preserves callback alignment but changes absolute mod32; N+32 preserves
absolute mod32 but changes callback/chunk alignment. Keep identical live bytes
and relative event timelines, with the rapid-jump case plus neutral C0/F0/0dB
Gain controls, and full raw scoring. Verify settled-control/activity conditions
rather than assume them. No such probe or parameter plan is prepared here.

## Provenance and checks

FROZEN-BEFORE.json
`cc2481d480ef22c15acfcf154f7e373c7349a64ece5d0cb4d71f778e48d78f95`
pins all12 existing conditions, scripts, canonical094ab6ad source, public host/
H2 schedule source and prior evidence before computation. READBACK-AUDIT.json
reports PASS: all12 complete raw comparisons and all24 role-contrast metric
groups, actual first512 samples, callback walks, global/local phase indices and
rate correction independently reconstruct with compensated energy reduction.
Every frozen original and correction artifact remains unchanged.

The tiny compressor-law discrepancy remains a separate unresolved condition.
This descriptive result supplies no fitted output gain, coefficient/attack
retune, source promotion, full sonic-identity claim, Git/UI/device action or
communication with another chat.
