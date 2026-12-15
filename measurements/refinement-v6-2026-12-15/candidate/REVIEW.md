# Independent frozen v0.2.6 candidate review

No blocking source defect was found. Candidate SHA256
`c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167`
is the frozen own-wake public-gain parent with only version205→206 and comments
changed. The reviewed candidate contains the HP correction; the rejected and
unfinished Color target/ramp experiments are absent.

The measured HP arithmetic uses float input, coefficients and state values with
the independently supported chained FMA order. Storage in double members does
not add precision to those stored float results. Each HP prepares its own
startup coefficients after its own gate.begin; only an awake stage advances
its 32 additions, and both channels consume the same per-frame records. Thus a
later HP2 wake in short host calls cannot borrow HP1's clock. Coefficients/audio
history persist through ordinary sleep; reset restores both startup clocks.
The existing host-local64 chunk behavior and odd/event-split sensitivity are
preserved. No callback allocation or lock was introduced; nonfinite measured
filter output clears that section's audio state.

The recognized-rate HP and public-scalar guards agree at 44.1/48/96 kHz. The
public `fast_db(1)*P` scalar replaces fitted active HP calibration there; it is
not an output gain fitted to this cohort. Unmeasured rates retain the previous
double-filter/scalar fallback. The Output-unity anchor and parameter IDs/ranges
are unchanged. Color remains the previous approximate double path.

I independently recomputed all70 stability rows from actual float initial bits
and additions, including both33-snapshot 44.1 kHz ramps. Denominators, strict
Jury margins and reported pole radii agree. The minimum margin is1.66893e-6;
these checks establish snapshot pole stability, not a general time-varying gain
bound. Source lineage and all58 fresh-lock dependencies also verify.

The old strict cohort/rate worst-error rule failed and remains failed. On549
reused audio cases, mean RMS falls61.07%; on the441 matrix it falls89.27% and
72 cases pass1e-6. The old48 kHz worst increases .052668691→.053340018 FS;
30 cases regress in at least one strict metric. Those outcomes cannot be
described as regression-free acceptance under the old rule.

The revised engineering criterion was explicit in the model/source/input lock
before new reference rendering: improve mean full RMS at every rate and avoid
an increase in the overall worst sample. It passes. I independently rehashed243
reference and486 native WAVs and recomputed complete raw maxima/RMS/tolerance
counts for every pair. The216 audio recordings include48 odd-block conditions
that reuse main input files; they are not216 independent input waveforms.
There are27 separate silence controls.

Fresh mean RMS falls .00290473449→.000627718229 and the overall maximum
1.977104187→.203382492 FS. However,96 kHz worst error increases
.081339121→.081547856 FS. RMS improves195/regresses21; maximum improves167/
regresses49;52 recordings regress in at least one metric. Only25/216 meet
1e-6. This supports the declared tradeoff, not sample accuracy or restored
compliance with the older stricter rule. Actual rebuilt-plugin and runtime
evidence have separate scope from these source/native checks.

The highest-value next Color study is a small causal history test using the
validated isolated C1 kernel and exact quarter/eighth scalars: compare a delayed
first wake after Color1 controls have settled, immediate wake, and one versus
four closed Color1→.04→Color1 cycles. Match final probe time, control-update
phase, event splits and no-loop elapsed-time controls; retain zero/±binary
traces. The delayed first wake can expose target versus accumulated endpoint;
loop-count dependence tests previous-target drift without choosing a bandwidth
or fitting a target table. This addresses the unresolved history/update law
after both literal update variants and the three adjacent BW hypotheses failed.
No additional rendering was performed for this review.

INDEPENDENT-REVIEW.json and review_checks.py retain the checks and numerical
scope. Only review evidence was written; candidate/root, Git, installation and
device state were not changed by this review.
