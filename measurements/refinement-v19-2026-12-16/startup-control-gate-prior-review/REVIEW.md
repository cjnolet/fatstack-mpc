# 44.1 kHz startup, stage wake and control-smoothing prior review

Do not select simple per-stage Gain-smoother freezing as the explanation of the
large delayed transient. Although no exact previously completed per-stage
Gain/makeup/threshold-smoother-gating candidate was found in this bounded source
inventory, the admitted nondefault negative-Gain silent-first controls strongly
constrain that graph. The next contextual question is HP2/later-stage behavior
under the short irregular callbacks and long prefix, while preserving the
already validated HP coefficient/kernel/own-wake law.

No numerical model, trace, prediction, coefficient calculation, candidate patch,
new audio read/render, build, runtime/Git/UI or device change is made here.
New held-control values below are only Root-supplied observations, not new
output files read by this reviewer.

## Updated localization, with limits

Root reports complete pictured peak/RMS .9679335/.0181293. Holding Color0 gives
.9631117/.0180596, while Gainheld0dB gives .3575016/.00441578 and Fatnessheld0
.3472195/.00572916. The original versus Color0 first20ms RMS/referenceRMS are
.48763/.14912 and .48575/.15026. Color0 reduces the post100ms remainder strongly,
but leaves the early burst.

This argues against selecting a Color-only epoch to repair the large early
burst. Gain/Fatness interventions also change level, compression, makeup,
limiting and stage activity. Their improvements do not prove defective Gain
smoothing, defective Fatness targets or an HP coefficient error. The forthcoming
complete held-factorial test remains a public full-chain intervention, including
the all-held arm; Fatness0 can still compress and all-held is not pure HP.

The older closed V12 startup/callback study already found that immediate
block128/63 first100ms outputs are exact within each actual product, while
delayed outputs differ within both products: reference max/RMS difference
.32376184687018394/.07335364690451228 FS and FATSTACK
1.0025522038340569/.27120776301921373 FS. Reference itself has callback/history
behavior here. A context-free buffer-independent replacement target would be
wrongly imposed. The much larger owned mismatch still needs an explanation.

## Actual accepted source graph

Accepted authoritative209 is byte-identical to canonical snapshot094ab6ad.
In its per-callback chunks of at most64 frames:

1. Load raw input. The one-time raw activation test scans the whole current
   chunk, so a later hot sample may activate at its beginning.
2. Precompute every control sample: Gain dB, makeup dB, linear threshold,
   Color frequency/gain, knee and Output update unconditionally, before the
   downstream stage gates are evaluated. The global counter also advances.
3. Process HP1, HP2 and Color in order. Each gate scans its own input chunk,
   after the preceding stage produced that entire chunk. At44.1k each measured
   HP section emits its current coefficients, then performs its own32 Float
   additions only while that section is awake. Reactivation retains endpoints.
   The two audio memories and phase counters are independent.
4. Input Gain then evaluates its own gate. Its already-precomputed Gain control
   has continued through silence. No Gain-control reset or snap occurs on wake.
5. The compressor evaluates its own gate, but its envelope recurrence runs
   unconditionally from the stage input. The gate controls whether compressor/
   makeup audio processing or bypass is emitted. Its threshold/makeup controls
   were precomputed before this gate and continued through silence.
6. Limiter activity controls audio processing, while its knee smoother likewise
   continued. The existing stereo link, scalar graph and Output remain separate.

Gain/Fatness public changes therefore do not feed back to the accepted HP
inputs, coefficients or own-wake tests. They can change later drive and memory.
That is an owned-source constraint, not observation of the reference's private
nodes. At48/96k the identified HP coefficients are constant; the32-addition
measured startup counters only apply to44.1k.

A proposed own-stage control freeze would be more than gating the current top
control loop with an old awake flag. Gain/compressor wake is not known until
the preceding audio buffers exist. A previous-chunk flag would impose another
control delay. Any future graph would need exact cold/reset, own-wake, sleep,
reactivation, callback and wake-snap policies before any prediction; no such
graph is implemented or selected here.

