# Independent input-floor result audit

The independent audit confirms **REJECTED under the unchanged known-data gates**.
Nine of the 26 declared joint cohorts increase mean RMS error. The largest
increase is 1.3010426069826053e-18 FS. These small positive changes remain failures;
no tolerance, source, amplitude, clock, precision or location was changed to
promote the candidate.

## Complete raw verification

All 846 full stereo recordings, before/after reference comparisons, both
channels and every fixed window were independently recomputed over
1,113,128,984 sample words. All primary metrics, exact-word
counts, ordered-Float distances, peak locations, threshold counts, all 26 cohort
means and every per-record guard agree **exactly** with the producer. The audit
found zero discrepancies. All samples retain their original positions and
levels, including prefixes, prime, no-op events and tails; no alignment,
normalization, fitted gain, trimming or floor subtraction is used.

The full results retain 102 strict RMS regressions
and 3 strict peak regressions. Per-record
regression bounds and former peak passes are preserved, but the cohort gate
fails. The delayed 44.1 kHz jump target has zero peak/RMS change. No complete
candidate recording is word-exact with the reference (0 of 846).

All four Color-zero probe-plus-extra-tail controls are word-exact over 131,368
stereo words. Across all eight complete zero controls, exact matches increase
from 1,025,695 to
7,295,795 of
10,246,736 words, with no individual control losing
matches. Of that gain, 6,144,000 words are silent prefixes. This does
not establish an audible Color improvement or validate the private floor's
insertion point or precision.

## Independent instrument checks

The independent, unchanged V12 auditor recomputes all ten instrument flags,
every exact scalar rounding cell and complete Float preimage, the role-global
arithmetic-model intersection, negative-control bias constraints, activity
traces and legacy diagnostics. They agree with the producer's predicate
receipt; all ten necessary instrument flags pass. The instrument is a
conditional operational model and does not observe private state, establish
stationarity, locate forcing or prove coefficient or sonic identity.

The full raw metrics compare exactly. Only the inherited legacy diagnostic RMS
comparison uses its already declared compensated-summation allowance
(rtol 5e-13, atol 1e-27); no word, cell, physical or directional gate uses it.
No producer runner or DSP implementation is imported or executed by this audit,
and no reference or candidate audio is rendered.

## Provenance and retained preflight failure

The auditor source was written while the producer ran. Root's completion
summary was known before the first source freeze, before this auditor opened a
candidate WAV or result report. This is computationally independent verification,
not a blinded-outcome claim.

The first run stopped in a metadata guard: it incorrectly required the latest
producer authorization to retain all earlier build/parity stages. The actual
latest authorization correctly used only variant/assessment permissions and
pinned the exact compiled and baseline receipts. No candidate WAV was opened by
that failed attempt. Its exact source, freeze, GO and traceback remain under
`attempt1-go-stage-guard/`.

Root approved the one-line metadata correction before any candidate audio was
read. Refreeze `38d60307d450064f68a2a860be74a9587851dcac84ea4aae8f848ef0683a339d`
retains every original numerical expression, metric, threshold, artifact binding
and gate. The correction receipt documents both lines and chronology. The full
846-record and independent instrument audits then completed without another
source change. Candidate source, compiled artifacts, baseline proof, all output
hashes, final assessment and both auditor source freezes remain pinned.

No fresh validation, model variant, promotion, runtime/Git/UI/device change or
new DSP test follows. Full scores and all failed cases remain in the producer
and independent receipts. This closes the fixed input-floor trial; sonic
identity remains unestablished.
