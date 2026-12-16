# Independent callback-phase audit: all five gates fail

**Independent audit PASS, zero discrepancies; candidate rejected.** Moving only
the two Color target/interpolation phase tokens from global frameCount mod32 to
callback-local `(offset+n)&31` fails all five frozen aggregate criteria. The
large44.1kHz delayed rapid-jump transient is not repaired. No retune or further
clock variant follows from these reused scores.

| Frozen gate | Result |
| --- | --- |
|All822 max/RMS increases<=1e-6FS and no old peak-pass loss|Fail:23 records exceed a tolerance|
|Overall822 mean RMS nonincrease|Fail|
|All18 cohort mean RMS values nonincrease|Fail:10 worsen|
|Delayed44.1k jumps complete maximum strictly improves|Fail:worse|
|Delayed44.1k jumps complete RMS strictly improves|Fail:worse|

Overall mean recording RMS increases from
**.00033811480031075753 to.0003384191559894236FS**. The declared target maximum
increases from **.967933502048254 to.9679336212575436FS** at the same original
frame353175/right (live151). Its complete RMS increases from
**.018129300643019645 to.018129544252234918FS**. Prefix/startup and every tail
sample remain in these primary scores; first100ms/post100ms diagnostics do not
replace them.

There are25 strict maximum regressions,15 improvements and782 ties. RMS has45
strict regressions,11 improvements and766 ties. No old1e-6FS peak pass is lost:
peak passes remain78/822, combined numeric passes73/822 and whole-record
reference-word matches0/822. Unchanged pass counts do not override the failed
per-record, cohort, overall or target criteria. Every failure and tie remains
in RECOMPUTED-RESULTS.json; FAILED-RECORDS.json extracts all23 tolerance failures
without deleting them from the full results.

All six main/block128 automation cohort means worsen, at both histories and
all three rates. Four odd-block63 automation means also worsen. Only the
odd-block delayed48/96kHz automation means improve; all six static-grid cohort
means tie. Thus8/18 cohorts satisfy nonincrease and10/18 fail. All18 exact
before/after means remain in the independent recomputation.

## Source and prior review

The prebuild audit verified all3,336 frozen dependencies. The control source
is byte-identical canonical209 SHA094ab6ad; the candidate is exactly its two
`frameCount&31u`→`unsigned(offset+n)&31u` substitutions. Coefficient start/end
state persists across callbacks. First raw-activation snapping, all control
updates, target formulas, double Color arithmetic, HP own-wake clocks,
compressor/limiter graph, H2 Gain mapping, bridge and lifecycle remain intact.
The runner is exactly the prior822-case executor after a candidate-label rename,
and RECORDS.json is byte-identical to that prior frozen selection.

This is explicitly a contextual revisit of an unfavorable older prior, not
untried mathematics. `research_sample_color_schedule.py` already compared the
same global/per-host phase distinction in a96kHz Color-only reference-C0 proxy
prototype; the per-host form slightly worsened all three odd-event DF1-double
full RMS scores. The present trial isolates the same distinction in current209
complete processing under the new822 coarse conditions. Its failure is retained
alongside that prior. It is distinct from the earlier one-time first-active
clock reset, snap removal and first Color-own-wake snap studies.

The separate startup-host-clock report establishes that the delayed prefix and
callback geometry materially affect both actual plugins. Those descriptive
findings do not prove this particular callback-local Color law or establish
that the accepted HP kernels are wrong. This trial supplies a concrete negative
result for the exact proposed change.

## Independent scoring and provenance

Auditor freeze47a24055ff629a2299ae356b50c48de9589522205f60c11f30d7417139e54a53
was recorded while candidate renders/results/output lock were absent. It pins
root source freezef662d467b7d6b821bb6d0c28ee013dcbc5f791f858457443e0257141de565b0e,
the compiled artifact lock, final root authorization, selection, criteria and
executor before any candidate scoring. The parent notified completion before
the frozen auditor ran. No frozen auditor, source or criterion was edited.

The auditor independently verifies all822 candidate/actual-golden/reference
hashes, float32 stereo shapes, rates and finite samples, covering
**1,082,388,776 candidate channel words**. Its fixed65536-value chunked squared
norms plus compensated `math.fsum` differ from the trial's full-array
`mean(d*d)` reduction. Complete and phase maxima/locations, RMS, word counts,
pass flags, every strict regression/tie, all18 cohort decisions and all five
aggregate gates agree, with zero discrepancies. Only predeclared RMS scalar
rounding tolerances account for summation order; no strict flag or gate is
relaxed.

All822 recorded native/control/golden parity proofs are verified against
independently read actual-golden raw bytes, with exact record coverage and
source/artifact bindings. Under the frozen retention rule, exact native/control
outputs alias those actual goldens. The auditor does not rerender unretained
baseline/control PCM arrays; it verifies every recorded raw-hash equality proof.
All822 complete candidate WAVs remain in the original trial directory.

Selection remains786 main grid/automation plus36 odd-block automation records.
No32-setting off-grid holdout or reserved dense Color data was rescored.
No fresh reference, actual candidate plugin or model audio was rendered by
this auditor; it only read the parent's completed, frozen candidate outputs.
The current raw209/UI21 runtime, production source, Git, UI, MPC and public
release state remain unchanged. Reused negative selection does not identify
the remaining startup mechanism or establish full sonic identity.