## Simple Gain freezing is strongly constrained already

The admitted V12 `color25-direct-ftz` negative-silent-first C0 quarter/eighth
records set fixed nondefault negative Gain before an eight-second literal-zero
prefix, then the common RIGHT prime. Their complete accepted/reference raw
maxima are approximately1.581174e-15 and7.905868e-16 FS, including prefix, first
wake, prime and tail. Fatness0 has threshold/makeup reset-default targets, Color
is zero, and the prime activates the signal path; these are useful Gain controls.

Accepted Gain has evolved to the requested nondefault target during the prefix.
A literal freeze of Gain at its reset0dB until its own first wake would start a
new control trajectory there instead. It cannot simply be asserted compatible
with those already exceptionally close complete startup records. A separate
wake snap or initial-target policy could evade that particular premise, but is
a different state-transition hypothesis, not a rescue of simple freezing. This
review makes no numerical candidate prediction or exhaustive incompatibility
proof; those control records are mandatory prior counterchecks.

The V9 fixed-Gain confirmation is another strong guard: its seven Gain values,
full/half signals and rounded eight-second positive-zero prefixes are set before
prepare, with no events. All42 held windows match reference bitwise;39 complete
live suffixes match. The known44.1k Gain+36 full-input startup discrepancy is only
6.192922592163086e-5 FS, with first128 live frames differing by at most one
output ULP. Any new Gain initialization/wake policy must preserve this much
closer known regime, rather than only reduce the large mixed macro residual.

These are chiefly Gain constraints. They do not establish that nondefault
Fatness threshold/makeup smoothers advance identically during silence. Broad
static grids with delayed nonzero Fatness are necessary additional guards;
aggregate means alone do not identify those private control states.

The V15 latency study does **not** constrain freezing Gain/makeup/threshold:
its Gain is normalized.5 and Fatness0, so all three targets already equal their
reset values. Zero measured onset there cannot validate a nondefault-state
smoother policy. The static C25 localization likewise holds Gain0dB and cannot
by itself distinguish Gain advance/freeze at a nondefault target.

## Exact HP2 wake evidence includes one-frame calls

The HP2 own-wake law was not inferred only from64-frame buffers:

| Closed study | Actual scope and observation |
| --- | --- |
| V6 HP1 isolated full waveform validation | Hostblock1;8 new random/sparse records;1536 active stereo samples exact, later stages asleep |
| V6 HP2/cascade fresh full waveform validation | `fresh-provenance.json` explicitly says `--block-size 1`;8 random/sparse records at onsets5/29/67/131;1024 active stereo samples exact, both HP stages deliberately wake together and later stages sleep |
| V6 `hp-stage-wake` own-versus-shared discriminator | Hostblock1;9 cold onsets0/1/30/31/32/62/63/64/65; all18 first-HP2 stereo samples exact for its own phase0,0/18 for HP1's already-advanced phase |
| V6 complete-processor own-wake integration | Preserves these isolated results and all18 targeted first-HP2 samples; larger-chunk legacy data cannot distinguish the two clocks when stages already wake together |

For the block1 impulse at onset0, the closed report records first HP1 output
1.22592008e-8 FS, below the downstream threshold. HP2 sleeps, then wakes on the
next sample and uses its own initial b0 (about.000050214), not its phase-one
value (about.031199). No fitted downstream scalar explains this witness: all
later stages remain asleep. Replacing own wake with a shared clock or assuming
HP2 starts after the first input unconditionally would contradict this evidence.

