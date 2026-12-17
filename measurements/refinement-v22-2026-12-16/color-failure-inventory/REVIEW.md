# Remaining Color failures on accepted H2

The priority is the persistent held96kHz/Color25 response, rather than the tiny
guarded history contrast. Its worst complete RMS error is0.0142405064 FS and
peak0.116742864 FS. The largest complete peak overall is0.380330980 FS in mixed
automation; Fatness, Color and Gain all change there, so that peak is not an
isolated Color measurement. Both classes remain unresolved.

This inventory reduces COMPLETED score metadata only. Current baseline is
Root-supplied clean/origin d5460f88308110b7e2b17388835e67e10063689a,
raw H2 SHA677e45b7. H3 is unpromoted and excluded. Only named completed
source/report/score metadata were read. No waveform, NPY/NPZ or host/plugin/
native binary was opened, no DSP/model/compiler ran, no reserved set was read,
and no new reference, canonical/Git or device mutation occurred. V21 packets
remain unchanged.

## Complete-record priorities

All values below are existing unaligned stereo H2/reference scores from
V20/control-wake-recovery/RAW-RESULTS.json, using its `after` results.
Entries include retained repetitions/callback/history conditions, not that
many unique sounds. The full930-entry inventory and top25 rankings accompany
this review; no case was removed because it was inconvenient.

| Class / record | Complete peak FS | Complete RMS FS | Interpretation |
| --- | ---: | ---: | --- |
|96k immediate, held F100/C25/Gnorm1|.116742864|.0142405064|Largest RMS in all930; late held-control problem|
|96k immediate, held F0/C25/Gnorm1|.0558336973|.00764697889|Large failure remains with Fatness0|
|96k delayed, held F100/C25/Gnorm1|.00385579467|.000287781606|Silence history reduces, does not remove, the failure|
|96k immediate, automation_extremes_return|.380330980|.00373613507|Largest peak; all three controls vary|
|96k immediate, automation_jumps|See rankings|.00508731027|Largest automation RMS; all three controls vary|
|44.1k immediate calibrated C12.5/full|.00160321593|.0000347544072|Largest complete EQ-panel peak, at frame401|
|96k cold guarded C25/quarter positive-full|.000262930909|.0000330342864|Complete error dominated by RIGHT prime, not tiny LEFT pulse|

The first held record is
`main-r96000-immediate/grid_F4_C1_G4/probe.wav` (grid C1 means normalized.25).
Its full maximum is RIGHT frame240959, about2.51s after onset. The inherited
first100ms peak/RMS are.0289629400/.00555919244; post100ms they are
.116742864/.0143344956. Calling this only a startup transient is incorrect.
The matching held C0 control at the same F/G has peak.0000481605530 and
RMS.00000133272266. F0/C25 also has its maximum at RIGHT frame312016, with
post100ms RMS.00770641684. These matched settings establish a strong
Color-associated class, including downstream interaction, not a private EQ
node or proof of constant coefficients.

The25 immediate96k/C25 grid entries have mean RMS.00699215711; none passes the
existing numerical tolerance. They contribute67.0683% of the sum of all930
per-record RMS scores. That is an unweighted prioritization statistic, NOT
audio energy or perceptual weighting. Delayed prefixes change complete-RMS
denominators, so the existing active windows and complete scores are both kept.

Across all three rates and both histories, all150 held grid-C25 entries fail
the combined numerical gate. Other Color values still need work: the worst
held grid peaks at C50/C75/C100 are.00173979998/.000316679478/.000177502632 FS.
The calibrated C100 driven-tone panel retains complete RMS around2.43e-5 FS.
Those smaller errors are not discarded by the C25 priority.

## Counts and distinctions

“Held” means all FOUR normalized requested Float32 words remain unchanged
through all events; a Gain no-op is not automation. This is not a claim that
the reference's private memories are settled.

| Disjoint known930 class | Entries | Existing numeric passes | Complete word-exact |
| --- | ---: | ---: | ---: |
|Held positive Color|686|35|0|
|Held C0 controls|172|74|0|
|Changing controls, all mixed F/C/G|72|0|0|
|Total|930|109|0|

