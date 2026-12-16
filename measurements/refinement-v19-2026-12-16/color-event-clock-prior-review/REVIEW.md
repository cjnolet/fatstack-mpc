# Bounded prior inventory: Color-value-change coefficient epochs

No previous complete candidate with the exact requested trigger and continuity
contract was found in the named sources reviewed. This is bounded absence,
not a prediction of improvement or proof of the reference's private clock.
No candidate source, target calculation, numerical prediction, render or trial
is created by this review. Every previous rejection retains its original scope.

The question is specifically a Color coefficient-interpolation epoch reset only
when the public normalized Color value changes, preserving audio/filter state,
control-smoother state, high-pass scheduling and the global frame counter, with
continuity anchored at the coefficients otherwise emitted at that sample. None
of the compared graphs below implements that complete contract.

| Named prior | Actual trigger and state operation | Difference from the requested graph |
| --- | --- | --- |
| V7 first-active clock H1, source51add302… | Appends `frameCount=0` once in first raw `newActivation`; existing first coefficient snap and smoothing remain | No Color-value comparison; resets the existing global counter rather than a separate event epoch; no continuity anchor for later requests |
| V12 callback-phase H1, sourcea671c43b… | Uses `unsigned(offset+n)&31u` for target updates and interpolation instead of global `frameCount&31u` | Restarts phase every actual callback, including callbacks with unchanged Color; retained coefficient state is not explicitly rebased at an event to its otherwise-emitted coefficient |
| V11 own-Color-wake, source5eaae314… | Changes the first coefficient snap from first raw activity to the Color stage's own first awake condition | Changes the first snap, not the global coefficient epoch or a parameter-change clock |
| Old V3/V4 zero-to-positive checks | Under declared older branches, `previous==0 && color!=0` snaps running coefficients/targets to newly calculated target; phase remains `i&31` | One direction only, target snap rather than continuous rebasing, older target/audio graphs, no event-relative phase |
| V6 Float ramps and previous-target follow-up | Existing global phase drives target/delta update; first Color wake snaps; current is accumulated | Coefficient arithmetic/history changes, not normalized-Color-change-only epochs |
| V8 H1 target-math change, sourcead01c156… | Changes target calculation while retaining absolute Double interpolation and the global phase | Target-only calculation change; it does not retime coefficient epochs |

Exact full source hashes, scripts and reports are in `SOURCE-PINS.json`. Pure
text inversion verifies V7 H1 differs from its H0 by only the appended reset.
The V12 source differs from canonical209 by exactly the two phase expressions;
replacing both callback-local expressions recovers the complete canonical
source byte-for-byte. These were plain-text checks; no reviewed DSP source or
numerical model was imported or executed.

At the start of each callback, V12 executes `colorStart=colorEnd`, calculates
the new end, and emits the phase-zero interpolation: the prior endpoint. When
a short callback interrupts a nontrivial ramp at a nonzero global phase, that
endpoint need not equal the coefficient that the uninterrupted ramp would
emit at this sample. Retaining audio memories therefore did not preserve
coefficient continuity. The requested “otherwise-emitted coefficient” anchor
is a substantive second distinction, in addition to the value-change-only
trigger. A later implementation that substitutes the old endpoint or triggers
on every callback would not satisfy the requested contract.

## Failures remain failures

V7's six-case first-activation discriminator failed its required improvements at
all three rates; both full metrics regressed at 44.1 kHz. It is not an event-only
test and cannot be renamed as one. V12's current209 callback-local candidate
failed all five gates across 822 records, including both required 44.1 kHz
delayed jumps improvements. Its large target transient remained. It cannot be
rescued by the difference between callback and value-change triggers.

The exact pictured key is included in V12's closed results:
`main-r44100-delayed/automation_jumps/probe.wav`, block 128, prefix 353024.

| Complete raw stereo metric | Accepted H0 before | V12 callback-local after |
| --- | ---: | ---: |
| Peak error FS | .967933502048254 | .9679336212575436 |
| RMS error FS | .018129300643019583 | .018129544252234852 |
| Reference RMS FS | .36267137699962787 | .36267137699962787 |
| Exact words / total | 171336 / 1279348 | 171351 / 1279348 |
| Peak frame / channel | 353175 / RIGHT | 353175 / RIGHT |

