# Sonic matching investigation — iteration 13

The fixed input-floor composition fails its declared acceptance test. Production
remains raw/Desktop 0.2.9 and MPC 0.2.21; no DSP change, installation or restart
follows this trial. The accepted Gain mapping and approved MPC controls remain
unchanged. Complete raw recordings retain startup, silence, automation and tails.
This follows the [iteration 12 Color constraints and measurements](../refinement-v12-2026-12-16/README.md).

## One input-floor hypothesis

The [source and protocol](input-floor/README.md) specify one Float addition before
the unchanged raw DSP graph: finite input plus the literal `1.e-18f`, negative
on the first valid processing callback and alternating on subsequent callbacks.
Both channels share the sign; internal 64-frame chunks retain it. Reset restores
the first phase. No amplitude, location, precision, clock or coefficient variants
are selected after outputs.

The earlier silence measurements identify the rounded word and callback pattern,
with insertion point and private precision unresolved. The same input placement
changed no words in three earlier quiet nonzero inputs. That limitation remains.
The [independent witness arithmetic](forcing-review/REPORT.md) shows that a tiny
negative addition directly before one feedback rounding can explain the V12
four-ULP witness. It does not predict the input-floor composition, which has
different numerator and delayed-input terms. The V12 empty unforced family and
all its failures remain unchanged.

## Complete baseline and candidate results

Before candidate output, the accepted native build and a fresh canonical rebuild
both reproduce all 846 actual H2 recordings over 1,113,128,984 sample words exactly.
These comprise the complete 822-record regression cohort and all 24 Color25/Color0
instrument conditions. Every baseline alias is backed by exact word comparison.
All 846 candidate recordings are retained locally and bound by output hashes.

The candidate passes the per-record regression limits and loses no former
1e-6 FS peak pass. Overall and both suite mean RMS values do not increase. All
four complete Color-zero probe regions match the reference exactly, including
all 16,384 measurement frames and 37 extra frames: 131,368 stereo sample words.
All ten inherited instrument gates pass under the fixed reference-floor predicate.

Each of the eight complete zero-left control records retains or gains exact
words. Their aggregate increases from 1,025,695 to 7,295,795 of 10,246,736 words.
Of the 6,270,100 additional matches, 6,144,000 are silent-prefix words. Full
Color-zero startup failures and the substantial Color25 mismatch remain visible.
No complete recording among the 846 is byte-exact.

**Nine of 26 cohort mean RMS values increase, so the candidate is rejected.**
The largest cohort mean increase is 1.3010426069826053e-18 FS. There are 102
strict per-record RMS increases and three strict peak increases. These tiny
arithmetic changes are retained despite passing the larger per-record limits.
The delayed 44.1 kHz timing target's peak and RMS remain unchanged. Its separate
timing-trial improvement gates are not claimed to pass for this hypothesis.

The fixed full-source composition fails; this does not establish the reference's
private injection point or exclude an input bias within a different correct
coefficient/state model. No gate is relaxed, no alternate composition is tried,
and no fresh-validation or promotion stage follows the failed known-data gates.

## Evidence and limits

The source freeze is
`70ac85a3d041ab23be2a83fafbe1a1e4613fd6ea324c0d41197d1942524a0c82`.
Separate root receipts bind the source, both compiled libraries and complete
baseline proof before candidate execution. Full scores include both channels,
every fixed window, exact words, ordered-Float distances and every regression.
The [independent source review](input-floor-review-callback/REPORT.md) and
[independent raw audit](input-floor-audit/REPORT.md) describe their scope.
The latter reproduces every raw score and all ten instrument predicates with
zero discrepancies. Its original preflight mistakenly required cumulative
permissions in the latest stage authorization. The exact one-line metadata
repair occurred before any candidate WAV read; the failed source and attempt
remain preserved. Producer outcomes were already known before the auditor's
source freeze, so this is an independent recomputation with explicit chronology.

The 32 reserved off-grid benchmark settings and C.067 dense recordings remain
unused for tuning. No new reference render occurs in this iteration: these
known-data mechanism tests cannot establish independent validation or full sonic
identity. Canonical raw source SHA256 remains
`094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`.

Large JSON/JSONL evidence uses deterministic lossless archives with original-path
aliases. The [storage guide](closeout/README.md) describes exact restoration.
