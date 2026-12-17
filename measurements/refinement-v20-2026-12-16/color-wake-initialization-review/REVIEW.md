# Bounded Color wake-initialization prior/evidence review

The named prior record already rejects moving the first coefficient snap from
raw activation to Color's own wake. It does not establish that a first/expired-
wake reset of BOTH Color smoother states to the requested target was tested.
That narrower target-reset graph is not documented in the bounded V16/V17
records inspected here; this is not a repository-wide novelty claim.

V16/color-mechanism-review/REPORT-CORRECTED.md explicitly records “V11 own Color
wake — Move first snap from raw activation to Color wake — Rejected; no static-
grid improvement.” Its exact V11 source path is not supplied by that report, so
this finding remains report-based until Root supplies a bounded source pointer.
The same V16 reports retain the raw-six rejection (C1/loop-walk/Jury failures,
25352 evaluated unsafe frames) and the full current-corrector rejection (all nine
broad gates, 400 peak and 461 RMS regressions). RATIONALE explicitly retains
current209 controls, raw activation and clocks. None can be relabeled as a
successful target-reset mechanism or reopened as a Float/ramp search.

Current raw209 source (SHA094ab6ad) resets Color endpoints to identity at line276,
frequency40/gain0 at284–285; updates both smoothers unconditionally at315–316;
refreshes absolute targets and interpolates on global32 at322–328. Its first
raw-hot activation snap uses CURRENT SMOOTHED frequency/gain, not requested
final targets. Color's own gate is consulted later at346 and assigned p[n].eq
at373; there is no own-Color first/expired-wake target reset in this source.
The peaking-target math remains at140 and the Float smoother at150.

V17's admitted active .25→1 transition is inconsistent with an instantaneous
PUBLIC target response at that event: reference ages−1 and0 both retain
0x3f802884 /1.0012364387512207; age1 is0x3f802898 /
1.0012388229370117; it reaches1.1211438179016113 at1024 and still evolves to
1.2481083869934082 at32767. The32-sample public step runs are20,684,760,828;
there is no immediate switch or callback-length completion. All147 proxy words
differ from H0. These are public proxies, not private coefficient observations.

Crucially, the V17 protocol has an established prior hot history and passes its
conditional scalar/retention instrument through the observed transition. It is
not an isolated first/expired-Color-wake experiment. Under that declared model a
strict wake-only reset does not trigger at the active Color event, so V17 cannot
directly accept or reject that wake-only rule. It would leave the measured active
transition discrepancy uncorrected. Do not turn this distinction into private
awake-state or architecture proof. Once current owned smoothers reach targets,
absolute32 refreshes also overwrite a mere initialization seed; a startup seed
alone supplies no persistent alternate held target law.

The new exact Color same-value no-op null closes only that notification-
sensitive hypothesis, with the old tiny LEFT history phenomenon reproduced.
It does not identify a wake mechanism or justify a target snap.

One justified next discriminator, after the exact V11 diff is bounded: an
own-wake-isolated first-output protocol with one Color change while that stage
is expired/asleep and one fixed subsequent wake, contrasted with the already-
active V17 behavior. Freeze current-graph predictions and stage/activity/scalar
controls before new reference data. This specifically tests whether waking
reinitializes to the requested target; do not build another coefficient/Float
ramp grid or apply an unconditional target snap. No new experiment or graph is
prepared or authorized by this review.

Only the exact named READMEs/reports/protocol/admitted JSON observations and
current raw source were inspected. No waveform, reserved/holdout dataset, new
reference, renderer, numerical coefficient program, build, model/DSP change,
Git or device action occurred. All prior failures retain their status.