Peak worsens by 1.1920928955078125e-7 FS and RMS by 2.4360921526897505e-7 FS.
All five declared gates remain false. The full before/after metric objects and
public event schedule are retained in `CLOSED-PRIOR-CHECKS.json`; no old waveform
was reread. A different trigger or continuity rule is not thereby a successful
repair of this macro. The unchanged peak location is not a latency result.

The older snap/ramp and target-math failures likewise remain rejected. Their
distinctions identify prior coverage; they do not establish a successful missing
combination, permit a precision/clock grid, or waive full-record non-regression.


## Existing public step-boundary evidence

V6's down-step is Color 1 to .11 at 96 kHz/block 128, absolute frame 288000 (3 s).
The declared event is phase 0 modulo 32 and also phase 0 modulo 128. Its fixed
pulse offsets are -1, 0, 1, 2, 30, 31, 32, 33, 34, 62, 63, 64, 65, 94, 95, 96, 97.
The pre-audio execution lock pins that declaration; its initial feasibility
status is retained separately from the later completed results.

The down family passes its declared causal/scalar checks. Its observed adjacent
word increments change at offsets 33, 65 and 97, after the nominal 32/64/96
boundary samples. This is a sparse, single-direction/rate/history observation
at a coincident global/event/callback phase. It does not distinguish a global
epoch from a value-change-relative epoch there. The up family failed isolation
and remains ineligible; its values do not supply a second isolated clock law.
Only the closed declaration/lock/report/result metadata were read, not audio
and not newly calculated coefficient or target values.

## Target dirty flags and event identity

A target-only dirty flag that changes whether/when a target is calculated while
keeping the interpolation phase tied to the same global sample counter is not
an event-relative coefficient epoch. A flag set on every setter call is also
not a value-change detector. No complete public-Color-value-change/continuous
epoch candidate was found under such a flag in the bounded text search; an
abstract caching optimization is not assigned a prior experimental outcome.

Public normalized Float-word change, mapped plain Color change, a setter call,
callback start, and changes in the smoothed frequency/gain states are distinct
triggers. The owned core and historical bridge perform mapped parameter
roundtrips. Any later proposal must specify which representation is compared,
where the comparison occurs relative to mapping/smoothing, and how initial
parameter loading and same-value requests behave. A cached smoothed coordinate
changing every sample would not implement the stated public-event condition.

Likewise, resetting an epoch without explicitly retaining the coefficient that
would otherwise be emitted can jump an interpolation segment. Preserving audio
state alone does not establish coefficient continuity. This review does not
choose or calculate a new rebase formula or before/after-update alternative.

## Static versus automated scope

The 150 fixed-Gain static records have no Color events after initialization.
Under the stated unchanged startup/no-change behavior, a parameter-event timing
change cannot be credited with repairing their persistent Color25 mismatch.
If a later implementation changes those records, its startup/reset semantics
must be reviewed separately; that is not evidence that the isolated runtime
event hypothesis fixed both problems.

The pictured macro changes several controls at closely spaced public events.
Its event phases motivate a separately declared question; they do not identify
which control or private clock caused its transient. V17's phase-zero public
step observation does not distinguish all global, callback and event-relative
mechanisms. This inventory selects no new numerical graph and makes no private
clock or sonic-matching claim.

Coverage is the named V7/V11/V12 graphs, V3/V4/V6 and V8 target/ramp sources and
closed reports, plus literal source queries over earlier `tools`/`measurements`
excluding SDK/framework/build/project duplicates and active V17/V18/V19 trees.
It is not proof against every differently named or semantically equivalent
implementation. Only the explicitly identified old closed V6/V12 result metadata
were added to the source review. No audio, numerical target/coefficient arrays,
candidate PCM, reserved data, Git, product, device or active experiment was
accessed or changed. The initial review version is preserved under
`draft-before-boundary-and-target-checks/`.
Only this new review directory was written.