There is also relevant **irregular-callback data**, with narrower inference:
V6 HP1 scheduling probes use blocks1/31/63/64/65 and an explicit block64 no-op
plan with cuts1/31/63/64/65. That plan gives the early1/30/32/1/1 segments of
interest. It demonstrates the scheduling context is not wholly unmeasured.
However, its scheduling/diagonal observations are not an independently locked
HP2 full-waveform plus active-Gain/dynamics validation under the entire delayed
rapid-macro context. The strongest isolated HP2 independent full-waveform proof
uses one-frame callbacks and simultaneous-wake guards. The separate own-wake
discriminator proves the first own-wake sample, not every later irregular chunk.

No exact isolated validation was found combining all of: long silent prefix,
HP1-first/HP2-later activation, the1/30/32/1/1 irregular calls, full HP2 state
trajectory and active Gain/dynamics. This is a bounded coverage gap, not evidence
that the measured law is wrong, and not permission to retune its bits/steps.
The neutral held-factorial arms can assess whether the remaining discrepancy
survives reduced drive before any new stage-specific design is selected.

V12's accepted-source callback walk further shows delayed block63 starts a
36-frame call35 samples before live onset, consuming its HP1 ramp before live
input. Delayed block128 and immediate calls start the first hot chunk at live0.
That explains an owned schedule distinction only. HP2's input is filtered audio;
its exact macro wake is not derivable from raw input/callback metadata alone.
Do not label an uncomputed HP2 wake or phase as observed reference state.

## Prior candidates and failures retained

A bounded text inventory over tools and closed V4–V16 reports/declared source
patches found no completed graph that freezes the Gain/makeup/threshold control
smoothers specifically on each stage's sleep. This is not a universal novelty
claim. The inspected older idle-gate generator updates these smoothers before
all gates, just like209. Its keep/reset alternatives concern filter audio state
on wake, not per-stage control advance. Later HP own-wake, Color first-snap,
callback/activation clocks, floor and precision patches retain those smoother
updates. An abstract suggestion to suspend state during sleep is not a tested
complete candidate.

Existing unfavorable results must not be renamed as support:

- V4 physical HP-startup blends/endpoint choices are older partial improvements
  with regressions, superseded by the exact isolated reconstruction.
- V5 gate-only/keep-vs-reset full-path prototypes have retained regressions;
  they are not per-stage smoother-gating tests.
- V6 shared HP phase is rejected by the18 first-wake samples. Independent HP
  clocks are already present in209, so reintroducing them is not a new fix.
- V7 first-active Color-clock reset and V11 first-own-Color snap fail their own
  gates; V12 callback-local Color phase fails all five broad gates.
- V10 detector-input Float projection leaves its separate targeted Gain-startup
  output unchanged and fails selection although6/9 gates pass. Constant detector-coordinate
  scaling, initial-attack-only explanation, permitted Float envelope variants
  and previous-envelope one-sample clock all fail their conditional constraints.
- Approximate standard-log/reciprocal alternatives and other compressor-law
  investigations have their own closed failures; a small Gain-startup reduction
  cannot be substituted for solving the much larger joint macro.

The different scale and control histories matter: the old F0/C0 Gain-startup
failure is a conditional linked-compressor discrepancy with much smaller error.
It cannot automatically identify the cause of this dense mixed-control startup
burst. Conversely, the big burst does not invalidate those exact isolated HP,
quiet Gain and first-wake constraints.

## Bounded recommendation

First use the proposed full held-factorial arms and exact source/callback
context to assess the neutral remainder; retain all original samples, cuts,
setter order, controls, significant-onset and complete accuracy scores. If a
later accepted-source trace is separately authorized, it should log stage input,
output and first-wake/HP-counter/control trajectories without changing any public
output word. Such a trace observes the owned implementation only. It could
locate which owned premise needs a public discriminator; it cannot be treated
as a reference internal trace or used to inject a correction.

Do not select Gain freezing, a new HP phase, control timing, envelope law or
precision graph from this review. It identifies an existing Gain countercheck,
strong own-wake evidence and one remaining contextual coverage gap. No reserved
offgrid32/C.067/fresh72 or new experiment outputs were accessed.
