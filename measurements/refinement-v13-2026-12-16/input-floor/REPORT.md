# Fixed callback input-floor trial — rejected

The one declared input-floor program fails its original cohort RMS gate. Nine
of 26 cohort means increase, including two complete cold Color0 controls. The
largest mean increase is `1.3010426069826053e-18` FS. These increases are small,
but the fixed nonincrease rule remains failed. No source variation, threshold
relaxation, fresh reference validation, promotion or production change follows.

All four Color0 negative stereo probe regions do match exactly, including all
16,384 measurement frames and 37 extra frames: 131,368 words in total. All ten
inherited instrument gates pass, and every complete zero control retains or
gains exact words. Those local successes do not erase the complete-record and
cohort failures. None of the 846 full recordings is sample-identical.

## Fixed source and execution

The source freeze is
`70ac85a3d041ab23be2a83fafbe1a1e4613fd6ea324c0d41197d1942524a0c82`.
Exactly one Float literal (`1.e-18f`) is added to finite Float input before the
unchanged raw209 graph. Valid outer process call zero is negative; each valid
invocation flips one sign shared by both channels and all internal 64-frame
chunks. Existing prepare/reset restores the first negative phase. Nonfinite
input retains its original positive-zero fallback. Valid zero-frame invocation
counting is an explicit policy unvalidated by this positive-sized cohort.

The same accepted native bridge, framework and licenses are copied intact.
Explicit CLT Clang21, strict floating-point flags and one SDK include tree
compile both the byte-identical canonical control and the one candidate with
zero errors or warnings. The compiled lock is
`caa1d8cf0f49c262569ad5b8363687a4b15d16479cb2beeb63237024cb594c4f`.
Separate root authorizations bind source, then compiled artifacts, then the
completed baseline before candidate output. Their original files are retained.

Before any candidate output, both accepted native209 and the new canonical
build reproduce all 846 actual H2 golden recordings word for word:

| Suite | Records | Raw stereo words | Native/canonical/actual exact |
| --- | ---: | ---: | :---: |
| Broad benchmark | 822 | 1,082,388,776 | Yes |
| Color25 and Color0 | 24 | 30,740,208 | Yes |
| Total | 846 | 1,113,128,984 | Yes |

Baseline equality aliases the retained golden WAVs only after complete proof.
The candidate runs in a separate process containing only its own DSP library.
Every candidate WAV is saved and hash-locked. A later separate interpreter
reuses unchanged frozen V12 instrument predicates; no reference plugin or
renderer runs. All input/reference hashes are checked against the closed V12
manifest, with no waveform decoding during source preparation.

## Complete raw scores and fixed gates

| Declared gate | Result |
| --- | :---: |
| All 846 per-record max/RMS regression limits | Pass |
| No previous 1e-6 peak pass lost | Pass |
| Overall and each 822/24 suite mean RMS nonincrease | Pass |
| Every cohort mean RMS nonincrease | **Fail: 9/26** |
| All four Color0 stereo probe plus 37-tail words exact | Pass |
| Each of all eight complete zero-control exact-word counts nondecreasing | Pass |
| Strict aggregate complete exact-word gain on those eight controls | Pass |
| All ten inherited Color25 instrument gates | Pass |

The broad mean RMS changes from `0.0003381148003107577` to
`0.00033811480031074366` FS. The Color24 mean remains
`0.000010524573065939425` FS at recorded precision. Threshold passes remain
78/822 and 4/24; zero complete recordings are byte-exact before or after. There
are 102 strict per-record RMS regressions and three strict peak regressions.
All are retained in `RAW-RESULTS.json`, including both channels and fixed windows.

The delayed44.1k jump target has exactly zero change in complete peak and RMS.
The earlier timing trial's strict-target-improvement gates concern a different
hypothesis and are explicitly not claimed to pass here. The larger Color and
startup/automation mismatches remain unresolved.

## Word-gain scope

Across all eight complete zero-left control recordings, exact words increase
from 1,025,695 to 7,295,795 of 10,246,736, a gain of 6,270,100. Of that gain,
6,144,000 words are the predetermined silent prefixes in four silent-first
records; the remaining 126,100 are in the four Color0 records. The cold Color25
zero controls retain their original zero and one matching words respectively.
No aggregate hides an individual zero control's loss:

| Complete zero control | Before exact words | After exact words |
| --- | ---: | ---: |
| Color25 cold, quarter | 0 | 0 |
| Color25 cold, eighth | 1 | 1 |
| Color0 cold, quarter | 256,421 | 287,946 |
| Color0 cold, eighth | 256,421 | 287,946 |
| Color25 silent-first, quarter | 5 | 1,536,005 |
| Color25 silent-first, eighth | 5 | 1,536,005 |
| Color0 silent-first, quarter | 256,421 | 1,823,946 |
| Color0 silent-first, eighth | 256,421 | 1,823,946 |

Each Color0 probe plus extra tail increases from 16,421 to 32,842 exact stereo
words. Their full recordings still fail word identity. Complete peak errors
after the change are approximately `4.1536050e-15`, `3.4998740e-15`,
`1.5814902e-15`, and `7.9074512e-16` FS for cold quarter/eighth and silent-first
quarter/eighth respectively. Complete cold quarter/eighth RMS increases by
`2.2650881139008575e-21` and `2.0259039488879106e-21` FS.

## Every failed cohort and peak regression

| Cohort | Mean RMS increase FS |
| --- | ---: |
| 44.1k delayed automation, block128 | 1.3010426069826053e-18 |
| 44.1k immediate automation, block128 | 3.7947076036992655e-19 |
| 96k delayed automation, block128 | 1.3010426069826053e-18 |
| 96k immediate automation, block128 | 4.336808689942018e-19 |
| 44.1k delayed grid, block128 | 1.4738373282224826e-19 |
| 44.1k immediate grid, block128 | 1.9989977555201488e-19 |
| 44.1k immediate automation, block63 | 2.168404344971009e-19 |
| Color0 cold, eighth, 96k/block128 | 2.0259039488879106e-21 |
| Color0 cold, quarter, 96k/block128 | 2.2650881139008575e-21 |

The three strict peak increases are `6.494398165391779e-19` FS for Color0 cold
eighth, `3.166824527513526e-19` FS for Color0 silent-first quarter, and
`1.583412263756763e-19` FS for Color0 silent-first eighth. None crosses the
per-record allowance; none is omitted or turned into a tie.

## Interpretation and retained evidence

This closes one Float input-floor composition. It reproduces specified quiet
controls and the known prefix pattern, while failing its full fixed gates. It
does not uniquely identify the reference's floor insertion point, precision,
active phase or private state. The old three quiet-nonzero input-bias
non-explanations remain. V12's empty stationary/unforced Float family remains
empty; no rejected denominator, fitted numerator or measured-zero trace is used.
The separate n134 arithmetic observation about an addition before feedback
rounding is not a prediction of this literal input placement.

`EXECUTION-SUMMARY.json` contains the complete control and failed-cohort summary.
`RAW-RESULTS.json` contains every before/after raw score and regression;
`OUTPUTS-FROZEN.json` retains all 846 candidate WAV paths and hashes;
`INSTRUMENT-GATES.json` preserves every inherited cell, activity trace and gate.
All prefixes, prime, no-op events, zero signs and tails remain in primary scores.
No new reference output, fresh holdout, runtime, Git, UI or device change was
performed by this trial.