The existing numerical rule is peak<=1e-6 FS and zero error RMS, or positive
reference RMS with error/reference RMS<=1e-5, together with that peak rule.
Passing it does not establish sample identity. Tiny silence-floor differences
can make a complete recording non-exact even when the audible region agrees.
The C0 controls also retain non-Color errors; they must not all be attributed
to Color or hidden by a Color correction.

All six automation families vary Fatness, Color AND Gain. In the largest-peak
record, the nearest preceding event at364800 simultaneously changes to F1/C0/
Gnorm1; the peak occurs6889 frames later. This raises a Color-return/interaction
question but does not isolate its cause. The held C25 class dominates RMS and
has direct C0 companions, so it is the better first discriminator target.

## Completed Color-specific evidence

The known930 includes the24 guarded C25/C0 records and84 calibrated EQ records.
Their respective means are1.05245731e-5 and2.90532790e-6 FS; complete maxima
above must not be replaced by much smaller late diagnostic scores.

The V14 completed response summary reports maximum Color/C0 magnitude errors:

| Color | Immediate dB | Silent-first dB |
| --- | ---: | ---: |
|12.5%|.05232023|.04930524|
|25%|.25798240|.01015125|
|50%|.00266872|.00024181|
|75%|.00058663|.00008540|
|100%|.00010790|.00009395|

The C25 maximum occurs at96kHz/20.5Hz; its phase maximum is1.516120 degrees
at95.5Hz. These are secondary response comparisons after the fixed conditioning,
not primary whole-record error or private coefficients. All400/27648 absolute
stationarity-bin failures remain. Reference relative-Color period drift reaches
.01215937dB/.1149871degrees, so held knobs do not prove a fixed private LTI law.

V19's original guarded cold positive-full record has its whole-file maximum
at RIGHT frame15447. In its later pulse window the LEFT peak is only
2.44291601e-10 FS and RIGHT7.46130233e-8 FS. The matched-zero history contrast
on LEFT reaches2.38309261e-10 FS; first pulse words differ by16 ordered Float
words between cold/silent-first, not16 time samples. Those are useful witnesses
but are many orders below the strong held-grid error.

V17's active25→100 experiment has all147 public first-output proxy words
different, but worst post-step raw peak is only3.36574431e-8 FS. Its larger
whole-record scores mostly precede the step in C25 history. This constrains
that one upward transition and does not establish a terminal-C25 law.

The completed exact same-value Color setter test is a null over all12 complete
reference variant pairs. The completed RIGHT-polarity study is likewise a null
for all12 complete LEFT variant pairs, with original cache/pulse/DeltaD and
A/B controls passing. They close those precise interventions only. Neither
justifies repeating them or inferring that magnitude-based dynamics, private
control history, or all other Color paths have been excluded.

## One next intervention, not a fix

Root selected a stronger directional question: compare terminal C25 requested
initially against ONE genuine C100→C25 assignment after sustained public audio.
This approaches the same interior endpoint from above versus below. It tests
an operational Color-associated terminal response, without selecting a Float
stagnation, coefficient-retention, ramp or topology model. The existing owned
smoothFloat snaps on stagnation; Color targets refresh absolutely every32
frames. Whether the reference has a different terminal law remains unmeasured.

DRAFT-PROTOCOL.json specifies exact four-control native vectors, three-control
reference requests, one bit-exact fixed conditioning waveform,1s before the
step and8s afterward, then the untouched624000-frame failing input as suffix.
Both conditioned arms send Color 25 at frame 96000: redundant in the initial
arm and genuine in the descending arm. This controls notification presence
without adding cases. The original failing-case A/B remain event-free exact
cache controls. Full recordings
stay primary, and construction-defined late comparisons retain ordinary
filter/envelope/audio-history carryover rather than calling a difference a
private coefficient measurement. H2 complete predictions and late-path control
must be frozen before any new reference.

The bounded v15 source review (SHA a3bdc7f3) confirms that the exact descending
interior-C25 strong-drive comparison is absent in the named V6/V12 protocols;
V17 terminates at C100. This is bounded noncoverage, not universal novelty. Existing V11 snap, Float/DFI/TDF2/ramp, V16/V18 current-corrector,
raw-six/stability and identity-shortcut failures remain closed. No alternative
model, parameter grid, input generation, acquisition or source freeze is
performed here. Any eventual fix must confront the full930 and all retained
Color panels, not only this first priority.
